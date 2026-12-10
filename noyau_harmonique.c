#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <time.h>

#define FNV_OFFSET_64 14695981039346656037ULL
#define FNV_PRIME_64 1099511628211ULL
#define DRAPEAU_INVIOLABLE 0x8000
#define DRAPEAU_QUARANTAINE 0x4000
#define MASQUE_VIABILITE 0x3FFF
#define TAILLE_MEMOIRE 128
#define MAGIC_HEADER 0x4841524D46524143ULL
#define PROFONDEUR_HISTORIQUE 4
#define MAX_REPETITIONS_BOUCLE 3
#define COUT_CYCLE_LOCAL 1
#define COUT_APPEL_TOKENS 500

typedef struct {
    uint64_t empreinte_contexte;
    uint64_t signature_paternite;
    uint32_t action_resolutive;
    uint16_t score_harmonie;
    uint16_t compteur_viabilite;
} CelluleMemoire;

typedef struct {
    uint64_t magic;
    uint64_t generation_id;
    uint32_t nombre_cellules;
    uint32_t checksum_global;
} EnTeteMiroir;

static uint64_t temps_monotone_us(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000ULL + (uint64_t)(ts.tv_nsec / 1000);
}

uint64_t hacher_fnv1a(const char *str) {
    uint64_t hash = FNV_OFFSET_64;
    while (*str) {
        hash ^= (uint8_t)(*str++);
        hash *= FNV_PRIME_64;
    }
    return hash;
}

uint64_t sceller_paternite(uint64_t auteur_id, uint64_t contexte, uint32_t action) {
    uint64_t hash = FNV_OFFSET_64;
    uint64_t blocs[3] = { auteur_id, contexte, (uint64_t)action };
    for (int b = 0; b < 3; b++) {
        uint64_t val = blocs[b];
        for (int i = 0; i < 8; i++) {
            hash ^= (val & 0xFF);
            hash *= FNV_PRIME_64;
            val >>= 8;
        }
    }
    return hash;
}

bool verifier_paternite(const CelluleMemoire *c, uint64_t auteur_id) {
    return c->signature_paternite != 0 &&
           c->signature_paternite == sceller_paternite(auteur_id, c->empreinte_contexte, c->action_resolutive);
}

uint32_t crc32_memoire(const CelluleMemoire *mem, int taille) {
    const uint8_t *octets = (const uint8_t *)mem;
    size_t len = sizeof(CelluleMemoire) * taille;
    uint32_t crc = 0xFFFFFFFF;
    for (size_t i = 0; i < len; i++) {
        crc ^= octets[i];
        for (int b = 0; b < 8; b++) crc = (crc >> 1) ^ (0xEDB88320 & -(crc & 1));
    }
    return ~crc;
}

static void nom_slot(uint64_t gen, char *buf, size_t len) {
    snprintf(buf, len, "miroir_ring_%llu.bin", (unsigned long long)(gen % PROFONDEUR_HISTORIQUE));
}

static bool ecrire_banque(const char *path, const CelluleMemoire *mem, int taille, uint64_t gen) {
    FILE *f = fopen(path, "wb");
    if (!f) return false;
    EnTeteMiroir h = { MAGIC_HEADER, gen, (uint32_t)taille, crc32_memoire(mem, taille) };
    bool ok = (fwrite(&h, sizeof(h), 1, f) == 1) && (fwrite(mem, sizeof(CelluleMemoire), taille, f) == (size_t)taille);
    fflush(f);
    fclose(f);
    return ok;
}

static uint64_t lire_banque(const char *path, CelluleMemoire *mem, int taille) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    EnTeteMiroir h;
    if (fread(&h, sizeof(h), 1, f) != 1 || h.magic != MAGIC_HEADER || h.nombre_cellules != (uint32_t)taille ||
        fread(mem, sizeof(CelluleMemoire), taille, f) != (size_t)taille) {
        fclose(f);
        return 0;
    }
    fclose(f);
    return (crc32_memoire(mem, taille) == h.checksum_global) ? h.generation_id : 0;
}

bool sauvegarder_anneau(const CelluleMemoire *mem, int taille, uint64_t *gen) {
    (*gen)++;
    char path[64];
    nom_slot(*gen, path, sizeof(path));
    return ecrire_banque(path, mem, taille, *gen);
}

bool demarrer_anneau(CelluleMemoire *mem, int taille, uint64_t *gen) {
    CelluleMemoire tampon[TAILLE_MEMOIRE], meilleur[TAILLE_MEMOIRE];
    uint64_t max_gen = 0;
    char path[64];
    for (int s = 0; s < PROFONDEUR_HISTORIQUE; s++) {
        snprintf(path, sizeof(path), "miroir_ring_%d.bin", s);
        uint64_t g = lire_banque(path, tampon, taille);
        if (g > max_gen) { max_gen = g; memcpy(meilleur, tampon, sizeof(CelluleMemoire) * taille); }
    }
    if (max_gen == 0) { *gen = 0; return false; }
    memcpy(mem, meilleur, sizeof(CelluleMemoire) * taille);
    *gen = max_gen;
    return true;
}

