"""Pruebas del proyecto canasta básica PROFECO.

Tres niveles. El primero no necesita nada fuera de Python: el
mapeo de la canasta, el vuelco a CSV + esquema y las consultas
SQL contra la base gold. El segundo genera el Excel en tmp y lo
relee. El tercero construye el .accdb de verdad con Jackcess y
lo verifica con mdbtools y con VerifyAccess (llaves primarias y
relaciones); si en la máquina no están Java, curl o mdbtools (o
no se pueden descargar los jars), esa prueba se salta con el
motivo, porque no es un fallo del código sino del entorno.
"""

import csv
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from canasta import CANASTA, mapa_presentaciones, semana_de  # noqa: E402
from access.dump_from_gold import build_tables  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ACCESS_DIR = PROJECT_ROOT / "access"
GOLD_DB = PROJECT_ROOT / "data" / "gold" / "canasta_basica.sqlite"
STATS = json.loads(
    (PROJECT_ROOT / "data" / "gold" / "stats.json").read_text(
        encoding="utf-8")
)


def test_mapeo_canasta():
    """La canasta oficial: 24 productos, 290 presentaciones."""
    assert len(CANASTA) == 24
    assert len(mapa_presentaciones()) == 290
    por_nombre = {c["nombre"]: c for c in CANASTA}
    # Las cantidades de la presentación de PROFECO, en su unidad.
    assert por_nombre["Leche de vaca"]["cantidad"] == 5.0
    assert por_nombre["Leche de vaca"]["unidad"] == "L"
    assert por_nombre["Atún en hojuela"]["cantidad"] == 280.0
    assert por_nombre["Tortilla de maíz"]["cantidad"] == 4.0
    assert por_nombre["Aceite vegetal comestible"]["cantidad"] == 0.946
    assert por_nombre["Pan blanco de caja"]["cantidad"] == 680.0
    assert por_nombre["Papel higiénico"]["cantidad"] == 4.0
    # Cada producto tiene al menos una presentación aceptada.
    assert all(c["presentaciones"] for c in CANASTA)
    # Las semanas del corte.
    assert semana_de("2026/10/20") == "2026-10-19"
    assert semana_de("2026/10/29") == "2026-10-26"
    assert semana_de("2026/10/01") is None


def test_gold_filas():
    """La base gold tiene las filas que dice stats.json."""
    with sqlite3.connect(GOLD_DB) as conn:
        assert conn.execute(
            "SELECT COUNT(*) FROM productos").fetchone()[0] == STATS[
                "productos"]
        assert conn.execute(
            "SELECT COUNT(*) FROM presentaciones").fetchone()[0] == STATS[
                "presentaciones"]
        assert conn.execute(
            "SELECT COUNT(*) FROM ciudades").fetchone()[0] == STATS[
                "ciudades"]
        assert conn.execute(
            "SELECT COUNT(*) FROM tiendas").fetchone()[0] == STATS["tiendas"]
        assert conn.execute(
            "SELECT COUNT(*) FROM precios").fetchone()[0] == STATS[
                "precios_semanales"]
        assert conn.execute(
            "SELECT COUNT(*) FROM canasta_tienda_semana"
        ).fetchone()[0] == STATS["canasta_tienda_semana"]
        assert conn.execute(
            "SELECT COUNT(*) FROM canasta_tienda_semana"
            " WHERE canasta_completa = 1").fetchone()[0] == STATS[
                "canastas_completas"]
        # Cada precio semanal tiene su tienda, su producto y su
        # presentación; nada huérfano.
        assert conn.execute(
            "SELECT COUNT(*) FROM precios pr"
            " LEFT JOIN tiendas t ON t.id_tienda = pr.id_tienda"
            " WHERE t.id_tienda IS NULL").fetchone()[0] == 0
        assert conn.execute(
            "SELECT COUNT(*) FROM precios pr"
            " LEFT JOIN presentaciones pe"
            " ON pe.id_presentacion = pr.id_presentacion"
            " WHERE pe.id_presentacion IS NULL").fetchone()[0] == 0
        # El precio por unidad es la mediana entre el tamaño.
        assert conn.execute(
            "SELECT COUNT(*) FROM precios pr"
            " JOIN presentaciones pe"
            " ON pe.id_presentacion = pr.id_presentacion"
            " WHERE ABS(pr.precio_por_unidad"
            " - pr.precio_mediana / pe.tamano) > 0.001"
        ).fetchone()[0] == 0
        # El costo de la canasta es la suma de los precios por
        # unidad más baratos por la cantidad: se comprueba en la
        # tienda más barata de la semana 2026-10-26.
        assert conn.execute(
            "SELECT MIN(costo_canasta) FROM canasta_tienda_semana"
            " WHERE semana = '2026-10-26' AND canasta_completa = 1"
        ).fetchone()[0] == pytest.approx(913.80)


