-- 03_ranking_tiendas_mas_baratas.sql
--
-- Ranking de tiendas más baratas: las canastas completas de la
-- semana del 26 al 30 de octubre de 2026, de menor a mayor costo,
-- con el ahorro frente a la canasta más cara del ranking. El
-- ranking ES el orden: la primera fila es la tienda más barata
-- del país para la canasta completa esa semana. No se usa TOP ni
-- LIMIT para que el texto sea el mismo en SQLite y en Access; en
-- Access, si solo se quieren ver las 10 primeras, se pone
-- SELECT TOP 10 en la primera línea.
--
-- SQL estándar: corre igual en SQLite y en Access. En Access se
-- crea como consulta nueva pegando este mismo texto en la vista SQL.
SELECT
    c.estado,
    c.municipio,
    t.cadena_comercial,
    t.nombre_comercial,
    ct.costo_canasta,
    ROUND(
        (SELECT MAX(c2.costo_canasta)
         FROM canasta_tienda_semana AS c2
         WHERE c2.semana = '2026-10-26'
           AND c2.canasta_completa = 1)
        - ct.costo_canasta, 2
    ) AS ahorro_vs_mas_cara
FROM canasta_tienda_semana AS ct
INNER JOIN tiendas AS t ON t.id_tienda = ct.id_tienda
INNER JOIN ciudades AS c ON c.id_ciudad = t.id_ciudad
WHERE ct.semana = '2026-10-26'
  AND ct.canasta_completa = 1
ORDER BY ct.costo_canasta ASC;
