"""Anexo Excel: las mismas vistas del proyecto, sin necesitar Access.

El .accdb es la herramienta principal, pero no todo el mundo tiene
Access a mano; este libro lleva las mismas vistas en hojas
corrientes, con los mismos números que las consultas SQL de
``queries/`` (las consultas se ejecutan contra la base gold y sus
resultados se vuelcan tal cual, sin recalcular nada a mano).

Hojas:

- Canasta por tienda: el ranking de canastas completas de la
  semana del 26 al 30 de octubre de 2026 (consulta 03), con su
  posición 1, 2, 3...
- Canasta por ciudad: costo promedio, mínimo y máximo de la
  canasta completa por ciudad, esa misma semana.
- Precio por producto: precio promedio, mínimo y máximo por
  unidad, por producto y ciudad (consulta 01).
- Variación semanal: la consulta 04, tal cual.
- Productos: los 24 productos con su unidad, su cantidad en la
  canasta y la nota de criterio del mapeo.

Uso::

    python3 src/build_excel.py

Escribe ``output/canasta_basica_profeco.xlsx``.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

SQLITE_PATH = PROJECT_ROOT / "data" / "gold" / "canasta_basica.sqlite"
OUTPUT_PATH = PROJECT_ROOT / "output" / "canasta_basica_profeco.xlsx"
QUERIES_DIR = PROJECT_ROOT / "queries"

SEMANA = "2026-10-26"
TITULO = Font(bold=True, size=12)

CANASTA_POR_CIUDAD = """
SELECT c.estado, c.municipio,
       COUNT(*) AS n_tiendas,
       ROUND(AVG(ct.costo_canasta), 2) AS costo_promedio,
       ROUND(MIN(ct.costo_canasta), 2) AS costo_minimo,
       ROUND(MAX(ct.costo_canasta), 2) AS costo_maximo
FROM canasta_tienda_semana AS ct
INNER JOIN tiendas AS t ON t.id_tienda = ct.id_tienda
INNER JOIN ciudades AS c ON c.id_ciudad = t.id_ciudad
WHERE ct.semana = ? AND ct.canasta_completa = 1
GROUP BY c.estado, c.municipio
ORDER BY costo_promedio ASC
"""


def _cargar_sql(nombre):
    return (QUERIES_DIR / nombre).read_text(encoding="utf-8")


def _hoja(wb, titulo, columnas, filas):
    ws = wb.create_sheet(titulo)
    ws.append(columnas)
    for celda in ws[1]:
        celda.font = TITULO
    for fila in filas:
        ws.append(list(fila))
    for i, col in enumerate(columnas, start=1):
        ancho = max(
            len(str(col)),
            *(len(str(r[i - 1])) for r in filas[:200]),
        )
        ws.column_dimensions[get_column_letter(i)].width = min(ancho + 2, 60)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def construir(destino=None):
    """Ejecuta las consultas y escribe el libro. Devuelve la ruta."""
    destino = Path(destino) if destino else OUTPUT_PATH
    if not SQLITE_PATH.exists():
        raise FileNotFoundError(
            f"no existe la base gold {SQLITE_PATH}; corre src/ingest.py")
    with sqlite3.connect(SQLITE_PATH) as conn:
        ranking = conn.execute(_cargar_sql(
            "03_ranking_tiendas_mas_baratas.sql")).fetchall()
        por_ciudad = conn.execute(
            CANASTA_POR_CIUDAD, (SEMANA,)).fetchall()
        por_producto = conn.execute(_cargar_sql(
            "01_precio_promedio_producto_ciudad.sql")).fetchall()
        variacion = conn.execute(_cargar_sql(
            "04_variacion_semanal_precios.sql")).fetchall()
        productos = conn.execute(
            "SELECT producto_canasta, producto_qqp, unidad,"
            " cantidad_canasta, nota FROM productos ORDER BY id_producto"
        ).fetchall()

    wb = Workbook()
    wb.remove(wb.active)
    _hoja(wb, "Canasta por tienda",
          ["Posición", "Estado", "Municipio", "Cadena comercial",
           "Tienda", "Costo canasta ($)", "Ahorro vs más cara ($)"],
          [(i + 1, *r) for i, r in enumerate(ranking)])
    _hoja(wb, "Canasta por ciudad",
          ["Estado", "Municipio", "Tiendas con canasta completa",
           "Costo promedio ($)", "Costo mínimo ($)", "Costo máximo ($)"],
          por_ciudad)
    _hoja(wb, "Precio por producto",
          ["Producto", "Unidad", "Estado", "Municipio", "Tiendas",
           "Precio promedio por unidad ($)",
           "Precio mínimo por unidad ($)",
           "Precio máximo por unidad ($)"],
          por_producto)
    _hoja(wb, "Variación semanal",
          ["Producto", "Unidad",
           "Precio promedio semana 19-23 oct ($)",
           "Precio promedio semana 26-30 oct ($)",
           "Diferencia ($)", "Variación (%)"],
          variacion)
    _hoja(wb, "Productos",
          ["Producto canasta", "Producto QQP", "Unidad",
           "Cantidad en canasta", "Nota de criterio"],
          productos)
    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)
    return destino


def main():
    ruta = construir()
    print(f"libro: {ruta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