def test_dump_tablas_y_filas(tmp_path):
    from access.dump_access import dump_tables

    summary = dump_tables(build_tables(), tmp_path)
    assert [t["name"] for t in summary["tables"]] == [
        "productos", "presentaciones", "ciudades", "tiendas",
        "precios", "canasta_tienda_semana",
    ]
    rows = {t["name"]: t["rows"] for t in summary["tables"]}
    assert rows == {
        "productos": 24, "presentaciones": 290, "ciudades": 69,
        "tiendas": 1088, "precios": 44506,
        "canasta_tienda_semana": 1914,
    }

    # El esquema plano lista las 6 tablas, sus columnas, sus 6
    # llaves primarias y sus 6 relaciones.
    schema_txt = (tmp_path / "schema.txt").read_text(encoding="utf-8")
    assert schema_txt.count("TABLE|") == 6
    assert schema_txt.count("PK|") == 6
    assert schema_txt.count("REL|") == 6
    assert "PK|productos|id_producto" in schema_txt
    assert "COL|precio_por_unidad|DOUBLE|" in schema_txt
    assert "COL|canasta_completa|BOOLEAN|" in schema_txt
    assert ("REL|precios|id_tienda|tiendas|id_tienda|precios_tiendas"
            in schema_txt)

    # Las cifras del vuelco coinciden con la base gold.
    with open(tmp_path / "csv" / "canasta_tienda_semana.csv",
              newline="", encoding="utf-8") as fh:
        canastas = list(csv.DictReader(fh))
    completas = [r for r in canastas if r["canasta_completa"] == "1"]
    assert len(completas) == 167
    semana2 = [r for r in completas if r["semana"] == "2026-10-26"]
    assert len(semana2) == 85
    assert min(float(r["costo_canasta"]) for r in semana2) == pytest.approx(
        913.80)
    assert max(float(r["costo_canasta"]) for r in semana2) == pytest.approx(
        1233.61)


def test_consultas_sql():
    """Las 4 consultas corren contra SQLite y no salen vacías."""
    with sqlite3.connect(GOLD_DB) as conn:
        esperadas = {
            "01_precio_promedio_producto_ciudad.sql": 1324,
            "02_costo_canasta_tienda_ciudad.sql": 85,
            "03_ranking_tiendas_mas_baratas.sql": 85,
            "04_variacion_semanal_precios.sql": 24,
        }
        for nombre, n in esperadas.items():
            sql = (PROJECT_ROOT / "queries" / nombre).read_text(
                encoding="utf-8")
            filas = conn.execute(sql).fetchall()
            assert len(filas) == n, nombre
        # La consulta 02 ordena por costo: la primera es la más
        # barata (Bodega Aurrera, Tlaxcala, $913.80).
        sql2 = (PROJECT_ROOT / "queries"
                / "02_costo_canasta_tienda_ciudad.sql").read_text(
                    encoding="utf-8")
        primera = conn.execute(sql2).fetchone()
        assert primera[0] == "Tlaxcala"
        assert primera[1] == "Tlaxcala"
        assert primera[6] == pytest.approx(913.80)
        # La consulta 04 ordena por variación: el jitomate es la
        # mayor subida (+9.82%) y el plátano la mayor bajada.
        sql4 = (PROJECT_ROOT / "queries"
                / "04_variacion_semanal_precios.sql").read_text(
                    encoding="utf-8")
        filas4 = conn.execute(sql4).fetchall()
        assert filas4[0][0] == "Jitomate saladet"
        assert filas4[0][5] == pytest.approx(9.82)
        assert filas4[-1][0] == "Plátano"
        assert filas4[-1][5] == pytest.approx(-2.64)


def test_excel(tmp_path):
    """El libro se genera y sus hojas traen las mismas cifras."""
    from src.build_excel import construir

    ruta = construir(tmp_path / "canasta.xlsx")
    assert ruta.is_file()
    wb = load_workbook(ruta, data_only=True)
    assert wb.sheetnames == [
        "Canasta por tienda", "Canasta por ciudad",
        "Precio por producto", "Variación semanal", "Productos",
    ]
    ranking = wb["Canasta por tienda"]
    assert ranking.max_row == 86  # encabezado + 85 canastas
    assert ranking.cell(row=2, column=1).value == 1
    assert ranking.cell(row=2, column=6).value == pytest.approx(913.80)
    assert ranking.cell(row=2, column=2).value == "Tlaxcala"
    variacion = wb["Variación semanal"]
    assert variacion.max_row == 25  # encabezado + 24 productos
    assert variacion.cell(row=2, column=1).value == "Jitomate saladet"
    assert variacion.cell(row=2, column=6).value == pytest.approx(9.82)
    productos = wb["Productos"]
    assert productos.max_row == 25
    assert productos.cell(row=14, column=1).value == "Leche de vaca"
    assert productos.cell(row=14, column=4).value == 5.0


