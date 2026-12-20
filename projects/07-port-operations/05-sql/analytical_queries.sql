-- name: kpi
SELECT count(*) AS total_rows,
       count(DISTINCT period_code) AS semesters,
       count(DISTINCT economy_code) AS economies_incl_world,
       count(DISTINCT economy_code) FILTER (WHERE is_world_flag = 0) AS countries,
       count(DISTINCT market_code) AS markets_incl_all,
       sum(has_calls_flag) AS rows_with_calls,
       sum(has_median_days_flag) AS rows_with_median_days,
       sum(calls) FILTER (WHERE economy_code = '360' AND market_code = '00') AS idn_total_calls_2018_2023,
       sum(calls) FILTER (WHERE economy_code = '360' AND market_code <> '00') AS idn_specific_calls_sum,
       max(calls) FILTER (WHERE economy_code = '360' AND market_code = '00' AND period_code = '2018S01') AS idn_calls_2018s1,
       max(calls) FILTER (WHERE economy_code = '360' AND market_code = '00' AND period_code = '2023S02') AS idn_calls_2023s2,
       max(median_days) FILTER (WHERE economy_code = '360' AND market_code = '00' AND period_code = '2018S01') AS idn_median_days_2018s1,
       max(median_days) FILTER (WHERE economy_code = '360' AND market_code = '00' AND period_code = '2023S02') AS idn_median_days_2023s2,
       max(median_hours) FILTER (WHERE economy_code = '360' AND market_code = '00' AND period_code = '2023S02') AS idn_median_hours_2023s2,
       max(median_days) FILTER (WHERE economy_code = '0000' AND market_code = '00' AND period_code = '2023S02') AS world_median_days_2023s2,
       max(median_days) FILTER (WHERE economy_code = '702' AND market_code = '00' AND period_code = '2023S02') AS sgp_median_days_2023s2
FROM reporting_mart;

-- name: indonesia_semester
SELECT period_code, period_label, period_start,
       max(calls) FILTER (WHERE market_code = '00') AS all_ships_calls,
       max(calls_yoy_pct) FILTER (WHERE market_code = '00') AS all_ships_yoy_pct,
       max(median_days) FILTER (WHERE market_code = '00') AS all_ships_median_days,
       max(median_hours) FILTER (WHERE market_code = '00') AS all_ships_median_hours,
       max(calls) FILTER (WHERE market_code = '02') AS liquid_bulk_calls,
       max(median_days) FILTER (WHERE market_code = '02') AS liquid_bulk_median_days,
       max(calls) FILTER (WHERE market_code = '03') AS container_calls,
       max(median_days) FILTER (WHERE market_code = '03') AS container_median_days,
       max(calls) FILTER (WHERE market_code = '04') AS dry_breakbulk_calls,
       max(median_days) FILTER (WHERE market_code = '04') AS dry_breakbulk_median_days,
       max(calls) FILTER (WHERE market_code = '05') AS dry_bulk_calls,
       max(median_days) FILTER (WHERE market_code = '05') AS dry_bulk_median_days,
       max(calls) FILTER (WHERE market_code = '07') AS lpg_calls,
       max(median_days) FILTER (WHERE market_code = '07') AS lpg_median_days,
       max(calls) FILTER (WHERE market_code = '08') AS lng_calls,
       max(median_days) FILTER (WHERE market_code = '08') AS lng_median_days
FROM reporting_mart
WHERE economy_code = '360'
GROUP BY period_code, period_label, period_start
ORDER BY period_code;

