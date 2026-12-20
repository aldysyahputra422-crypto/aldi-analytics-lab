-- name: kpi
SELECT count(*) AS rows,
       count(DISTINCT store_id) AS stores,
       count(DISTINCT product_id) AS products,
       count(DISTINCT management_group_id) AS mgmt_groups,
       count(DISTINCT first_category_id) AS first_categories,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(pred_lag7), 4) AS total_pred_lag7,
       round(sum(pred_ma4), 4) AS total_pred_ma4,
       round(sum(abs_err_lag7), 4) AS total_abs_err_lag7,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(avg(abs_err_lag7), 6) AS mae_lag7,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_lag7) / sum(sale_amount), 6) AS bias_lag7,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate,
       sum(stockout_hours) AS stockout_hours,
       round(sum(stockout_hours)::numeric / (count(*) * 16), 6) AS stockout_hour_rate,
       sum(full_day_oos_flag) AS full_day_oos_rows,
       sum(zero_sale_flag) AS zero_sale_rows,
       sum(discount_zero_flag) AS discount_zero_rows
FROM reporting_mart;

-- name: daily
SELECT dt,
       day_name,
       holiday_flag,
       count(*) AS rows,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(pred_ma4), 4) AS total_pred_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate,
       round(sum(stockout_hours)::numeric / (count(*) * 16), 6) AS stockout_hour_rate
FROM reporting_mart
GROUP BY dt, day_name, holiday_flag
ORDER BY dt;

-- name: stockout_split
SELECT CASE stockout_day_flag WHEN 0 THEN 'Tanpa stockout (0 jam)' ELSE 'Ada stockout (>=1 jam)' END AS status_stok,
       stockout_day_flag,
       count(*) AS rows,
       round(count(*)::numeric / sum(count(*)) OVER (), 6) AS row_share,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(pred_ma4), 4) AS total_pred_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(avg(abs_err_lag7), 6) AS mae_lag7,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_lag7) / sum(sale_amount), 6) AS bias_lag7,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       sum(zero_sale_flag) AS zero_sale_rows
FROM reporting_mart
GROUP BY stockout_day_flag
ORDER BY stockout_day_flag;

-- name: stockout_band
SELECT b.band_key,
       b.stockout_band,
       count(*) AS rows,
       round(sum(f.sale_amount), 4) AS total_actual,
       round(sum(f.pred_ma4), 4) AS total_pred_ma4,
       round(sum(f.abs_err_lag7) / nullif(sum(f.sale_amount), 0), 6) AS wape_lag7,
       round(sum(f.abs_err_ma4) / nullif(sum(f.sale_amount), 0), 6) AS wape_ma4,
       round(avg(f.abs_err_ma4), 6) AS mae_ma4,
       round(sum(f.signed_err_ma4) / nullif(sum(f.sale_amount), 0), 6) AS bias_ma4,
       sum(f.zero_sale_flag) AS zero_sale_rows
FROM fact_forecast_eval f
JOIN dim_stockout_band b USING (band_key)
GROUP BY b.band_key, b.stockout_band
ORDER BY b.band_key;

-- name: mgmt_group
SELECT management_group_id,
       mgmt_group_label,
       count(*) AS rows,
       count(DISTINCT product_id) AS products,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_ma4) / sum(sum(abs_err_ma4)) OVER (), 6) AS error_share_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate,
       round(sum(stockout_hours)::numeric / (count(*) * 16), 6) AS stockout_hour_rate
FROM reporting_mart
GROUP BY management_group_id, mgmt_group_label
ORDER BY total_abs_err_ma4 DESC;

-- name: first_category
SELECT first_category_id,
       first_cat_label,
       management_group_id,
       count(*) AS rows,
       count(DISTINCT product_id) AS products,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate
FROM reporting_mart
GROUP BY first_category_id, first_cat_label, management_group_id
ORDER BY total_abs_err_ma4 DESC;

-- name: store
SELECT store_id,
       store_label,
       count(*) AS rows,
       count(DISTINCT product_id) AS products,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate,
       round(sum(stockout_hours)::numeric / (count(*) * 16), 6) AS stockout_hour_rate
FROM reporting_mart
GROUP BY store_id, store_label
ORDER BY total_abs_err_ma4 DESC, store_id;

