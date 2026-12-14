-- name: kpi
SELECT count(*) AS tests,
       sum(fail_flag) AS fails,
       sum(pass_flag) AS passes,
       round(sum(fail_flag)::numeric / count(*), 6) AS fail_rate,
       round(sum(pass_flag)::numeric / count(*), 6) AS pass_rate,
       count(DISTINCT test_date) AS active_days,
       (SELECT count(*) FROM dim_date) AS calendar_days,
       count(DISTINCT week_start) AS weeks,
       count(DISTINCT week_start) FILTER (WHERE low_base_flag = 0 AND partial_week_flag = 0) AS full_adequate_weeks,
       sum(duplicate_ts_flag) AS duplicate_ts_rows
FROM reporting_mart;

-- name: weekly
WITH overall AS (
    SELECT sum(fail_flag)::numeric / count(*) AS p_bar FROM reporting_mart
),
stable AS (
    SELECT sum(fail_flag)::numeric / count(*) AS p0
    FROM reporting_mart
    WHERE week_label BETWEEN '2008-W35' AND '2008-W39'
),
agg AS (
    SELECT d.week_start,
           d.iso_week,
           d.week_label,
           d.is_partial_week,
           count(*) AS tests,
           sum(f.fail_flag) AS fails,
           sum(f.pass_flag) AS passes,
           count(DISTINCT d.full_date) AS active_days,
           min(d.full_date) AS first_test_date,
           max(d.full_date) AS last_test_date
    FROM fact_test_result f
    JOIN dim_date d USING (date_key)
    GROUP BY d.week_start, d.iso_week, d.week_label, d.is_partial_week
)
SELECT a.week_start,
       a.iso_week,
       a.week_label,
       a.tests,
       a.fails,
       a.passes,
       round(a.fails::numeric / a.tests, 6) AS fail_rate,
       round(a.passes::numeric / a.tests, 6) AS pass_rate,
       round(o.p_bar + 3 * sqrt(o.p_bar * (1 - o.p_bar) / a.tests), 6) AS ucl_3sigma,
       round(o.p_bar + 2 * sqrt(o.p_bar * (1 - o.p_bar) / a.tests), 6) AS ucl_2sigma,
       round(s.p0 + 3 * sqrt(s.p0 * (1 - s.p0) / a.tests), 6) AS ucl_stable_3sigma,
       a.active_days,
       a.first_test_date,
       a.last_test_date,
       a.is_partial_week::int AS partial_week_flag,
       (a.tests < 30)::int AS low_base_flag,
       (a.tests >= 30 AND a.fails::numeric / a.tests > o.p_bar + 3 * sqrt(o.p_bar * (1 - o.p_bar) / a.tests))::int AS alert_ucl3,
       (a.tests >= 30 AND a.fails::numeric / a.tests > o.p_bar + 2 * sqrt(o.p_bar * (1 - o.p_bar) / a.tests))::int AS alert_ucl2,
       (a.tests >= 30 AND a.fails::numeric / a.tests > s.p0 + 3 * sqrt(s.p0 * (1 - s.p0) / a.tests))::int AS alert_stable3
FROM agg a
CROSS JOIN overall o
CROSS JOIN stable s
ORDER BY a.week_start;

-- name: monthly
SELECT month_start,
       to_char(month_start, 'YYYY-MM') AS month_label,
       count(*) AS tests,
       sum(fail_flag) AS fails,
       sum(pass_flag) AS passes,
       round(sum(fail_flag)::numeric / count(*), 6) AS fail_rate,
       round(sum(pass_flag)::numeric / count(*), 6) AS pass_rate,
       count(DISTINCT test_date) AS active_days
FROM reporting_mart
GROUP BY month_start
ORDER BY month_start;

-- name: daily
SELECT d.full_date AS test_date,
       d.week_label,
       d.day_name,
       coalesce(count(f.source_row), 0) AS tests,
       coalesce(sum(f.fail_flag), 0) AS fails,
       coalesce(sum(f.pass_flag), 0) AS passes,
       CASE WHEN count(f.source_row) = 0 THEN NULL
            ELSE round(sum(f.fail_flag)::numeric / count(f.source_row), 6) END AS fail_rate
FROM dim_date d
LEFT JOIN fact_test_result f USING (date_key)
GROUP BY d.full_date, d.week_label, d.day_name
ORDER BY d.full_date;

