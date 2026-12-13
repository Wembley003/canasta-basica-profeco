# Makefile — canasta básica PROFECO (Access)
#
#   make ingest      reconstruye la base gold desde los CSV de octubre
#   make excel       genera el anexo Excel en output/
#   make access      construye access/canasta-basica-profeco.accdb
#   make test        corre pytest (con TMPDIR dentro del proyecto:
#                    /tmp es un tmpfs de 512 MB)
#   make all         ingest + excel + access
#   make clean       borra la base gold, el Excel y el .accdb
#                    (no borra los datos fuente en data/raw)

PY := .venv/bin/python
TMPDIR := $(CURDIR)/.pytest-tmp
export TMPDIR

.PHONY: help venv ingest excel access test all clean

help:
	@echo "make ingest  - base gold desde los CSV de octubre de 2026"
	@echo "make excel   - anexo Excel en output/"
	@echo "make access  - el .accdb real con Jackcess/Java"
	@echo "make test    - pytest"
	@echo "make all     - ingest + excel + access"
	@echo "make clean   - borra gold, Excel y .accdb (no los datos fuente)"

venv:
	python3 -m venv .venv
	.venv/bin/pip install pandas pytest openpyxl

ingest:
	$(PY) src/ingest.py

excel: ingest
	$(PY) src/build_excel.py

access: ingest
	./access/build_access.sh

test: ingest
	$(PY) -m pytest tests/ -q --basetemp=$(TMPDIR)

all: ingest excel access

clean:
	rm -f data/gold/canasta_basica.sqlite data/gold/stats.json
	rm -f output/canasta_basica_profeco.xlsx
	rm -f access/canasta-basica-profeco.accdb
	rm -rf .pytest-tmp