-- name: product
SELECT product_id,
       product_label,
       first_category_id,
       management_group_id,
       count(*) AS rows,
       count(DISTINCT store_id) AS stores,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(pred_ma4), 4) AS total_pred_ma4,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_ma4) / sum(sum(abs_err_ma4)) OVER (), 6) AS error_share_ma4,
       round(sum(abs_err_lag7) / nullif(sum(sale_amount), 0), 6) AS wape_lag7,
       round(sum(abs_err_ma4) / nullif(sum(sale_amount), 0), 6) AS wape_ma4,
       round(avg(abs_err_ma4), 6) AS mae_ma4,
       round(sum(signed_err_ma4) / nullif(sum(sale_amount), 0), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate
FROM reporting_mart
GROUP BY product_id, product_label, first_category_id, management_group_id
ORDER BY total_abs_err_ma4 DESC, product_id;

-- name: hourly_profile
SELECT hour_of_day,
       count(*) AS obs_count,
       round(sum(hour_sale), 4) AS total_hour_sale,
       round(avg(hour_sale), 6) AS avg_hour_sale,
       sum(is_stockout::int) AS stockout_obs,
       round(avg(is_stockout::int), 6) AS stockout_rate
FROM hourly_observation
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- name: priority_queue
SELECT store_id,
       store_label,
       product_id,
       product_label,
       management_group_id,
       first_category_id,
       count(*) AS eval_days,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(pred_ma4), 4) AS total_pred_ma4,
       round(sum(abs_err_ma4), 4) AS total_abs_err_ma4,
       round(sum(abs_err_ma4) / nullif(sum(sale_amount), 0), 6) AS wape_ma4,
       round(sum(signed_err_ma4) / nullif(sum(sale_amount), 0), 6) AS bias_ma4,
       sum(stockout_day_flag) AS stockout_days,
       sum(stockout_hours) AS stockout_hours,
       round(avg(train4w_oos_days), 2) AS avg_train4w_oos_days
FROM reporting_mart
GROUP BY store_id, store_label, product_id, product_label, management_group_id, first_category_id
ORDER BY total_abs_err_ma4 DESC, store_id, product_id
LIMIT 50;

-- name: train_oos_persistence
SELECT CASE WHEN train4w_oos_days = 0 THEN '0 hari kosong (4 mgg lalu)'
            WHEN train4w_oos_days <= 2 THEN '1-2 hari kosong'
            ELSE '3-4 hari kosong (kronis)' END AS riwayat_train4w,
       count(*) AS rows,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS eval_stockout_day_rate
FROM reporting_mart
GROUP BY 1
ORDER BY eval_stockout_day_rate;

-- name: filter_scenarios
SELECT 'Default (Semua Kota 3)' AS scenario,
       count(*) AS rows,
       round(sum(sale_amount), 4) AS total_actual,
       round(sum(abs_err_ma4) / sum(sale_amount), 6) AS wape_ma4,
       round(sum(abs_err_lag7) / sum(sale_amount), 6) AS wape_lag7,
       round(sum(signed_err_ma4) / sum(sale_amount), 6) AS bias_ma4,
       round(sum(stockout_day_flag)::numeric / count(*), 6) AS stockout_day_rate
FROM reporting_mart
UNION ALL
SELECT 'Filter 1: MG 6 saja',
       count(*),
       round(sum(sale_amount), 4),
       round(sum(abs_err_ma4) / sum(sale_amount), 6),
       round(sum(abs_err_lag7) / sum(sale_amount), 6),
       round(sum(signed_err_ma4) / sum(sale_amount), 6),
       round(sum(stockout_day_flag)::numeric / count(*), 6)
FROM reporting_mart
WHERE mgmt_group_label = 'MG 6'
UNION ALL
SELECT 'Filter 2: Akhir pekan (2024-06-29..30) & Ada stockout',
       count(*),
       round(sum(sale_amount), 4),
       round(sum(abs_err_ma4) / sum(sale_amount), 6),
       round(sum(abs_err_lag7) / sum(sale_amount), 6),
       round(sum(signed_err_ma4) / sum(sale_amount), 6),
       round(sum(stockout_day_flag)::numeric / count(*), 6)
FROM reporting_mart
WHERE dt BETWEEN DATE '2024-06-29' AND DATE '2024-06-30'
  AND stockout_day_flag = 1;
