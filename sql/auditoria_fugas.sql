-- ============================================================================
-- 1. Fuga por Región y Categoría (GROUP BY + CASE WHEN)
-- ============================================================================
SELECT
    region,
    category,
    COUNT(*) AS total_lineas,
    SUM(CASE WHEN profit < 0 THEN 1 ELSE 0 END) AS lineas_con_perdida,
    ROUND(SUM(sales), 2) AS ventas_totales,
    ROUND(SUM(profit), 2) AS utilidad_neta,
    ROUND(SUM(CASE WHEN profit < 0 THEN ABS(profit) ELSE 0 END), 2) AS fuga_estimada_usd,
    ROUND(
        100.0 * SUM(CASE WHEN profit < 0 THEN ABS(profit) ELSE 0 END)
        / NULLIF(SUM(sales), 0),
        2
    ) AS pct_fuga_sobre_ventas
FROM orders_audit
GROUP BY region, category
ORDER BY fuga_estimada_usd DESC;


-- ============================================================================
-- 2. Impacto por tramos de descuento (CASE WHEN + GROUP BY)
-- ============================================================================
SELECT
    CASE
        WHEN discount > 0.30 THEN 'Alerta: > 30%'
        WHEN discount > 0.15 THEN 'Moderado: 15% - 30%'
        ELSE 'Controlado: <= 15%'
    END AS tramo_descuento,
    COUNT(*) AS total_lineas,
    ROUND(SUM(sales), 2) AS ventas_totales,
    ROUND(SUM(profit), 2) AS utilidad_neta,
    ROUND(SUM(CASE WHEN profit < 0 THEN ABS(profit) ELSE 0 END), 2) AS fuga_estimada_usd,
    ROUND(AVG(CASE WHEN sales > 0 THEN (profit / sales) * 100 END), 2) AS margen_pct_promedio
FROM orders_audit
GROUP BY 1
ORDER BY fuga_estimada_usd DESC;


-- ============================================================================
-- 3. Ranking de subcategorías por fuga acumulada (CTE + Window Functions)
-- ============================================================================
WITH fuga_subcat AS (
    SELECT
        category,
        sub_category,
        COUNT(*) AS lineas,
        ROUND(
            SUM(
                CASE
                    WHEN profit < 0 THEN ABS(profit)
                    ELSE 0
                END
            ), 2
        ) AS fuga_usd
    FROM orders_audit
    GROUP BY category, sub_category
),

porcentajes AS (
    SELECT
        category,
        sub_category,
        lineas,
        fuga_usd,
        ROUND(
            100.0 * fuga_usd /
            NULLIF(SUM(fuga_usd) OVER (), 0),
            2
        ) AS pct_del_total_fuga
    FROM fuga_subcat
    WHERE fuga_usd > 0
),

acumulados AS (
    SELECT
        category,
        sub_category,
        lineas,
        fuga_usd,
        pct_del_total_fuga,
        SUM(pct_del_total_fuga) OVER (
            ORDER BY fuga_usd DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS pct_acumulado
    FROM porcentajes
)

SELECT
    category,
    sub_category,
    lineas,
    fuga_usd,
    pct_del_total_fuga,
    ROUND(pct_acumulado, 2) AS pct_acumulado,
    DENSE_RANK() OVER (
        ORDER BY fuga_usd DESC
    ) AS ranking_fuga
FROM acumulados
ORDER BY ranking_fuga;


-- ============================================================================
-- 4. Pérdidas atípicas frente al promedio de su categoría (PARTITION BY)
-- ============================================================================
SELECT
    rowid AS fila_id,
    region,
    state,
    city,
    category,
    sub_category,
    discount,
    ROUND(sales, 2) AS sales,
    ROUND(profit, 2) AS profit,
    ROUND(AVG(profit) OVER (PARTITION BY category), 2) AS util_prom_categoria,
    ROUND(profit - AVG(profit) OVER (PARTITION BY category), 2) AS desviacion_vs_cat
FROM orders_audit
WHERE profit < 0
ORDER BY desviacion_vs_cat ASC
LIMIT 20;


-- ============================================================================
-- 5. Cruce con tabla de política de descuentos por categoría (JOIN)
-- ============================================================================
CREATE TABLE IF NOT EXISTS politica_descuentos (
    category TEXT PRIMARY KEY,
    max_descuento_permitido REAL
);

DELETE FROM politica_descuentos;
INSERT INTO politica_descuentos (category, max_descuento_permitido) VALUES
    ('Furniture', 0.20),
    ('Office Supplies', 0.30),
    ('Technology', 0.20);

SELECT
    o.region,
    o.category,
    o.sub_category,
    o.ship_mode,
    o.segment,
    COUNT(*) AS lineas_fuera_politica,
    ROUND(MAX(o.discount) * 100, 1) AS max_desc_aplicado_pct,
    ROUND(p.max_descuento_permitido * 100, 1) AS limite_politica_pct,
    ROUND(SUM(o.sales), 2) AS ventas_afectadas,
    ROUND(SUM(CASE WHEN o.profit < 0 THEN ABS(o.profit) ELSE 0 END), 2) AS fuga_asociada_usd
FROM orders_audit o
INNER JOIN politica_descuentos p
    ON o.category = p.category
WHERE o.discount > p.max_descuento_permitido
GROUP BY o.region, o.category, o.sub_category, o.ship_mode, o.segment, p.max_descuento_permitido
ORDER BY fuga_asociada_usd DESC;