-- name: indonesia_market_summary
WITH idn AS (
    SELECT * FROM reporting_mart WHERE economy_code = '360'
),
tot AS (
    SELECT sum(calls) AS total_calls FROM idn WHERE market_code = '00'
)
SELECT i.market_code,
       i.market_name,
       i.segment_name,
       i.is_all_ships_flag,
       sum(i.calls) AS calls_2018_2023,
       round(sum(i.calls)::numeric / (SELECT total_calls FROM tot), 4) AS share_of_total_calls,
       max(i.calls) FILTER (WHERE i.period_code = '2018S01') AS calls_2018s1,
       max(i.calls) FILTER (WHERE i.period_code = '2022S02') AS calls_2022s2,
       max(i.calls) FILTER (WHERE i.period_code = '2023S02') AS calls_2023s2,
       round(max(i.calls) FILTER (WHERE i.period_code = '2023S02')::numeric
             / NULLIF(max(i.calls) FILTER (WHERE i.period_code = '2018S01'), 0) - 1, 4) AS calls_chg_18s1_23s2,
       max(i.calls_yoy_pct) FILTER (WHERE i.period_code = '2023S02') AS calls_yoy_2023s2,
       max(i.median_days) FILTER (WHERE i.period_code = '2018S01') AS median_days_2018s1,
       max(i.median_days) FILTER (WHERE i.period_code = '2023S02') AS median_days_2023s2,
       max(i.median_hours) FILTER (WHERE i.period_code = '2023S02') AS median_hours_2023s2,
       min(i.median_days) AS median_days_min,
       max(i.median_days) AS median_days_max,
       max(i.avg_size_gt) FILTER (WHERE i.period_code = '2023S02') AS avg_size_gt_2023s2,
       max(i.avg_capacity_dwt) FILTER (WHERE i.period_code = '2023S02') AS avg_dwt_2023s2,
       max(i.avg_capacity_teu) FILTER (WHERE i.period_code = '2023S02') AS avg_teu_2023s2
FROM idn i
GROUP BY i.market_code, i.market_name, i.segment_name, i.is_all_ships_flag
ORDER BY i.is_all_ships_flag DESC, calls_2018_2023 DESC;

-- name: benchmark_2023s2_all
WITH w AS (
    SELECT median_days AS w_days FROM reporting_mart
    WHERE period_code = '2023S02' AND economy_code = '0000' AND market_code = '00'
)
SELECT economy_code, economy_name, region_name, benchmark_group, is_world_flag,
       calls, calls_prev_year, calls_yoy_pct,
       median_days, median_hours,
       round(median_days / (SELECT w_days FROM w), 4) AS ratio_to_world_median,
       avg_age_years, avg_size_gt
FROM reporting_mart
WHERE period_code = '2023S02' AND market_code = '00'
ORDER BY median_days DESC NULLS LAST, economy_name;

-- name: benchmark_2023s2_market
WITH w AS (
    SELECT market_code, median_days AS w_days
    FROM reporting_mart
    WHERE period_code = '2023S02' AND economy_code = '0000'
)
SELECT m.market_code, m.market_name, m.economy_code, m.economy_name, m.benchmark_group,
       m.calls, m.calls_yoy_pct, m.median_days, m.median_hours,
       w.w_days AS world_median_days,
       round(m.median_days / NULLIF(w.w_days, 0), 4) AS ratio_to_world,
       m.avg_size_gt, m.avg_capacity_dwt, m.avg_capacity_teu
FROM reporting_mart m
JOIN w USING (market_code)
WHERE m.period_code = '2023S02' AND m.is_all_ships_flag = 0 AND m.median_days IS NOT NULL
ORDER BY m.market_code, m.median_days DESC;

-- name: exception_table_2023s2
WITH w AS (
    SELECT market_code, median_days AS w_days
    FROM reporting_mart
    WHERE period_code = '2023S02' AND economy_code = '0000'
)
SELECT m.economy_name, m.benchmark_group, m.market_name,
       m.calls, m.calls_yoy_pct, m.median_days, m.median_hours,
       w.w_days AS world_median_days,
       round(m.median_days - w.w_days, 4) AS gap_vs_world_days,
       round(m.median_days / NULLIF(w.w_days, 0), 4) AS ratio_to_world
FROM reporting_mart m
JOIN w USING (market_code)
WHERE m.period_code = '2023S02'
  AND m.is_world_flag = 0
  AND m.is_all_ships_flag = 0
  AND m.median_days IS NOT NULL
ORDER BY m.median_days DESC, m.calls DESC;

