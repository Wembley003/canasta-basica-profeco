"""Ingesta del monitoreo PROFECO (octubre 2026) a SQLite.

El archivo fuente es el RAR «Monitoreo de precios 2026» del
catálogo de datos abiertos de PROFECO (71.21 MB, 20 CSV mensuales,
ene–oct 2026, 3.68 GB descomprimido). De ahí solo se usan los dos
CSV de octubre, el mes más reciente del archivo, y de ellos solo
las filas de los 24 productos de la canasta (ver ``canasta.py``)
en las dos últimas semanas completas del mes. El resto del año
queda fuera del .accdb por tamaño — Access tiene límite de 2 GB
y Jackcess inserta fila por fila — y porque la pregunta del
proyecto es semanal: ¿dónde conviene comprar la canasta ESTA
semana, y cómo cambió respecto a la anterior?

La limpieza es mínima y se documenta: el precio se convierte a
número y se descartan los nulos, los ceros y los negativos (un
precio de 0 es un hueco de captura, no una oferta); las tiendas
se identifican por cadena + nombre comercial + dirección +
municipio + estado, porque el dataset no trae un id de
establecimiento; la latitud/longitud se toma de la primera fila
no nula de cada tienda. No se imputa nada: si una tienda no
tiene un producto esa semana, la canasta queda incompleta y así
se marca (``canasta_completa`` = 0).

El precio semanal por tienda, producto y presentación es la
MEDIANA de las observaciones diarias de esa semana para esa
presentación exacta. La mediana y no el promedio porque un día
con el precio mal capturado (un 0 que se escapó, un dígito de
más) no debe mover la canasta: la mediana ignora los extremos,
el promedio no. ``n_observaciones`` guarda cuántos días
alimentaron la mediana, para que nadie confunda una mediana de
1 día con una de 5. El precio POR UNIDAD es la mediana dividida
entre el tamaño de la presentación (ver ``canasta.py``): es lo
que permite comparar una botella de 850 ml con una de 1 L.

El costo de la canasta por tienda y semana es la suma, sobre
los productos presentes, del precio por unidad MÁS BARATO entre
las presentaciones aceptadas de ese producto en esa tienda esa
semana, por la cantidad de la canasta. Es la regla del comprador
que busca precio: si la tienda vende el aceite de 850 ml y el
de 1 L, se queda con el que sale más barato por litro. Solo las
tiendas con los 24 productos entran al ranking de canasta
completa; las demás se reportan con su número de productos.

Uso::

    python3 src/ingest.py

Escribe ``data/gold/canasta_basica.sqlite`` y
``data/gold/stats.json``.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from canasta import (  # noqa: E402
    ARCHIVOS_OCTUBRE, CANASTA, COLUMNAS_CSV, SEMANAS,
    mapa_presentaciones, semana_de,
)

GOLD_DIR = PROJECT_ROOT / "data" / "gold"
SQLITE_PATH = GOLD_DIR / "canasta_basica.sqlite"
STATS_PATH = GOLD_DIR / "stats.json"

ESQUEMA = """
CREATE TABLE productos (
    id_producto INTEGER PRIMARY KEY,
    producto_canasta TEXT NOT NULL,
    producto_qqp TEXT NOT NULL,
    unidad TEXT NOT NULL,
    cantidad_canasta REAL NOT NULL,
    nota TEXT
);
CREATE TABLE presentaciones (
    id_presentacion INTEGER PRIMARY KEY,
    id_producto INTEGER NOT NULL REFERENCES productos (id_producto),
    producto_qqp TEXT NOT NULL,
    presentacion TEXT NOT NULL,
    tamano REAL NOT NULL,
    unidad TEXT NOT NULL
);
CREATE TABLE ciudades (
    id_ciudad INTEGER PRIMARY KEY,
    estado TEXT NOT NULL,
    municipio TEXT NOT NULL
);
CREATE TABLE tiendas (
    id_tienda INTEGER PRIMARY KEY,
    cadena_comercial TEXT,
    nombre_comercial TEXT NOT NULL,
    direccion TEXT,
    giro TEXT,
    id_ciudad INTEGER NOT NULL REFERENCES ciudades (id_ciudad),
    latitud REAL,
    longitud REAL
);
CREATE TABLE precios (
    id_precio INTEGER PRIMARY KEY,
    id_tienda INTEGER NOT NULL REFERENCES tiendas (id_tienda),
    id_producto INTEGER NOT NULL REFERENCES productos (id_producto),
    id_presentacion INTEGER NOT NULL
        REFERENCES presentaciones (id_presentacion),
    semana TEXT NOT NULL,
    precio_mediana REAL NOT NULL,
    precio_min REAL NOT NULL,
    precio_max REAL NOT NULL,
    precio_por_unidad REAL NOT NULL,
    n_observaciones INTEGER NOT NULL
);
CREATE TABLE canasta_tienda_semana (
    id_canasta_tienda INTEGER PRIMARY KEY,
    id_tienda INTEGER NOT NULL REFERENCES tiendas (id_tienda),
    semana TEXT NOT NULL,
    costo_canasta REAL NOT NULL,
    productos_encontrados INTEGER NOT NULL,
    canasta_completa INTEGER NOT NULL
);
CREATE INDEX idx_precios_tienda ON precios (id_tienda);
CREATE INDEX idx_precios_producto ON precios (id_producto);
CREATE INDEX idx_precios_semana ON precios (semana);
CREATE INDEX idx_canasta_tienda ON canasta_tienda_semana (id_tienda);
CREATE INDEX idx_canasta_semana ON canasta_tienda_semana (semana);
"""


def _leer_octubre(mapa):
    """Las filas de la canasta en las dos semanas, ya limpias."""
    fechas_validas = set()
    for sem in SEMANAS:
        fechas_validas.update(
            f"2026/10/{d:02d}" for d in range(
                int(sem["inicio"][-2:]), int(sem["fin"][-2:]) + 1)
        )
    piezas = []
    leidas = 0
    for rel in ARCHIVOS_OCTUBRE:
        ruta = PROJECT_ROOT / rel
        if not ruta.exists():
            raise FileNotFoundError(f"no existe el CSV de origen {ruta}")
        for chunk in pd.read_csv(
            ruta, usecols=COLUMNAS_CSV, chunksize=200_000,
            dtype=str, encoding="utf-8-sig",
        ):
            leidas += len(chunk)
            clave = list(zip(chunk["producto"], chunk["presentacion"]))
            mask = [k in mapa for k in clave]
            sub = chunk[mask]
            sub = sub[sub["fecha_registro"].isin(fechas_validas)]
            if not sub.empty:
                piezas.append(sub)
    df = pd.concat(piezas, ignore_index=True) if piezas else pd.DataFrame()
    stats = {"filas_csv_octubre_leidas": leidas}

    # Limpieza: el precio a número; fuera nulos, ceros y negativos.
    df["precio_num"] = pd.to_numeric(df["precio"], errors="coerce")
    invalidos = int(df["precio_num"].isna().sum()
                    + (df["precio_num"] <= 0).sum())
    stats["precios_invalidos_descartados"] = invalidos
    df = df[df["precio_num"].notna() & (df["precio_num"] > 0)].copy()
    df["semana"] = df["fecha_registro"].map(semana_de)
    df = df[df["semana"].notna()].copy()
    # Los textos de la clave de tienda no pueden quedar en NaN: un
    # NaN no es igual ni a sí mismo y rompería el diccionario de
    # tiendas. Vacío es vacío, y se queda así documentado.
    for col in ("cadena_comercial", "nombre_comercial", "direccion",
                "estado", "municipio", "giro"):
        df[col] = df[col].fillna("")
    df["id_producto"] = [
        mapa[(p, pr)][0]
        for p, pr in zip(df["producto"], df["presentacion"])
    ]
    df["id_presentacion"] = [
        mapa[(p, pr)][1]
        for p, pr in zip(df["producto"], df["presentacion"])
    ]
    df["tamano"] = [
        mapa[(p, pr)][2]
        for p, pr in zip(df["producto"], df["presentacion"])
    ]
    df["precio_por_unidad"] = df["precio_num"] / df["tamano"]
    stats["filas_canasta_dos_semanas"] = len(df)
    return df, stats


def construir():
    """Arma las 6 tablas y las escribe en SQLite. Devuelve stats."""
    mapa = mapa_presentaciones()
    df, stats = _leer_octubre(mapa)

    productos = [
        (i + 1, item["nombre"], item["producto_qqp"], item["unidad"],
         item["cantidad"], item["nota"])
        for i, item in enumerate(CANASTA)
    ]
    presentaciones = [
        (id_pres, id_prod, prod_qqp, pres, tam, unidad)
        for (prod_qqp, pres), (id_prod, id_pres, tam) in
        sorted(mapa.items(), key=lambda kv: kv[1][1])
        for unidad in [CANASTA[id_prod - 1]["unidad"]]
    ]
    cantidad_por_id = {
        i + 1: item["cantidad"] for i, item in enumerate(CANASTA)
    }

    # Ciudades: (estado, municipio) distintos, ordenados.
    ciudades = sorted(
        {(e, m) for e, m in zip(df["estado"], df["municipio"])}
    )
    id_ciudad = {c: i + 1 for i, c in enumerate(ciudades)}

    # Tiendas: una por (cadena, nombre, dirección, municipio, estado).
    # El giro y las coordenadas se toman de la primera fila no nula.
    tiendas_rows = []
    for clave, grupo in df.groupby(
        ["cadena_comercial", "nombre_comercial", "direccion",
         "estado", "municipio"], dropna=False, sort=True,
    ):
        cadena, nombre, direccion, estado, municipio = clave
        giro = next((g for g in grupo["giro"] if g), None)
        lat = pd.to_numeric(grupo["latitud"], errors="coerce")
        lon = pd.to_numeric(grupo["longitud"], errors="coerce")
        lat = float(lat.dropna().iloc[0]) if lat.notna().any() else None
        lon = float(lon.dropna().iloc[0]) if lon.notna().any() else None
        tiendas_rows.append(
            (len(tiendas_rows) + 1, cadena, nombre, direccion, giro,
             id_ciudad[(estado, municipio)], lat, lon)
        )
    id_tienda = {}
    for r in tiendas_rows:
        tid, cadena, nombre, direccion, _giro, cid, _lat, _lon = r
        estado, municipio = ciudades[cid - 1]
        id_tienda[(cadena, nombre, direccion, estado, municipio)] = tid

    # Precios semanales: mediana por (tienda, producto, presentación,
    # semana). El precio por unidad es la mediana entre el tamaño:
    # como el tamaño es fijo por presentación, es lo mismo que la
    # mediana de los precios por unidad diarios.
    df["id_tienda"] = [
        id_tienda[(c, n, d, e, m)]
        for c, n, d, e, m in zip(
            df["cadena_comercial"], df["nombre_comercial"],
            df["direccion"], df["estado"], df["municipio"])
    ]
    agg = (
        df.groupby(["id_tienda", "id_producto", "id_presentacion",
                    "semana"])
        .agg(precio_mediana=("precio_num", "median"),
             precio_min=("precio_num", "min"),
             precio_max=("precio_num", "max"),
             precio_por_unidad=("precio_por_unidad", "median"),
             n_obs=("precio_num", "count"))
        .reset_index()
    )
    precios = [
        (i + 1, int(r.id_tienda), int(r.id_producto),
         int(r.id_presentacion), r.semana, float(r.precio_mediana),
         float(r.precio_min), float(r.precio_max),
         float(r.precio_por_unidad), int(r.n_obs))
        for i, r in enumerate(agg.itertuples(index=False))
    ]

    # Costo de la canasta por tienda y semana: por cada producto, el
    # precio por unidad más barato entre sus presentaciones en esa
    # tienda esa semana, por la cantidad de la canasta. Una tienda
    # solo entra al ranking si tiene los 24 productos.
    mejor = (
        agg.groupby(["id_tienda", "id_producto", "semana"])
        ["precio_por_unidad"].min().reset_index()
    )
    mejor["costo_producto"] = (
        mejor["precio_por_unidad"]
        * mejor["id_producto"].map(cantidad_por_id)
    )
    agg2 = (
        mejor.groupby(["id_tienda", "semana"])
        .agg(costo_canasta=("costo_producto", "sum"),
             productos_encontrados=("id_producto", "count"))
        .reset_index()
    )
    canasta_rows = [
        (i + 1, int(r.id_tienda), r.semana,
         round(float(r.costo_canasta), 2),
         int(r.productos_encontrados),
         1 if int(r.productos_encontrados) == len(CANASTA) else 0)
        for i, r in enumerate(agg2.itertuples(index=False))
    ]

    stats.update({
        "productos": len(productos),
        "presentaciones": len(presentaciones),
        "ciudades": len(ciudades),
        "estados": len({e for e, _ in ciudades}),
        "tiendas": len(tiendas_rows),
        "precios_semanales": len(precios),
        "canasta_tienda_semana": len(canasta_rows),
        "canastas_completas": sum(r[5] for r in canasta_rows),
        "precio_min": float(df["precio_num"].min()),
        "precio_max": float(df["precio_num"].max()),
        "precio_mediana_global": float(df["precio_num"].median()),
    })

    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    if SQLITE_PATH.exists():
        SQLITE_PATH.unlink()
    with sqlite3.connect(SQLITE_PATH) as conn:
        conn.executescript(ESQUEMA)
        conn.executemany(
            "INSERT INTO productos VALUES (?,?,?,?,?,?)", productos)
        conn.executemany(
            "INSERT INTO presentaciones VALUES (?,?,?,?,?,?)",
            presentaciones)
        conn.executemany(
            "INSERT INTO ciudades VALUES (?,?,?)",
            [(i + 1, e, m) for i, (e, m) in enumerate(ciudades)])
        conn.executemany(
            "INSERT INTO tiendas VALUES (?,?,?,?,?,?,?,?)", tiendas_rows)
        conn.executemany(
            "INSERT INTO precios VALUES (?,?,?,?,?,?,?,?,?,?)", precios)
        conn.executemany(
            "INSERT INTO canasta_tienda_semana VALUES (?,?,?,?,?,?)",
            canasta_rows)
        conn.commit()
    STATS_PATH.write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return stats


def main():
    stats = construir()
    for clave, valor in stats.items():
        print(f"{clave}: {valor}")
    print(f"base gold: {SQLITE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
