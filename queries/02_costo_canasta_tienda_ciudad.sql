-- 02_costo_canasta_tienda_ciudad.sql
--
-- Costo total de la canasta por tienda y ciudad (semana del 26 al
-- 30 de octubre de 2026). Solo canastas COMPLETAS (los 24
-- productos): comparar una canasta de 24 productos con una de 15
-- no dice dónde conviene comprar, dice qué tienda tenía más
-- surtido esa semana. El costo ya viene calculado en
-- canasta_tienda_semana (suma de los precios por unidad más
-- baratos por la cantidad de la canasta); aquí solo se ordena y
-- se le pone nombre y ciudad a cada tienda.
--
-- SQL estándar: corre igual en SQLite y en Access. En Access se
-- crea como consulta nueva pegando este mismo texto en la vista SQL.
SELECT
    c.estado,
    c.municipio,
    t.cadena_comercial,
    t.nombre_comercial,
    t.direccion,
    ct.semana,
    ct.costo_canasta,
    ct.productos_encontrados
FROM canasta_tienda_semana AS ct
INNER JOIN tiendas AS t ON t.id_tienda = ct.id_tienda
INNER JOIN ciudades AS c ON c.id_ciudad = t.id_ciudad
WHERE ct.semana = '2026-10-26'
  AND ct.canasta_completa = 1
ORDER BY ct.costo_canasta ASC;
