"""Vuelca la canasta básica a CSV + esquema, para Access.

Access no se puede fabricar desde Python en Linux, así que este
script prepara lo que el constructor de Java necesita: un CSV por
tabla y los dos archivos de esquema (``dump_access.dump_tables``).
Las cifras salen de la base gold de SQLite (``src/ingest.py``)
sobre el monitoreo PROFECO de octubre de 2026: 24 productos,
290 presentaciones, 69 ciudades, 1,088 tiendas, 44,506 precios
semanales y 1,914 costos de canasta por tienda y semana.

Las 6 tablas que van al .accdb:

- productos: los 24 productos de la canasta con su unidad común
  y su cantidad (p. ej. leche: 5 L).
- presentaciones: las 290 presentaciones aceptadas del dataset,
  cada una con su tamaño en la unidad del producto (p. ej. la
  botella de aceite de 850 ml mide 0.85 L).
- ciudades: estado + municipio.
- tiendas: cada establecimiento con su ciudad y sus coordenadas.
- precios: la mediana semanal por tienda, producto y
  presentación, con su precio por unidad.
- canasta_tienda_semana: el costo de la canasta por tienda y
  semana, con cuántos productos se encontraron y si está completa.

Cada tabla lleva su llave primaria y sus llaves foráneas con
integridad referencial (ver schema/RELATIONSHIPS.md).

Uso:

    python3 access/dump_from_gold.py

Escribe access/csv/*.csv, access/schema.txt y access/schema.json.
Después, ``access/build_access.sh`` construye el .accdb real con
Jackcess (Java) y lo verifica con mdbtools.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ACCESS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ACCESS_DIR.parent
sys.path.insert(0, str(ACCESS_DIR))

from dump_access import dump_tables  # noqa: E402

SQLITE_PATH = PROJECT_ROOT / "data" / "gold" / "canasta_basica.sqlite"

# (tabla, columnas, pk, relaciones). Las relaciones se leen como:
# esta tabla --from_column--> to_table.to_column, con integridad
# referencial. Los tipos son los que Access entiende.
TABLAS = [
    ("productos",
     [("id_producto", "LONG"), ("producto_canasta", "TEXT"),
      ("producto_qqp", "TEXT"), ("unidad", "TEXT"),
      ("cantidad_canasta", "DOUBLE"), ("nota", "TEXT")],
     "id_producto", []),
    ("presentaciones",
     [("id_presentacion", "LONG"), ("id_producto", "LONG"),
      ("producto_qqp", "TEXT"), ("presentacion", "TEXT"),
      ("tamano", "DOUBLE"), ("unidad", "TEXT")],
     "id_presentacion",
     [{"from_column": "id_producto", "to_table": "productos",
       "to_column": "id_producto",
       "name": "presentaciones_productos"}]),
    ("ciudades",
     [("id_ciudad", "LONG"), ("estado", "TEXT"),
      ("municipio", "TEXT")],
     "id_ciudad", []),
    ("tiendas",
     [("id_tienda", "LONG"), ("cadena_comercial", "TEXT"),
      ("nombre_comercial", "TEXT"), ("direccion", "TEXT"),
      ("giro", "TEXT"), ("id_ciudad", "LONG"),
      ("latitud", "DOUBLE"), ("longitud", "DOUBLE")],
     "id_tienda",
     [{"from_column": "id_ciudad", "to_table": "ciudades",
       "to_column": "id_ciudad", "name": "tiendas_ciudades"}]),
    ("precios",
     [("id_precio", "LONG"), ("id_tienda", "LONG"),
      ("id_producto", "LONG"), ("id_presentacion", "LONG"),
      ("semana", "TEXT"), ("precio_mediana", "DOUBLE"),
      ("precio_min", "DOUBLE"), ("precio_max", "DOUBLE"),
      ("precio_por_unidad", "DOUBLE"), ("n_observaciones", "LONG")],
     "id_precio",
     [{"from_column": "id_tienda", "to_table": "tiendas",
       "to_column": "id_tienda", "name": "precios_tiendas"},
      {"from_column": "id_producto", "to_table": "productos",
       "to_column": "id_producto", "name": "precios_productos"},
      {"from_column": "id_presentacion", "to_table": "presentaciones",
       "to_column": "id_presentacion",
       "name": "precios_presentaciones"}]),
    ("canasta_tienda_semana",
     [("id_canasta_tienda", "LONG"), ("id_tienda", "LONG"),
      ("semana", "TEXT"), ("costo_canasta", "DOUBLE"),
      ("productos_encontrados", "LONG"),
      ("canasta_completa", "BOOLEAN")],
     "id_canasta_tienda",
     [{"from_column": "id_tienda", "to_table": "tiendas",
       "to_column": "id_tienda",
       "name": "canasta_tiendas"}]),
]


def build_tables():
    """Lee la base gold y arma las 6 tablas de Access."""
    if not SQLITE_PATH.exists():
        raise FileNotFoundError(
            f"no existe la base gold {SQLITE_PATH}; corre src/ingest.py")
    tables = []
    with sqlite3.connect(SQLITE_PATH) as conn:
        for name, columns, pk, relationships in TABLAS:
            col_names = ", ".join(c[0] for c in columns)
            rows = conn.execute(
                f"SELECT {col_names} FROM {name} ORDER BY 1").fetchall()
            tables.append({
                "name": name,
                "columns": [{"name": c[0], "type": c[1]}
                            for c in columns],
                "rows": rows,
                "pk": pk,
                "relationships": relationships,
            })
    return tables


def main():
    summary = dump_tables(build_tables(), ACCESS_DIR)
    for table in summary["tables"]:
        print(f"{table['name']}: {table['rows']} filas -> {table['csv']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