-- name: daily_exceptions
SELECT test_date,
       week_label,
       day_name,
       count(*) AS tests,
       sum(fail_flag) AS fails,
       round(sum(fail_flag)::numeric / count(*), 6) AS fail_rate
FROM reporting_mart
GROUP BY test_date, week_label, day_name
HAVING sum(fail_flag) >= 3
ORDER BY fails DESC, fail_rate DESC, test_date;

-- name: phases
WITH tagged AS (
    SELECT *,
           CASE
               WHEN week_label IN ('2008-W29', '2008-W30') THEN '1. Awal basis <30 (W29-W30)'
               WHEN week_label IN ('2008-W31', '2008-W32', '2008-W33', '2008-W34') THEN '2. Lonjakan I (W31-W34)'
               WHEN week_label IN ('2008-W35', '2008-W36', '2008-W37', '2008-W38', '2008-W39') THEN '3. Stabil (W35-W39)'
               WHEN week_label IN ('2008-W40', '2008-W41') THEN '4. Lonjakan II (W40-W41)'
               ELSE '5. Akhir parsial (W42)'
           END AS phase
    FROM reporting_mart
),
tot AS (
    SELECT count(*)::numeric AS all_tests, sum(fail_flag)::numeric AS all_fails FROM reporting_mart
)
SELECT t.phase,
       count(*) AS tests,
       sum(t.fail_flag) AS fails,
       sum(t.pass_flag) AS passes,
       round(sum(t.fail_flag)::numeric / count(*), 6) AS fail_rate,
       round(count(*)::numeric / tot.all_tests, 6) AS share_tests,
       round(sum(t.fail_flag)::numeric / tot.all_fails, 6) AS share_fails
FROM tagged t
CROSS JOIN tot
GROUP BY t.phase, tot.all_tests, tot.all_fails
ORDER BY t.phase;

-- name: shift
SELECT s.shift_order,
       s.shift_name,
       count(*) AS tests,
       sum(f.fail_flag) AS fails,
       sum(f.pass_flag) AS passes,
       round(sum(f.fail_flag)::numeric / count(*), 6) AS fail_rate,
       round(sum(f.pass_flag)::numeric / count(*), 6) AS pass_rate
FROM fact_test_result f
JOIN dim_shift s USING (shift_key)
GROUP BY s.shift_order, s.shift_name
ORDER BY s.shift_order;

-- name: weekday
SELECT d.iso_weekday,
       d.day_name,
       count(*) AS tests,
       sum(f.fail_flag) AS fails,
       sum(f.pass_flag) AS passes,
       round(sum(f.fail_flag)::numeric / count(*), 6) AS fail_rate
FROM fact_test_result f
JOIN dim_date d USING (date_key)
GROUP BY d.iso_weekday, d.day_name
ORDER BY d.iso_weekday;

-- name: duplicate_timestamps
SELECT test_timestamp,
       count(*) AS rows_at_ts,
       sum(fail_flag) AS fails,
       sum(pass_flag) AS passes,
       (count(DISTINCT raw_label) > 1)::int AS mixed_label_flag,
       min(source_row) AS first_source_row,
       max(source_row) AS last_source_row
FROM reporting_mart
GROUP BY test_timestamp
HAVING count(*) > 1
ORDER BY test_timestamp;

-- name: filter_scenarios
-- Reconciliation scenarios for Looker Studio: default + 2 filter combinations.
SELECT 'Default (semua data)' AS scenario,
       count(*) AS tests,
       sum(fail_flag) AS fails,
       sum(pass_flag) AS passes,
       round(sum(fail_flag)::numeric / count(*), 6) AS fail_rate,
       round(sum(pass_flag)::numeric / count(*), 6) AS pass_rate
FROM reporting_mart
UNION ALL
SELECT 'Minggu penuh & basis >=30 (W31-W41)' AS scenario,
       count(*),
       sum(fail_flag),
       sum(pass_flag),
       round(sum(fail_flag)::numeric / count(*), 6),
       round(sum(pass_flag)::numeric / count(*), 6)
FROM reporting_mart
WHERE partial_week_flag = 0 AND low_base_flag = 0
UNION ALL
SELECT 'Agustus 2008 + Shift Pagi (08-15)' AS scenario,
       count(*),
       sum(fail_flag),
       sum(pass_flag),
       round(sum(fail_flag)::numeric / count(*), 6),
       round(sum(pass_flag)::numeric / count(*), 6)
FROM reporting_mart
WHERE month_start = DATE '2008-08-01' AND shift_name = 'Pagi (08-15)';
