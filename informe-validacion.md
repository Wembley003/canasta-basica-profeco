# Informe de validación — canasta básica PROFECO

Fecha de validación: 5 de diciembre de 2026.
Fuente: PROFECO, «Quién es Quién en los Precios», archivo
`2026.rar` descargado el 5 dic 2026 de
https://datos.profeco.gob.mx/docs/qqp/2026.rar (71,665,761
bytes; el catálogo dice 71.21 MB; metadatos actualizados el
25 nov 2026, cobertura 2015-01-01 a 2026-10-31).

## Reconciliación: de la fuente a las tablas

| Paso | Filas |
|---|---|
| Filas en los dos CSV de octubre de 2026 (leídas) | 1,168,187 |
| Filas de la canasta (24 productos, 290 presentaciones) en las dos semanas 19–23 y 26–30 oct | 57,274 |
| Precios inválidos descartados (nulos, ceros, negativos) | 0 |
| Precios semanales (mediana por tienda, producto, presentación y semana) | 44,506 |
| Costos de canasta por tienda y semana | 1,914 |
| Canastas completas (24/24 productos) | 167 (82 en la semana 1, 85 en la semana 2) |

| Tabla del .accdb | Filas | Coincide con |
|---|---|---|
| productos | 24 | La canasta oficial de PROFECO (presentación 9 mar 2026) |
| presentaciones | 290 | Inventario de presentaciones aceptadas de octubre de 2026 |
| ciudades | 69 | (estado, municipio) distintos del corte |
| tiendas | 1,088 | Establecimientos distintos del corte |
| precios | 44,506 | Medianas semanales del corte |
| canasta_tienda_semana | 1,914 | Tienda-semana con al menos 1 producto de la canasta |

La verificación del .accdb (`access/build_access.sh`, paso 4)
compara cada tabla con su CSV con mdbtools: las 6 coinciden en
número de filas. `VerifyAccess.java` confirma además las 6
llaves primarias y las 6 relaciones con integridad referencial.

## Rangos y cobertura

- Precios observados (crudos, antes de normalizar): mínimo
  **$3.50** (una barra de jabón), máximo **$279.00**, mediana
  **$30.00**.
- Estados cubiertos: **30** (de 32; faltan los que no tuvieron
  monitoreo de la canasta esas dos semanas en el corte).
  Ciudades (estado + municipio): **69**; con al menos una
  canasta completa: **39**.
- Tiendas por giro: tortillerías 588, supermercados/autoservicio
  295, centrales de abasto 84, mercados 57, tiendas de
  conveniencia 44, farmacias 20. Las tortillerías venden solo
  tortilla: por eso 1,107 de las 1,914 tienda-semana tienen un
  solo producto de la canasta, y el ranking de canasta completa
  lo forman supermercados.
- Cadenas con más tiendas en el corte: Tortillerias
  Tradicionales (588), Central de Abasto (84), Wal-mart (52),
  Bodega Aurrera (51), Mercado Publico (50), Hipermercado
  Soriana (46), Oxxo (27), Chedraui (23).
- Por producto (semana 26–30 oct): la sardina y la leche son los
  más presentes (2,446 y 2,106 precios semanales); la carne de
  res es la menos presente (176) porque solo se toma el corte
  milanesa y no todos los establecimientos lo venden.

## Comprobaciones realizadas

1. **Sin huérfanos:** ningún precio apunta a una tienda, un
   producto o una presentación inexistente (0 filas en los tres
   LEFT JOIN de `tests/test_canasta.py`).
2. **Precio por unidad:** `precio_por_unidad =
   precio_mediana / tamano` en las 44,506 filas (tolerancia
   0.001).
3. **Costo de la canasta:** la canasta más barata de la semana
   2026-10-26 es $913.80 y la más cara $1,233.61, iguales en la
   base gold, en el CSV del vuelco y en el .accdb (mdb-export).
4. **Consultas:** las 4 consultas de `queries/` corren contra
   SQLite y devuelven 1,324 / 85 / 85 / 24 filas; la primera fila
   del ranking es Bodega Aurrera, Tlaxcala, $913.80.
5. **Excel:** el libro generado tiene las 5 hojas y las mismas
   cifras que las consultas (chequeado en pytest).
6. **Mediana vs promedio:** el precio semanal es la mediana de
   las observaciones diarias; `n_observaciones` (1 a 5) dice
   cuántos días la alimentan.

## Limitaciones

- **Solo dos semanas de octubre de 2026.** La variación
  semanal es una semana contra la anterior; no hay serie larga
  ni estacionalidad. Ampliar a más meses es cambiar
  `ARCHIVOS_OCTUBRE` en `src/canasta.py` y revisar el mapeo de
  presentaciones (PROFECO agrega o quita presentaciones).
- **La canasta no es exactamente la oficial.** Tres
  sustituciones documentadas: chile jalapeño fresco → lata de
  220 g de rajas (no se monitoreó fresco en octubre); azúcar
  1 kg → bolsa de 900 g estándar; pan 680 g → paquete de 620 g.
  Además la res es milanesa y el cerdo chuleta (la canasta no
  especifica corte). Los costos resultantes no son comparables
  peso a peso con los de la presentación semanal de PROFECO.
- **Precio por unidad más barato.** Si una tienda vende dos
  presentaciones del mismo producto, el costo de su canasta usa
  la más barata por unidad. Es la regla del comprador que busca
  precio, pero no es la regla de PROFECO (que fija marca y
  gramaje por producto).
- **Tiendas incompletas fuera del ranking.** Solo 167 de 1,914
  tienda-semana tienen los 24 productos. Una tienda con 23
  productos no aparece en el ranking aunque su canasta parcial
  sea barata; el campo `productos_encontrados` permite verla.
- **Coordenadas sin verificar.** La latitud y longitud vienen
  del dataset tal cual; no se comprobaron contra un mapa.
- **La identidad de la tienda** es cadena + nombre + dirección
  + municipio + estado: si PROFECO escribe la misma dirección
  con dos ortografías, el proyecto la cuenta como dos tiendas.
  No se deduplicaron direcciones parecidas.
