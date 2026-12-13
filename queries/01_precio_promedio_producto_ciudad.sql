-- 01_precio_promedio_producto_ciudad.sql
--
-- Precio promedio por producto y ciudad (semana del 26 al 30 de
-- octubre de 2026, la más reciente del corte).
--
-- El precio que se promedia es el precio POR UNIDAD
-- (precio_por_unidad: por litro, por kilo, por gramo, por pieza o
-- por rollo, según el producto). Promediar el precio de la
-- presentación tal cual mezclaría botellas de 850 ml con botellas
-- de 1 L; por unidad, todas las presentaciones hablan el mismo
-- idioma. n_tiendas dice sobre cuántas tiendas se promedia: un
-- promedio sobre 3 tiendas no es lo mismo que uno sobre 300.
--
-- SQL estándar (SELECT, JOIN, GROUP BY, AVG/MIN/MAX/COUNT,
-- ROUND): corre igual en SQLite y en Access. En Access se crea
-- como consulta nueva pegando este mismo texto en la vista SQL.
SELECT
    p.producto_canasta,
    p.unidad,
    c.estado,
    c.municipio,
    COUNT(*) AS n_tiendas,
    ROUND(AVG(pr.precio_por_unidad), 2) AS precio_promedio_unidad,
    ROUND(MIN(pr.precio_por_unidad), 2) AS precio_minimo_unidad,
    ROUND(MAX(pr.precio_por_unidad), 2) AS precio_maximo_unidad
FROM precios AS pr
INNER JOIN productos AS p ON p.id_producto = pr.id_producto
INNER JOIN tiendas AS t ON t.id_tienda = pr.id_tienda
INNER JOIN ciudades AS c ON c.id_ciudad = t.id_ciudad
WHERE pr.semana = '2026-10-26'
GROUP BY p.producto_canasta, p.unidad, c.estado, c.municipio
ORDER BY p.producto_canasta ASC, precio_promedio_unidad ASC;