bool rollback_anneau(CelluleMemoire *mem, int taille, uint64_t *gen, uint64_t recul) {
    if (recul == 0 || recul >= PROFONDEUR_HISTORIQUE || *gen <= recul) return false;
    uint64_t cible = *gen - recul;
    char path[64];
    nom_slot(cible, path, sizeof(path));
    CelluleMemoire tampon[TAILLE_MEMOIRE];
    if (lire_banque(path, tampon, taille) == cible) {
        memcpy(mem, tampon, sizeof(CelluleMemoire) * taille);
        *gen = cible;
        return true;
    }
    return false;
}

bool enregistrer(CelluleMemoire *mem, int taille, uint64_t ctx, uint64_t auteur, uint32_t act, uint16_t score, bool fond) {
    uint64_t sceau = sceller_paternite(auteur, ctx, act);
    int libre = -1, faible = -1;
    uint32_t poids_min = 0xFFFFFFFF;
    for (int i = 0; i < taille; i++) {
        uint16_t viab = mem[i].compteur_viabilite & MASQUE_VIABILITE;
        if (viab > 0 && mem[i].empreinte_contexte == ctx && mem[i].signature_paternite == sceau) {
            if (mem[i].compteur_viabilite & DRAPEAU_QUARANTAINE) return false;
            if (viab < MASQUE_VIABILITE - 1) mem[i].compteur_viabilite++;
            mem[i].score_harmonie = (uint16_t)((mem[i].score_harmonie + score) >> 1);
            return true;
        }
        if (viab == 0 && libre == -1) libre = i;
        if (viab > 0 && !(mem[i].compteur_viabilite & DRAPEAU_INVIOLABLE)) {
            uint32_t p = (uint32_t)viab * (uint32_t)mem[i].score_harmonie;
            if (p < poids_min) { poids_min = p; faible = i; }
        }
    }
    int cible = (libre != -1) ? libre : ((faible != -1 && (uint32_t)score > poids_min) ? faible : -1);
    if (cible == -1) return false;
    mem[cible] = (CelluleMemoire){ ctx, sceau, act, score, (uint16_t)(1 | (fond ? DRAPEAU_INVIOLABLE : 0)) };
    return true;
}

int main(int argc, char **argv) {
    uint64_t t0 = temps_monotone_us();
    CelluleMemoire mem[TAILLE_MEMOIRE] = {0};
    uint64_t auteur = 0x4E485232303236ULL, gen = 0;
    demarrer_anneau(mem, TAILLE_MEMOIRE, &gen);
    if (argc < 2) return 1;

    if (strcmp(argv[1], "--init") == 0) {
        enregistrer(mem, TAILLE_MEMOIRE, 0x0001ULL, auteur, 100, 1425, true);
        gen = 0;
        sauvegarder_anneau(mem, TAILLE_MEMOIRE, &gen);
        printf("{\"status\":\"initialized\",\"generation\":%llu}\n", (unsigned long long)gen);
    } else if (strcmp(argv[1], "--query") == 0 && argc >= 4) {
        uint64_t ctx = hacher_fnv1a(argv[2]);
        for (int i = 0; i < TAILLE_MEMOIRE; i++) {
            uint16_t viab = mem[i].compteur_viabilite & MASQUE_VIABILITE;
            if (viab > 0 && mem[i].empreinte_contexte == ctx && verifier_paternite(&mem[i], auteur)) {
                if (mem[i].compteur_viabilite & DRAPEAU_QUARANTAINE) { printf("{\"hit\":false,\"quarantined\":true}\n"); return 0; }
                mem[i].compteur_viabilite++;
                sauvegarder_anneau(mem, TAILLE_MEMOIRE, &gen);
                printf("{\"hit\":true,\"action\":%u,\"latency_us\":%llu}\n", mem[i].action_resolutive, (unsigned long long)(temps_monotone_us() - t0));
                return 0;
            }
        }
        printf("{\"hit\":false,\"authorize_tokens\":%s}\n", atoi(argv[3]) >= COUT_APPEL_TOKENS ? "true" : "false");
    } else if (strcmp(argv[1], "--learn") == 0 && argc >= 5) {
        if (enregistrer(mem, TAILLE_MEMOIRE, hacher_fnv1a(argv[2]), auteur, (uint32_t)strtoul(argv[3], NULL, 10), (uint16_t)strtoul(argv[4], NULL, 10), false))
            sauvegarder_anneau(mem, TAILLE_MEMOIRE, &gen);
        printf("{\"learned\":true,\"generation\":%llu}\n", (unsigned long long)gen);
    } else if (strcmp(argv[1], "--rollback") == 0 && argc >= 3) {
        bool ok = rollback_anneau(mem, TAILLE_MEMOIRE, &gen, (uint64_t)strtoull(argv[2], NULL, 10));
        printf("{\"rollback\":%s,\"generation\":%llu}\n", ok ? "true" : "false", (unsigned long long)gen);
    } else if (strcmp(argv[1], "--status") == 0) {
        int act = 0, inv = 0;
        for (int i = 0; i < TAILLE_MEMOIRE; i++) {
            if ((mem[i].compteur_viabilite & MASQUE_VIABILITE) > 0) { act++; if (mem[i].compteur_viabilite & DRAPEAU_INVIOLABLE) inv++; }
        }
        printf("{\"generation\":%llu,\"active\":%d,\"inviolable\":%d}\n", (unsigned long long)gen, act, inv);
    }
    return 0;
}
