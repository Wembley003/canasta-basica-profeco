-- 04_variacion_semanal_precios.sql
--
-- Variación semanal de precios por producto: precio promedio por
-- unidad en la semana del 19 al 23 de octubre frente a la del 26
-- al 30, con diferencia en pesos y variación porcentual. Es el
-- promedio nacional sobre todas las tiendas que tenían ese
-- producto cada semana. Un producto que sube 10% en una semana
-- es el que conviene comprar antes, o buscar en otra tienda.
--
-- Se usa IIf() en lugar de CASE WHEN porque Access (Jet/ACE) no
-- entiende CASE; SQLite sí entiende IIf() desde la versión 3.32,
-- así que este texto corre igual en los dos. AVG ignora los
-- nulos, así que cada promedio se calcula solo sobre su semana.
--
-- SQL estándar (salvo IIf, común a SQLite y Access): en Access
-- se crea como consulta nueva pegando este mismo texto en la
-- vista SQL.
SELECT
    p.producto_canasta,
    p.unidad,
    ROUND(AVG(IIf(pr.semana = '2026-10-19', pr.precio_por_unidad, NULL)), 2)
        AS precio_promedio_semana_1,
    ROUND(AVG(IIf(pr.semana = '2026-10-26', pr.precio_por_unidad, NULL)), 2)
        AS precio_promedio_semana_2,
    ROUND(
        AVG(IIf(pr.semana = '2026-10-26', pr.precio_por_unidad, NULL))
        - AVG(IIf(pr.semana = '2026-10-19', pr.precio_por_unidad, NULL)),
        2
    ) AS diferencia_pesos,
    ROUND(
        100.0 * (
            AVG(IIf(pr.semana = '2026-10-26', pr.precio_por_unidad, NULL))
            / AVG(IIf(pr.semana = '2026-10-19', pr.precio_por_unidad, NULL))
            - 1
        ), 2
    ) AS variacion_pct
FROM precios AS pr
INNER JOIN productos AS p ON p.id_producto = pr.id_producto
GROUP BY p.producto_canasta, p.unidad
ORDER BY variacion_pct DESC;
