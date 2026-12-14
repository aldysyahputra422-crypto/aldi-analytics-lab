-- Dimensional layer for reporting. Grain of fact_test_result: one UCI SECOM test result (source_row).
CREATE TABLE dim_date (
    date_key        integer PRIMARY KEY,
    full_date       date NOT NULL UNIQUE,
    month_start     date NOT NULL,
    month_label     text NOT NULL,
    week_start      date NOT NULL,
    iso_week        smallint NOT NULL,
    week_label      text NOT NULL,
    iso_weekday     smallint NOT NULL,
    day_name        text NOT NULL,
    is_weekend      boolean NOT NULL,
    is_partial_week boolean NOT NULL
);

INSERT INTO dim_date
SELECT to_char(d.test_date, 'YYYYMMDD')::int,
       d.test_date,
       d.month_start,
       to_char(d.month_start, 'YYYY-MM'),
       d.week_start,
       w.iso_week,
       w.week_label,
       d.iso_weekday,
       d.day_name,
       d.is_weekend,
       w.is_partial_week
FROM production_date d
JOIN production_week w USING (week_start)
ORDER BY d.test_date;

CREATE TABLE dim_shift (
    shift_key   smallint PRIMARY KEY,
    hour_of_day smallint NOT NULL UNIQUE,
    shift_name  text NOT NULL,
    shift_order smallint NOT NULL
);

INSERT INTO dim_shift
SELECT hour_of_day, hour_of_day, shift_name, shift_order
FROM hour_shift
ORDER BY hour_of_day;

CREATE TABLE dim_outcome (
    outcome_key   smallint PRIMARY KEY,
    raw_label     smallint NOT NULL UNIQUE,
    outcome_label text NOT NULL UNIQUE,
    fail_flag     smallint NOT NULL CHECK (fail_flag IN (0, 1)),
    pass_flag     smallint NOT NULL CHECK (pass_flag IN (0, 1)),
    CHECK (fail_flag + pass_flag = 1)
);

INSERT INTO dim_outcome
SELECT outcome_id, raw_label, outcome_label, fail_flag, pass_flag
FROM test_outcome
ORDER BY outcome_id;

CREATE TABLE fact_test_result (
    source_row        integer PRIMARY KEY,
    date_key          integer NOT NULL REFERENCES dim_date,
    shift_key         smallint NOT NULL REFERENCES dim_shift,
    outcome_key       smallint NOT NULL REFERENCES dim_outcome,
    test_timestamp    timestamp NOT NULL,
    test_count        smallint NOT NULL CHECK (test_count = 1),
    fail_flag         smallint NOT NULL CHECK (fail_flag IN (0, 1)),
    pass_flag         smallint NOT NULL CHECK (pass_flag IN (0, 1)),
    duplicate_ts_flag smallint NOT NULL CHECK (duplicate_ts_flag IN (0, 1)),
    CHECK (fail_flag + pass_flag = 1)
);

INSERT INTO fact_test_result
WITH ts_counts AS (
    SELECT test_timestamp, count(*) AS cnt
    FROM test_result
    GROUP BY test_timestamp
)
SELECT tr.source_row,
       to_char(tr.test_date, 'YYYYMMDD')::int,
       tr.hour_of_day,
       tr.outcome_id,
       tr.test_timestamp,
       1,
       o.fail_flag,
       o.pass_flag,
       (tc.cnt > 1)::int
FROM test_result tr
JOIN test_outcome o USING (outcome_id)
JOIN ts_counts tc USING (test_timestamp)
ORDER BY tr.source_row;

CREATE INDEX fact_test_date_idx    ON fact_test_result (date_key);
CREATE INDEX fact_test_outcome_idx ON fact_test_result (outcome_key);
CREATE INDEX fact_test_shift_idx   ON fact_test_result (shift_key);