-- name: indonesia_vs_peers_2023s2
SELECT m.market_code, m.market_name,
       max(m.median_days) FILTER (WHERE m.economy_code = '360') AS idn_days,
       max(m.median_hours) FILTER (WHERE m.economy_code = '360') AS idn_hours,
       max(m.median_days) FILTER (WHERE m.economy_code = '0000') AS world_days,
       max(m.median_days) FILTER (WHERE m.economy_code = '702') AS sgp_days,
       max(m.median_days) FILTER (WHERE m.economy_code = '608') AS phl_days,
       max(m.median_days) FILTER (WHERE m.economy_code = '156') AS chn_days,
       max(m.median_days) FILTER (WHERE m.economy_code = '392') AS jpn_days,
       max(m.median_days) FILTER (WHERE m.economy_code = '410') AS kor_days,
       round(max(m.median_days) FILTER (WHERE m.economy_code = '360')
             / NULLIF(max(m.median_days) FILTER (WHERE m.economy_code = '0000'), 0), 4) AS idn_vs_world_ratio,
       round(max(m.median_days) FILTER (WHERE m.economy_code = '360')
             / NULLIF(max(m.median_days) FILTER (WHERE m.economy_code = '702'), 0), 4) AS idn_vs_sgp_ratio
FROM reporting_mart m
WHERE m.period_code = '2023S02'
  AND m.economy_code IN ('360', '0000', '702', '608', '156', '392', '410')
GROUP BY m.market_code, m.market_name
ORDER BY m.market_code;

-- name: vessel_size_benchmark
SELECT economy_code, economy_name, market_code, market_name,
       max(avg_size_gt) FILTER (WHERE period_code = '2018S01') AS avg_gt_2018s1,
       max(avg_size_gt) FILTER (WHERE period_code = '2023S02') AS avg_gt_2023s2,
       max(avg_capacity_dwt) FILTER (WHERE period_code = '2023S02') AS avg_dwt_2023s2,
       max(avg_capacity_teu) FILTER (WHERE period_code = '2023S02') AS avg_teu_2023s2,
       max(max_capacity_teu) FILTER (WHERE period_code = '2023S02') AS max_teu_2023s2,
       max(avg_age_years) FILTER (WHERE period_code = '2023S02') AS avg_age_2023s2
FROM reporting_mart
WHERE economy_code IN ('360', '0000', '702', '608', '156', '392', '410')
  AND market_code IN ('00', '02', '03', '05')
GROUP BY economy_code, economy_name, market_code, market_name
ORDER BY market_code, avg_gt_2023s2 DESC NULLS LAST;

-- name: coverage_gaps
SELECT economy_code, economy_name,
       count(*) AS total_rows,
       sum(1 - has_calls_flag) AS missing_calls_rows,
       sum(1 - has_median_days_flag) AS missing_median_days_rows,
       count(*) FILTER (WHERE calls_status = 'Not publishable') AS calls_not_publishable,
       count(*) FILTER (WHERE median_days_status = 'Not publishable') AS days_not_publishable,
       count(*) FILTER (WHERE median_days_status = 'Not available or not separately reported') AS days_not_reported
FROM reporting_mart
GROUP BY economy_code, economy_name
ORDER BY missing_calls_rows DESC, missing_median_days_rows DESC, economy_code;

-- name: region_2023s2_calls
SELECT benchmark_group,
       count(DISTINCT economy_code) AS economies,
       sum(calls) FILTER (WHERE is_all_ships_flag = 1) AS all_ships_calls,
       sum(calls) FILTER (WHERE is_all_ships_flag = 0) AS specific_markets_calls_sum,
       sum(calls) FILTER (WHERE market_code = '03') AS container_calls,
       sum(calls) FILTER (WHERE market_code = '05') AS dry_bulk_calls,
       sum(calls) FILTER (WHERE market_code = '02') AS liquid_bulk_calls
FROM reporting_mart
WHERE period_code = '2023S02'
GROUP BY benchmark_group
ORDER BY all_ships_calls DESC;