def _toolchain_missing():
    """Qué le falta al entorno para construir el .accdb (o None)."""
    for tool in ("java", "javac", "curl", "mdb-tables", "mdb-export"):
        if shutil.which(tool) is None:
            return f"falta {tool} en esta máquina"
    # Los jars tienen que poder descargarse de Maven Central.
    probe = subprocess.run(
        ["curl", "-sI", "--max-time", "15",
         "https://repo1.maven.org/maven2/com/healthmarketscience/"
         "jackcess/jackcess/4.0.5/jackcess-4.0.5.jar"],
        capture_output=True, text=True,
    )
    if probe.returncode != 0 or "200" not in probe.stdout:
        return "no se puede descargar Jackcess de Maven Central"
    return None


def test_build_accdb_en_tmp(tmp_path):
    missing = _toolchain_missing()
    if missing:
        pytest.skip(missing)

    # Una copia limpia de access/ en tmp: el build no toca el original.
    work = tmp_path / "access"
    shutil.copytree(
        ACCESS_DIR, work,
        ignore=shutil.ignore_patterns(
            "lib", "build", "*.accdb", "__pycache__"),
    )
    shutil.copytree(PROJECT_ROOT / "data" / "gold", tmp_path / "data" / "gold")
    accdb = work / "prueba.accdb"
    # El build con 44,506 precios tarda ~30 minutos: Jackcess
    # inserta fila por fila y cada inserción escribe página a
    # disco. Es el mismo patrón del proyecto Spark (10,000 filas
    # en minutos); aquí son 4.5 veces más filas.
    result = subprocess.run(
        [str(work / "build_access.sh"), "prueba.accdb"],
        cwd=work, capture_output=True, text=True, timeout=3600,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert accdb.is_file()

    # mdbtools ve las 6 tablas y los conteos coinciden con los CSV.
    tables = subprocess.run(
        ["mdb-tables", "-1", str(accdb)],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    assert sorted(tables) == [
        "canasta_tienda_semana", "ciudades", "precios", "presentaciones",
        "productos", "tiendas",
    ]
    for table, expected in (
        ("productos", 24), ("presentaciones", 290),
        ("ciudades", 69), ("tiendas", 1088),
        ("precios", 44506), ("canasta_tienda_semana", 1914),
    ):
        out = subprocess.run(
            ["mdb-export", str(accdb), table],
            capture_output=True, text=True, check=True,
        ).stdout
        assert len(out.strip().splitlines()) - 1 == expected

    # Y los valores: la canasta más barata de la semana 2026-10-26
    # es la de la base gold ($913.80, Tlaxcala). Ojo: mdb-export
    # entrecomilla los TEXT y el BOOLEAN sale como 0/1, así que se
    # lee con el módulo csv y no con split(",").
    out = subprocess.run(
        ["mdb-export", str(accdb), "canasta_tienda_semana"],
        capture_output=True, text=True, check=True,
    ).stdout
    filas = list(csv.DictReader(out.splitlines()))
    costos = [float(r["costo_canasta"]) for r in filas
              if r["semana"] == "2026-10-26"
              and r["canasta_completa"] == "1"]
    assert len(costos) == 85
    assert min(costos) == pytest.approx(913.80)
    assert max(costos) == pytest.approx(1233.61)

    # VerifyAccess: las 6 llaves primarias y las 6 relaciones con
    # integridad referencial están en el .accdb.
    lib = work / "lib"
    cp = ":".join(str(p) for p in sorted(lib.glob("*.jar")))
    verify = subprocess.run(
        ["java", "-cp", f"{work / 'build'}:{cp}",
         "VerifyAccess", str(accdb)],
        capture_output=True, text=True, check=True,
    ).stdout
    pks = [l for l in verify.splitlines() if l.startswith("PK|")]
    rels = [l for l in verify.splitlines() if l.startswith("REL|")]
    assert len(pks) == 6
    assert "PK|productos|id_producto" in pks
    assert "PK|precios|id_precio" in pks
    assert len(rels) == 6
    assert all("|RI|" in r for r in rels)
    assert ("REL|productos|id_producto|precios|id_producto|RI|"
            "precios_productos" in rels)
    assert ("REL|ciudades|id_ciudad|tiendas|id_ciudad|RI|"
            "tiendas_ciudades" in rels)
