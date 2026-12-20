-- name: kpi
SELECT count(*) AS total_rows,
       count(DISTINCT sku_code) AS total_skus,
       count(DISTINCT sale_date) AS total_days,
       sum(promo_flag) AS promo_rows,
       count(*) - sum(promo_flag) AS regular_rows,
       sum(units) AS total_units,
       sum(gross_revenue) AS gross_revenue,
       sum(discount_value) AS discount_value,
       sum(net_revenue) AS net_revenue,
       sum(cogs) AS cogs,
       sum(gross_margin) AS gross_margin,
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4) AS gross_margin_pct,
       round(sum(discount_value)::numeric / NULLIF(sum(gross_revenue), 0), 4) AS effective_discount_pct,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(CASE WHEN negative_margin_flag = 1 THEN gross_margin ELSE 0 END) AS negative_margin_loss,
       sum(zero_volume_flag) AS zero_volume_rows,
       sum(breakeven_met_flag) AS breakeven_met_rows,
       round(sum(breakeven_met_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS breakeven_met_rate,
       sum(margin_erosion_flag) AS margin_erosion_rows,
       round(sum(margin_erosion_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS margin_erosion_rate,
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END) AS promo_margin_gap
FROM reporting_mart;

-- name: mechanic_summary
SELECT mechanic_name,
       discount_rate,
       count(*) AS sku_days,
       sum(units) AS units,
       round(avg(units)::numeric, 2) AS avg_units_per_day,
       sum(gross_revenue) AS gross_revenue,
       sum(discount_value) AS discount_value,
       sum(net_revenue) AS net_revenue,
       sum(gross_margin) AS gross_margin,
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4) AS gross_margin_pct,
       sum(baseline_margin) AS baseline_margin,
       sum(margin_gap_vs_baseline) AS margin_gap_vs_baseline,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(zero_volume_flag) AS zero_volume_rows,
       sum(breakeven_met_flag) AS breakeven_met_rows,
       round(sum(breakeven_met_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS breakeven_met_rate,
       sum(margin_erosion_flag) AS margin_erosion_rows,
       round(sum(margin_erosion_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS margin_erosion_rate
FROM reporting_mart
GROUP BY mechanic_name, discount_rate
ORDER BY discount_rate;

-- name: weekly_trend
SELECT week_number,
       week_start,
       count(*) AS sku_days,
       sum(promo_flag) AS promo_rows,
       sum(units) AS units,
       sum(net_revenue) AS net_revenue,
       sum(discount_value) AS discount_value,
       sum(gross_margin) AS gross_margin,
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4) AS gross_margin_pct,
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END) AS promo_margin_gap,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(margin_erosion_flag) AS margin_erosion_rows
FROM reporting_mart
GROUP BY week_number, week_start
ORDER BY week_number;

-- name: campaign_summary
SELECT promo_id,
       promo_name,
       mechanic_name,
       discount_rate,
       min(sale_date) AS start_date,
       max(sale_date) AS end_date,
       count(*) AS promo_sku_days,
       sum(units) AS units,
       round(sum(baseline_units)::numeric, 1) AS baseline_units,
       round((sum(units) - sum(baseline_units))::numeric / NULLIF(sum(baseline_units), 0), 4) AS volume_vs_baseline_pct,
       sum(net_revenue) AS net_revenue,
       sum(discount_value) AS discount_value,
       sum(gross_margin) AS gross_margin,
       sum(baseline_margin) AS baseline_margin,
       sum(margin_gap_vs_baseline) AS margin_gap_vs_baseline,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(breakeven_met_flag) AS breakeven_met_rows,
       round(sum(breakeven_met_flag)::numeric / count(*), 4) AS breakeven_met_rate,
       sum(margin_erosion_flag) AS margin_erosion_rows
FROM reporting_mart
WHERE promo_flag = 1
GROUP BY promo_id, promo_name, mechanic_name, discount_rate
ORDER BY promo_id;

-- name: category_summary
SELECT category_name,
       count(DISTINCT sku_code) AS skus,
       count(*) AS sku_days,
       sum(promo_flag) AS promo_rows,
       sum(units) AS units,
       sum(net_revenue) AS net_revenue,
       sum(discount_value) AS discount_value,
       sum(gross_margin) AS gross_margin,
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4) AS gross_margin_pct,
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END) AS promo_margin_gap,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(margin_erosion_flag) AS margin_erosion_rows,
       round(sum(breakeven_met_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS breakeven_met_rate
FROM reporting_mart
GROUP BY category_name
ORDER BY promo_margin_gap ASC;

-- name: tier_mechanic_matrix
SELECT margin_tier,
       mechanic_name,
       discount_rate,
       count(*) AS sku_days,
       sum(units) AS units,
       round(sum(baseline_units)::numeric, 1) AS baseline_units,
       sum(gross_margin) AS gross_margin,
       sum(baseline_margin) AS baseline_margin,
       sum(margin_gap_vs_baseline) AS margin_gap_vs_baseline,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(breakeven_met_flag) AS breakeven_met_rows,
       round(sum(breakeven_met_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS breakeven_met_rate,
       sum(margin_erosion_flag) AS margin_erosion_rows
FROM reporting_mart
WHERE promo_flag = 1
GROUP BY margin_tier, mechanic_name, discount_rate
ORDER BY margin_tier, discount_rate;

-- name: sku_exception
SELECT sku_code,
       sku_name,
       brand_name,
       category_name,
       margin_tier,
       list_price,
       cost,
       list_price - cost AS base_unit_margin,
       round((list_price - cost)::numeric / list_price, 4) AS base_margin_pct,
       sum(promo_flag) AS promo_days,
       sum(CASE WHEN promo_flag = 1 THEN units ELSE 0 END) AS promo_units,
       round(sum(CASE WHEN promo_flag = 1 THEN baseline_units ELSE 0 END)::numeric, 1) AS promo_baseline_units,
       sum(CASE WHEN promo_flag = 1 THEN gross_margin ELSE 0 END) AS promo_gross_margin,
       sum(CASE WHEN promo_flag = 1 THEN baseline_margin ELSE 0 END) AS promo_baseline_margin,
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END) AS promo_margin_gap,
       sum(negative_margin_flag) AS negative_margin_days,
       sum(zero_volume_flag) AS zero_volume_days,
       sum(breakeven_met_flag) AS breakeven_met_days,
       round(sum(breakeven_met_flag)::numeric / NULLIF(sum(promo_flag), 0), 4) AS breakeven_met_rate,
       sum(margin_erosion_flag) AS margin_erosion_days
FROM reporting_mart
GROUP BY sku_code, sku_name, brand_name, category_name, margin_tier, list_price, cost
ORDER BY promo_margin_gap ASC, sku_code;

-- name: breakeven_reference
SELECT s.sku_code,
       s.sku_name,
       s.category_name,
       s.margin_tier,
       s.list_price,
       s.cost,
       s.base_unit_margin,
       round(s.base_margin_pct, 4) AS base_margin_pct,
       round(s.list_price * 0.90)::int - s.cost AS unit_margin_10pct,
       CASE WHEN round(s.list_price * 0.90)::int - s.cost > 0
            THEN round(s.base_unit_margin::numeric / (round(s.list_price * 0.90)::int - s.cost), 2)
            ELSE NULL END AS breakeven_mult_10pct,
       round(s.list_price * 0.80)::int - s.cost AS unit_margin_20pct,
       CASE WHEN round(s.list_price * 0.80)::int - s.cost > 0
            THEN round(s.base_unit_margin::numeric / (round(s.list_price * 0.80)::int - s.cost), 2)
            ELSE NULL END AS breakeven_mult_20pct
FROM dim_sku s
ORDER BY s.base_margin_pct ASC, s.sku_code;

-- name: negative_margin_cases
SELECT sku_code,
       sku_name,
       category_name,
       promo_id,
       mechanic_name,
       list_price,
       cost,
       net_price,
       unit_margin,
       count(*) AS days,
       sum(units) AS units,
       sum(gross_margin) AS gross_margin,
       sum(baseline_margin) AS baseline_margin,
       sum(margin_gap_vs_baseline) AS margin_gap_vs_baseline
FROM reporting_mart
WHERE negative_margin_flag = 1
GROUP BY sku_code, sku_name, category_name, promo_id, mechanic_name, list_price, cost, net_price, unit_margin
ORDER BY gross_margin ASC, sku_code, promo_id;

-- name: zero_volume_cases
SELECT mechanic_name,
       count(*) AS zero_volume_rows,
       sum(baseline_margin) AS baseline_margin_at_risk,
       sum(margin_gap_vs_baseline) AS margin_gap_vs_baseline
FROM reporting_mart
WHERE zero_volume_flag = 1
GROUP BY mechanic_name
ORDER BY mechanic_name;

-- name: tag_summary
SELECT t.tag_name,
       count(*) AS tagged_promo_days,
       sum(f.units) AS units,
       sum(f.gross_margin) AS gross_margin,
       sum(f.margin_gap_vs_baseline) AS margin_gap_vs_baseline,
       sum(f.breakeven_met_flag) AS breakeven_met_rows,
       round(sum(f.breakeven_met_flag)::numeric / count(*), 4) AS breakeven_met_rate
FROM sale_tag st
JOIN tag t USING (tag_id)
JOIN fact_daily_sale f USING (sale_id)
GROUP BY t.tag_name
ORDER BY t.tag_name;

-- name: filter_reconciliation
SELECT 'Default (semua data)' AS scenario,
       count(*) AS rows,
       sum(units) AS units,
       sum(net_revenue) AS net_revenue,
       sum(gross_margin) AS gross_margin,
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4) AS gross_margin_pct,
       sum(negative_margin_flag) AS negative_margin_rows,
       sum(margin_erosion_flag) AS margin_erosion_rows,
       sum(breakeven_met_flag) AS breakeven_met_rows,
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END) AS promo_margin_gap
FROM reporting_mart
UNION ALL
SELECT 'Filter 1: Deep Cut 20%',
       count(*), sum(units), sum(net_revenue), sum(gross_margin),
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4),
       sum(negative_margin_flag), sum(margin_erosion_flag), sum(breakeven_met_flag),
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END)
FROM reporting_mart
WHERE mechanic_name = 'Deep Cut 20%'
UNION ALL
SELECT 'Filter 2: TPR 10% + Perawatan Diri',
       count(*), sum(units), sum(net_revenue), sum(gross_margin),
       round(sum(gross_margin)::numeric / NULLIF(sum(net_revenue), 0), 4),
       sum(negative_margin_flag), sum(margin_erosion_flag), sum(breakeven_met_flag),
       sum(CASE WHEN promo_flag = 1 THEN margin_gap_vs_baseline ELSE 0 END)
FROM reporting_mart
WHERE mechanic_name = 'TPR 10%' AND category_name = 'Perawatan Diri';
