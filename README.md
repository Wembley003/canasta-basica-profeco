# Canasta básica PROFECO — ¿dónde conviene comprar?

¿Cuánto cuesta la canasta básica de PROFECO esta semana, en qué
tienda y en qué ciudad? Este proyecto responde con datos reales
del programa **Quién es Quién en los Precios** de la PROFECO,
en una base de Microsoft Access con sus tablas, llaves,
relaciones y consultas, más un anexo en Excel para ver el
análisis sin Access.

## La pregunta

La canasta básica de PROFECO son 24 productos para un hogar de
4 integrantes (aceite, arroz, atún, azúcar, res, cebolla, chile,
cerdo, frijol, huevo, jabón, jitomate, leche, limón, manzana,
plátano, pan, papa, papel higiénico, pasta, pollo, sardina,
tortilla y zanahoria). La pregunta es dónde sale más barata esa
canasta, por ciudad y por tienda, y cuánto se movieron los
precios de una semana a otra.

## Herramienta principal

**Microsoft Access** (`.accdb`): 6 tablas con llaves primarias y
relaciones con integridad referencial, construidas en Linux con
Java/Jackcess a partir de la base gold de SQLite (el patrón de
`quant-projects/spark-credit-risk-etl/access/`). Anexos: **Excel**
(las mismas vistas) y **SQL** (las 4 consultas guardadas en
`queries/`, válidas tal cual en Access y en SQLite).

## Datos reales

- **Fuente:** PROFECO, Catálogo de Datos Abiertos,
  «Quién es Quién en los precios» —
  https://datos.profeco.gob.mx/ (dataset «Monitoreo de precios»,
  metadatos y diccionario en `data/raw/`).
- **Archivo descargado:** https://datos.profeco.gob.mx/docs/qqp/2026.rar
  (71.21 MB, 20 CSV mensuales ene–oct 2026, 3.68 GB descomprimido),
  **descargado el 5 de diciembre de 2026**. Cobertura del dataset:
  1 ene 2015 – 31 oct 2026; última modificación 25 nov 2026.
- **Corte usado:** los dos CSV de octubre de 2026
  (`10-2026_Q1.csv` y `10-2026_Q2.csv`, 1,168,187 filas), dos
  semanas completas: **19–23 y 26–30 de octubre de 2026**.
  El resto del año queda fuera por tamaño (Access tiene límite
  de 2 GB y Jackcess inserta fila por fila) y porque la pregunta
  es semanal.
