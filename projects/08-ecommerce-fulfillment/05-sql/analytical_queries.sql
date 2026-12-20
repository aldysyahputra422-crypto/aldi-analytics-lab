-- name: kpi
SELECT count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(on_time_flag) / sum(delivered_eval_flag), 2) AS on_time_pct,
       round(100.0 * sum(late_flag) / sum(delivered_eval_flag), 2) AS late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       count(*) FILTER (WHERE order_status = 'unavailable') AS unavailable,
       count(DISTINCT customer_state) AS states,
       (SELECT count(*) FROM customer_account) AS customer_accounts,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY lead_time_days) FILTER (WHERE delivered_eval_flag = 1) AS median_lead_time_days,
       round(avg(days_vs_estimate) FILTER (WHERE late_flag = 1), 2) AS avg_days_late,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY days_vs_estimate) FILTER (WHERE late_flag = 1) AS median_days_late
FROM reporting_mart;

-- name: monthly
SELECT month_start,
       count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(on_time_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS on_time_pct,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days
FROM reporting_mart
GROUP BY month_start
ORDER BY month_start;

-- name: quarterly
SELECT 'Q' || extract(quarter FROM purchase_date)::int AS quarter,
       count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(on_time_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS on_time_pct,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days
FROM reporting_mart
GROUP BY extract(quarter FROM purchase_date)
ORDER BY extract(quarter FROM purchase_date);

-- name: region
SELECT ibge_region,
       count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct,
       round(100.0 * sum(late_flag) / (SELECT sum(late_flag) FROM reporting_mart), 2) AS share_of_late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days
FROM reporting_mart
GROUP BY ibge_region
ORDER BY late_pct DESC, late DESC;

-- name: state
SELECT customer_state,
       state_name,
       ibge_region,
       count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct,
       round(100.0 * sum(late_flag) / (SELECT sum(late_flag) FROM reporting_mart), 2) AS share_of_late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY lead_time_days) FILTER (WHERE delivered_eval_flag = 1) AS median_lead_time_days
FROM reporting_mart
GROUP BY customer_state, state_name, ibge_region
ORDER BY late DESC, delivered_eval DESC;

-- name: status
SELECT order_status,
       status_group,
       count(*) AS orders,
       round(100.0 * count(*) / (SELECT count(*) FROM reporting_mart), 2) AS share_pct
FROM reporting_mart
GROUP BY order_status, status_group
ORDER BY orders DESC, order_status;

-- name: rj_monthly
SELECT month_start,
       sum(delivered_eval_flag) FILTER (WHERE customer_state = 'RJ') AS rj_delivered,
       sum(late_flag) FILTER (WHERE customer_state = 'RJ') AS rj_late,
       round(100.0 * sum(late_flag) FILTER (WHERE customer_state = 'RJ')
             / NULLIF(sum(delivered_eval_flag) FILTER (WHERE customer_state = 'RJ'), 0), 2) AS rj_late_pct,
       sum(delivered_eval_flag) FILTER (WHERE customer_state <> 'RJ') AS non_rj_delivered,
       sum(late_flag) FILTER (WHERE customer_state <> 'RJ') AS non_rj_late,
       round(100.0 * sum(late_flag) FILTER (WHERE customer_state <> 'RJ')
             / NULLIF(sum(delivered_eval_flag) FILTER (WHERE customer_state <> 'RJ'), 0), 2) AS non_rj_late_pct,
       round(100.0 * sum(late_flag) FILTER (WHERE customer_state = 'RJ')
             / NULLIF(sum(late_flag), 0), 2) AS rj_share_of_late_pct
FROM reporting_mart
GROUP BY month_start
ORDER BY month_start;

-- name: excluding_rj
SELECT slice,
       sum(delivered_eval_flag) AS all_delivered,
       sum(late_flag) AS all_late,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS all_late_pct,
       sum(delivered_eval_flag) FILTER (WHERE customer_state <> 'RJ') AS no_rj_delivered,
       sum(late_flag) FILTER (WHERE customer_state <> 'RJ') AS no_rj_late,
       round(100.0 * sum(late_flag) FILTER (WHERE customer_state <> 'RJ')
             / NULLIF(sum(delivered_eval_flag) FILTER (WHERE customer_state <> 'RJ'), 0), 2) AS no_rj_late_pct
FROM (
    SELECT 'Setahun 2017' AS slice, 1 AS ord, customer_state, delivered_eval_flag, late_flag FROM reporting_mart
    UNION ALL
    SELECT 'Q4 2017 (Okt-Des)', 2, customer_state, delivered_eval_flag, late_flag FROM reporting_mart WHERE month_start >= DATE '2017-10-01'
    UNION ALL
    SELECT 'Nov-Des 2017', 3, customer_state, delivered_eval_flag, late_flag FROM reporting_mart WHERE month_start >= DATE '2017-11-01'
    UNION ALL
    SELECT 'November 2017', 4, customer_state, delivered_eval_flag, late_flag FROM reporting_mart WHERE month_start = DATE '2017-11-01'
    UNION ALL
    SELECT 'Desember 2017', 5, customer_state, delivered_eval_flag, late_flag FROM reporting_mart WHERE month_start = DATE '2017-12-01'
    UNION ALL
    SELECT 'Wilayah Sudeste (2017)', 6, customer_state, delivered_eval_flag, late_flag FROM reporting_mart WHERE ibge_region = 'Sudeste'
) s
GROUP BY slice, ord
ORDER BY ord;

-- name: quarter_region
SELECT 'Q' || extract(quarter FROM purchase_date)::int AS quarter,
       ibge_region,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct
FROM reporting_mart
GROUP BY extract(quarter FROM purchase_date), ibge_region
ORDER BY extract(quarter FROM purchase_date), ibge_region;

-- name: state_month_alerts
SELECT month_start,
       customer_state,
       state_name,
       ibge_region,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct
FROM reporting_mart
GROUP BY month_start, customer_state, state_name, ibge_region
HAVING sum(delivered_eval_flag) >= 100
   AND 100.0 * sum(late_flag) / sum(delivered_eval_flag) > 10.0
ORDER BY month_start, late_pct DESC;

-- name: anomalies
SELECT 'delivered_without_date' AS anomaly, count(*) AS affected_orders
FROM orders o JOIN order_status os USING (status_id)
WHERE os.is_delivered AND o.delivered_date IS NULL
UNION ALL
SELECT 'carrier_after_delivered_date', count(*)
FROM orders WHERE carrier_date IS NOT NULL AND delivered_date IS NOT NULL AND delivered_date < carrier_date
UNION ALL
SELECT 'carrier_after_delivered_ts', count(*)
FROM orders WHERE carrier_after_delivered
UNION ALL
SELECT 'approved_after_carrier_date', count(*)
FROM orders WHERE approved_date IS NOT NULL AND carrier_date IS NOT NULL AND carrier_date < approved_date
UNION ALL
SELECT 'approved_after_carrier_ts', count(*)
FROM orders WHERE approved_after_carrier;

-- name: looker_scenarios
SELECT scenario,
       count(*) AS orders,
       sum(delivered_eval_flag) AS delivered_eval,
       sum(on_time_flag) AS on_time,
       sum(late_flag) AS late,
       round(100.0 * sum(on_time_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS on_time_pct,
       round(100.0 * sum(late_flag) / NULLIF(sum(delivered_eval_flag), 0), 2) AS late_pct,
       sum(canceled_flag) AS canceled,
       round(100.0 * sum(canceled_flag) / count(*), 2) AS cancel_pct,
       round(avg(lead_time_days) FILTER (WHERE delivered_eval_flag = 1), 2) AS avg_lead_time_days
FROM (
    SELECT 'Default: Semua 2017' AS scenario, 1 AS ord, * FROM reporting_mart
    UNION ALL
    SELECT 'Filter 1: Nov-Des 2017', 2, * FROM reporting_mart WHERE purchase_date >= DATE '2017-11-01'
    UNION ALL
    SELECT 'Filter 2: Wilayah Nordeste', 3, * FROM reporting_mart WHERE ibge_region = 'Nordeste'
    UNION ALL
    SELECT 'Filter 3: Negara Bagian RJ (Nov-Des 2017)', 4, * FROM reporting_mart WHERE customer_state = 'RJ' AND purchase_date >= DATE '2017-11-01'
) s
GROUP BY scenario, ord
ORDER BY ord;
