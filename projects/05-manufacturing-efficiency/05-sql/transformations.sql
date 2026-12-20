-- Populate 3NF tables deterministically from stage and the 91-day calendar span.
INSERT INTO test_outcome (outcome_id, raw_label, outcome_label, fail_flag, pass_flag)
VALUES
    (1, -1, 'Lolos', 0, 1),
    (2,  1, 'Gagal', 1, 0);

INSERT INTO production_week (week_start, iso_year, iso_week, week_label, is_partial_week)
SELECT w.week_start,
       extract(isoyear FROM w.week_start)::smallint,
       extract(week FROM w.week_start)::smallint,
       to_char(w.week_start, 'IYYY-"W"IW'),
       (w.week_start < DATE '2008-07-19' OR w.week_start + 6 > DATE '2008-10-17')
FROM (
    SELECT DISTINCT date_trunc('week', d)::date AS week_start
    FROM generate_series(DATE '2008-07-19', DATE '2008-10-17', INTERVAL '1 day') AS g(d)
) w
ORDER BY w.week_start;

INSERT INTO production_date (test_date, week_start, month_start, iso_weekday, day_name, is_weekend)
SELECT d::date,
       date_trunc('week', d)::date,
       date_trunc('month', d)::date,
       extract(isodow FROM d)::smallint,
       CASE extract(isodow FROM d)::int
           WHEN 1 THEN 'Senin'
           WHEN 2 THEN 'Selasa'
           WHEN 3 THEN 'Rabu'
           WHEN 4 THEN 'Kamis'
           WHEN 5 THEN 'Jumat'
           WHEN 6 THEN 'Sabtu'
           WHEN 7 THEN 'Minggu'
       END,
       extract(isodow FROM d) IN (6, 7)
FROM generate_series(DATE '2008-07-19', DATE '2008-10-17', INTERVAL '1 day') AS g(d)
ORDER BY d;

INSERT INTO hour_shift (hour_of_day, shift_name, shift_order)
SELECT h,
       CASE
           WHEN h BETWEEN 0 AND 7  THEN 'Malam (00-07)'
           WHEN h BETWEEN 8 AND 15 THEN 'Pagi (08-15)'
           ELSE 'Sore (16-23)'
       END,
       CASE
           WHEN h BETWEEN 0 AND 7  THEN 1
           WHEN h BETWEEN 8 AND 15 THEN 2
           ELSE 3
       END
FROM generate_series(0, 23) AS g(h);

INSERT INTO test_result (source_row, test_timestamp, test_date, hour_of_day, outcome_id)
SELECT s.source_row, s.test_timestamp, s.test_date, s.hour_of_day, o.outcome_id
FROM stage s
JOIN test_outcome o ON o.raw_label = s.raw_label
ORDER BY s.source_row;
