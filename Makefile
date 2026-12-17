CC      ?= clang
CFLAGS  ?= -O2 -Wall -Wextra -std=c11 -D_POSIX_C_SOURCE=200809L
SANFLAGS = -g -O1 -Wall -Wextra -std=c11 -D_POSIX_C_SOURCE=200809L -fsanitize=address,undefined
TARGET   = noyau_harmonique
SRC      = noyau_harmonique.c
DB       = memoire.db
SCHEMA   = csp_symbiotic/schema.sql

.PHONY: all build sanitize test init-db run-cortex clean

all: build

build:
	$(CC) $(CFLAGS) $(SRC) -o $(TARGET)

sanitize:
	$(CC) $(SANFLAGS) $(SRC) -o $(TARGET)_san

test: build
	chmod +x test_resilience.sh
	./test_resilience.sh

init-db:
	rm -f $(DB)
	sqlite3 $(DB) < $(SCHEMA)
	@echo "Base $(DB) initialisee avec succes."

run-cortex: init-db
	python3 csp_symbiotic/symbiotic_core.py

clean:
	rm -f $(TARGET) $(TARGET)_san $(DB)