- **La canasta:** 24 productos según la presentación oficial de
  PROFECO «Productos de Primera Necesidad» (9 mar 2026,
  https://qqph.profeco.gob.mx/storage/attachment/primeran/2026/QQPPRIMERAN_030926.pdf).
  El dataset no trae una columna «canasta»: el mapeo de los 24
  productos a las **290 presentaciones** aceptadas del dataset
  está en `src/canasta.py`, con su criterio documentado
  producto por producto.

## El método en una frase

Cada presentación se reduce a **precio por unidad común**
(por litro, por kilo, por gramo, por pieza o por rollo) antes de
comparar nada — igual que pasar todo a unidades del SI antes de
comparar magnitudes — y el costo de la canasta es la suma del
precio por unidad más barato en cada tienda por la cantidad de
la canasta. El precio semanal es la **mediana** de las
observaciones diarias (no el promedio: un día mal capturado no
debe mover la canasta). Solo las tiendas con los 24 productos
entran al ranking de canasta completa.

Sustituciones documentadas (la propia presentación de PROFECO
las permite): el chile jalapeño fresco no se monitoreó en
octubre de 2026, así que se usa la lata de 220 g de rajas; el
azúcar es la bolsa de 900 g (no hay de 1 kg estándar ese mes);
el pan es el paquete de 620 g (no hay de 680 g); la res es
milanesa y el cerdo chuleta (los cortes no se pueden mezclar:
tienen precios muy distintos). Ver `src/canasta.py` y
`informe-validacion.md`.

## Qué hay en el .accdb

| Tabla | Filas | Contenido |
|---|---|---|
| productos | 24 | La canasta: producto, unidad, cantidad |
| presentaciones | 290 | Presentaciones aceptadas y su tamaño |
| ciudades | 69 | Estado + municipio (30 estados) |
| tiendas | 1,088 | Establecimientos con ciudad y coordenadas |
| precios | 44,506 | Mediana semanal por tienda, producto y presentación |
| canasta_tienda_semana | 1,914 | Costo de la canasta por tienda y semana |

Relaciones con integridad referencial (ver
`schema/RELATIONSHIPS.md`): presentaciones → productos,
tiendas → ciudades, precios → tiendas/productos/presentaciones,
canasta_tienda_semana → tiendas. Consultas en `queries/`:
precio promedio por producto y ciudad, costo de la canasta por
tienda y ciudad, ranking de tiendas más baratas y variación
semanal de precios.

## Hallazgos (semana del 26 al 30 de octubre de 2026)

- **Canasta completa más barata del país: $913.80** en Bodega
  Aurrera Sucursal 5713, Tlaxcala, Tlaxcala. La más cara:
  **$1,233.61** en Walmart Express Lindavista, Ciudad de México
  (Gustavo A. Madero). Diferencia: **$319.81 (35%)** por la misma
  canasta, la misma semana.
- **Costo promedio de la canasta completa: $1,024.47** (85
  tiendas con los 24 productos; la semana anterior: $1,025.52
  en 82 tiendas — la canasta prácticamente no se movió, −0.10%).
- **Ciudad más barata en promedio: Guadalajara, Jalisco
  ($941.92)**; la más cara: **Benito Juárez, Ciudad de México
  ($1,106.07)**. 39 ciudades tienen al menos una canasta
  completa.
- **Mayor subida semanal: el jitomate saladet, +9.82%**
  ($27.45 → $30.14 por kg); la sardina subió 3.33% y la pasta
  2.41%. **Mayor bajada: el plátano, −2.64%** ($19.66 → $19.14
  por kg).
- **Productos con mayor dispersión de precio** (rango entre el
  mínimo y el máximo, sobre el promedio): jabón de tocador
  (197%: $3.50 a $51.50 por pieza), papel higiénico (183%:
  $1.73 a $14.31 por rollo) y carne de pollo (179%: $32 a $110
  por kg). La carne de res es la más estable (49%: $151 a $260
  por kg). Donde hay dispersión, hay ahorro buscando tienda.
- 588 de las 1,088 tiendas del corte son tortillerías (venden
  solo tortilla): el ranking de canasta completa lo dominan los
  supermercados, como era de esperar.

## Cómo correrlo

```bash
make venv      # crea .venv con pandas, pytest y openpyxl
make ingest    # base gold en data/gold/ desde los CSV de octubre
make excel     # anexo Excel en output/
make access    # el .accdb real (Jackcess/Java; tarda ~32 min)
make test      # pytest (el build del .accdb se salta si el
               # entorno no tiene Java/curl/mdbtools)
make all       # ingest + excel + access
```

Requisitos: Python 3.12, JDK 17 (`~/workspace/jdk17` si existe,
si no el de PATH), curl y mdbtools para verificar. `/tmp` es un
tmpfs de 512 MB: el Makefile exporta `TMPDIR` dentro del
proyecto y pytest corre con `--basetemp`.

> Si la VM se reemplaza, el Java de apt y mdbtools desaparecen
> (son paquetes del sistema). El JDK persistente es
> `~/workspace/jdk17` y mdbtools se restaura sin root con
> `apt-get download mdbtools libmdb3t64 libmdbsql3t64` +
> `dpkg-deb -x` en `tools/mdbtools-pkg` (los binarios quedan en
> `tools/mdbtools-pkg/usr/bin`, la librería en
> `.../usr/lib/x86_64-linux-gnu`, que hay que poner en
> `LD_LIBRARY_PATH`). Con eso en el `PATH`, `make test` vuelve a
> construir y verificar el .accdb. La prueba del .accdb se salta
> con el motivo si el entorno no tiene el toolchain.

### Reproducir desde cero (sin los datos fuente)

```bash
# 1. Descargar el RAR (71 MB) y el diccionario
curl -L -o data/raw/2026.rar https://datos.profeco.gob.mx/docs/qqp/2026.rar
# 2. Extraer solo octubre (se necesita unrar; en Ubuntu:
#    apt-get download unrar && mkdir -p tools
#    && dpkg-deb -x unrar_*.deb tools/unrar-pkg)
./tools/unrar-pkg/usr/bin/unrar-nonfree x data/raw/2026.rar \
  "2026/10-2026_Q1.csv" "2026/10-2026_Q2.csv" data/extracted/
# 3. Construir
make all
```

## Estructura

```
canasta-basica-profeco/
├── README.md                  este archivo
├── informe-validacion.md      reconciliación y limitaciones
├── ACCESS_FORMS.md            formularios e informes para crear en Access
├── Makefile
├── src/
│   ├── canasta.py             la canasta de 24 y sus 290 presentaciones
│   ├── ingest.py              CSV de octubre -> SQLite gold
│   └── build_excel.py         anexo Excel desde la base gold
├── access/
│   ├── dump_access.py         CSV + esquema (patrón spark-credit-risk-etl)
│   ├── dump_from_gold.py      vuelco de la base gold
│   ├── AccessBuilder.java     construye el .accdb (PK + relaciones)
│   ├── VerifyAccess.java      verifica PK y relaciones del .accdb
│   ├── build_access.sh        construye y verifica el .accdb
│   └── canasta-basica-profeco.accdb   (el archivo, 6,287,360 bytes,
│                                        para subir por web)
├── queries/                   las 4 consultas SQL (válidas en Access)
├── schema/RELATIONSHIPS.md    mapa de relaciones y llaves
├── output/canasta_basica_profeco.xlsx
├── tests/test_canasta.py       pytest
└── data/
    ├── raw/                   RAR, diccionario y metadatos de PROFECO
    ├── extracted/             los dos CSV de octubre (solo local)
    └── gold/                  canasta_basica.sqlite + stats.json
```

## Limitaciones (resumen; el detalle está en informe-validacion.md)

- Solo octubre de 2026 (dos semanas): la variación semanal es
  de una semana contra la anterior, no una serie larga.
- La canasta por tienda usa el precio por unidad más barato
  entre las presentaciones aceptadas; si una tienda no vende un
  producto, su canasta queda incompleta y no entra al ranking.
- Las sustituciones (chile en lata, azúcar de 900 g, pan de
  620 g) cambian ligeramente la canasta oficial; están
  documentadas en `src/canasta.py`.
- Las coordenadas (latitud/longitud) vienen del dataset y no se
  verificaron en campo.

## Qué necesita Wembley

1. **Crear el repo vacío en GitHub** (público, sugerencia:
   `canasta-basica-profeco`) — el conector no puede crearlo.
2. **Subir el `.accdb` por web desde su celular**
   (`access/canasta-basica-profeco.accdb`): los `.accdb` son
   binarios y no van por push; el `.gitignore` ya los excluye.
3. **Agregar formularios e informes en Access en Windows**
   según `ACCESS_FORMS.md` (captura de precios, reporte de
   canasta por ciudad, ranking y variación semanal).
