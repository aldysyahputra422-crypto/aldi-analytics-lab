-- One row per test result, denormalized from the star schema for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
WITH weekly_n AS (
    SELECT d.week_start, count(*) AS week_tests
    FROM fact_test_result f
    JOIN dim_date d USING (date_key)
    GROUP BY d.week_start
)
SELECT f.source_row,
       f.test_timestamp,
       d.full_date AS test_date,
       d.month_start,
       d.week_start,
       d.week_label,
       d.day_name,
       s.hour_of_day,
       s.shift_name,
       o.raw_label,
       o.outcome_label,
       f.test_count,
       f.fail_flag,
       f.pass_flag,
       d.is_partial_week::int AS partial_week_flag,
       (wn.week_tests < 30)::int AS low_base_flag,
       f.duplicate_ts_flag
FROM fact_test_result f
JOIN dim_date d USING (date_key)
JOIN dim_shift s USING (shift_key)
JOIN dim_outcome o USING (outcome_key)
JOIN weekly_n wn ON wn.week_start = d.week_start;
