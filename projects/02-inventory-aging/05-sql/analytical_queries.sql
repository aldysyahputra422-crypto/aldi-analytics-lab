-- name: kpi_latest
-- Latest snapshot KPIs (as_of = 2026-06-30). Semi-additive balances are never summed across dates.
SELECT as_of,
       count(*) AS total_lots,
       sum(active_lot_flag) AS active_lots,
       count(*) - sum(active_lot_flag) AS zero_qty_lots,
       sum(qty) AS total_units,
       sum(stock_value_idr) AS total_stock_value_idr,
       sum(at_risk_flag * active_lot_flag) AS at_risk_active_lots,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_flag * active_lot_flag) AS expired_active_lots,
       sum(expired_value_idr) AS expired_value_idr,
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS expired_share_pct,
       round(avg(age_days) FILTER (WHERE qty > 0), 1) AS avg_age_days_active
FROM reporting_mart
WHERE is_latest_snapshot = 1
GROUP BY as_of;

-- name: weekly_trend
-- Weekly snapshot balance trend (one point per snapshot date; no cross-date summing).
SELECT as_of,
       count(*) AS total_lots,
       sum(active_lot_flag) AS active_lots,
       sum(qty) AS total_units,
       sum(stock_value_idr) AS total_stock_value_idr,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_value_idr) AS expired_value_idr,
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS expired_share_pct
FROM reporting_mart
GROUP BY as_of
ORDER BY as_of;

-- name: by_category_latest
SELECT category,
       count(DISTINCT sku) AS skus,
       count(*) AS total_lots,
       sum(active_lot_flag) AS active_lots,
       sum(qty) AS total_units,
       sum(stock_value_idr) AS stock_value_idr,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_value_idr) AS expired_value_idr,
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS expired_share_pct,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(sum(at_risk_value_idr)) OVER (), 0), 2) AS share_of_total_at_risk_pct
FROM reporting_mart
WHERE is_latest_snapshot = 1
GROUP BY category
ORDER BY at_risk_value_idr DESC, category COLLATE "C";

-- name: by_zone_latest
SELECT storage_zone, temp_range_c,
       count(DISTINCT sku) AS skus,
       sum(active_lot_flag) AS active_lots,
       sum(qty) AS total_units,
       sum(stock_value_idr) AS stock_value_idr,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_value_idr) AS expired_value_idr,
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS expired_share_pct,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(sum(at_risk_value_idr)) OVER (), 0), 2) AS share_of_total_at_risk_pct
FROM reporting_mart
WHERE is_latest_snapshot = 1
GROUP BY storage_zone, temp_range_c
ORDER BY at_risk_value_idr DESC, storage_zone COLLATE "C";

-- name: by_supplier_latest
SELECT supplier,
       count(*) AS total_lots,
       sum(active_lot_flag) AS active_lots,
       sum(stock_value_idr) AS stock_value_idr,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_value_idr) AS expired_value_idr
FROM reporting_mart
WHERE is_latest_snapshot = 1
GROUP BY supplier
ORDER BY at_risk_value_idr DESC, supplier COLLATE "C";

-- name: by_bucket_latest
SELECT expiry_bucket,
       count(*) AS total_lots,
       sum(active_lot_flag) AS active_lots,
       sum(qty) AS total_units,
       sum(stock_value_idr) AS stock_value_idr,
       round(100.0 * sum(stock_value_idr) / nullif(sum(sum(stock_value_idr)) OVER (), 0), 2) AS value_share_pct
FROM reporting_mart
WHERE is_latest_snapshot = 1
GROUP BY expiry_bucket
ORDER BY CASE expiry_bucket
             WHEN '<0 hari (Kedaluwarsa)' THEN 1
             WHEN '0-30 hari (Berisiko)'  THEN 2
             WHEN '31-60 hari (Pantau)'   THEN 3
             ELSE 4
         END;

-- name: exception_lots_latest
-- Priority dispatch queue for warehouse head: active lots that are at-risk (0-30d) or expired (<0d).
SELECT lot_id, sku, sku_name, category, storage_zone, supplier,
       received_on, expires_on, age_days, days_to_expiry, expiry_bucket,
       qty, unit_cost_idr, stock_value_idr, at_risk_value_idr, expired_value_idr
FROM reporting_mart
WHERE is_latest_snapshot = 1
  AND qty > 0
  AND (at_risk_flag = 1 OR expired_flag = 1)
ORDER BY expired_flag DESC, at_risk_value_idr DESC, days_to_expiry ASC, lot_id COLLATE "C";

-- name: top10_at_risk_concentration
-- Concentration of 0-30 day at-risk value in the top 10 active lots.
WITH ranked AS (
    SELECT lot_id, sku, sku_name, category, storage_zone, days_to_expiry, qty, at_risk_value_idr,
           row_number() OVER (ORDER BY at_risk_value_idr DESC, days_to_expiry ASC, lot_id COLLATE "C") AS rk
    FROM reporting_mart
    WHERE is_latest_snapshot = 1 AND at_risk_flag = 1 AND qty > 0
)
SELECT lot_id, sku, sku_name, category, storage_zone, days_to_expiry, qty, at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) OVER (ORDER BY rk) / sum(at_risk_value_idr) OVER (), 2) AS cumulative_at_risk_pct
FROM ranked
WHERE rk <= 10
ORDER BY rk;

-- name: boundary_cases_latest
-- Explicit verification of boundary cases (-1, 0, 30, 31 days) and zero-balance lots on latest snapshot.
SELECT lot_id, sku, storage_zone, received_on, expires_on, days_to_expiry, qty,
       stock_value_idr, expiry_bucket, expired_flag, at_risk_flag, active_lot_flag
FROM reporting_mart
WHERE is_latest_snapshot = 1
  AND (days_to_expiry IN (-1, 0, 30, 31) OR qty = 0)
ORDER BY days_to_expiry ASC, lot_id COLLATE "C";

-- name: excluding_chiller_sensitivity
-- Sensitivity check: latest snapshot risk with and without Zona Chiller.
SELECT 'Semua zona' AS scope,
       sum(stock_value_idr) AS stock_value_idr,
       sum(at_risk_value_idr) AS at_risk_value_idr,
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS at_risk_share_pct,
       sum(expired_value_idr) AS expired_value_idr,
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2) AS expired_share_pct
FROM reporting_mart
WHERE is_latest_snapshot = 1
UNION ALL
SELECT 'Tanpa Zona Chiller',
       sum(stock_value_idr),
       sum(at_risk_value_idr),
       round(100.0 * sum(at_risk_value_idr) / nullif(sum(stock_value_idr), 0), 2),
       sum(expired_value_idr),
       round(100.0 * sum(expired_value_idr) / nullif(sum(stock_value_idr), 0), 2)
FROM reporting_mart
WHERE is_latest_snapshot = 1 AND storage_zone <> 'Zona Chiller';
