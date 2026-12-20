-- Staging: one row per UCI SECOM in-house test result (clean CSV, unnamed signals excluded).
CREATE TEMP TABLE stage (
    source_row     integer PRIMARY KEY,
    test_timestamp timestamp NOT NULL,
    test_date      date NOT NULL,
    test_time      time NOT NULL,
    hour_of_day    smallint NOT NULL,
    raw_label      smallint NOT NULL,
    outcome_label  text NOT NULL
) ON COMMIT DROP;

-- 3NF operational model (5 tables)
CREATE TABLE test_outcome (
    outcome_id    smallint PRIMARY KEY,
    raw_label     smallint NOT NULL UNIQUE,
    outcome_label text NOT NULL UNIQUE,
    fail_flag     smallint NOT NULL,
    pass_flag     smallint NOT NULL
);

CREATE TABLE production_week (
    week_start      date PRIMARY KEY,
    iso_year        smallint NOT NULL,
    iso_week        smallint NOT NULL,
    week_label      text NOT NULL UNIQUE,
    is_partial_week boolean NOT NULL,
    UNIQUE (iso_year, iso_week)
);

CREATE TABLE production_date (
    test_date   date PRIMARY KEY,
    week_start  date NOT NULL REFERENCES production_week,
    month_start date NOT NULL,
    iso_weekday smallint NOT NULL,
    day_name    text NOT NULL,
    is_weekend  boolean NOT NULL
);

CREATE TABLE hour_shift (
    hour_of_day smallint PRIMARY KEY,
    shift_name  text NOT NULL,
    shift_order smallint NOT NULL
);

CREATE TABLE test_result (
    source_row     integer PRIMARY KEY,
    test_timestamp timestamp NOT NULL,
    test_date      date NOT NULL REFERENCES production_date,
    hour_of_day    smallint NOT NULL REFERENCES hour_shift,
    outcome_id     smallint NOT NULL REFERENCES test_outcome
);

CREATE INDEX test_result_date_idx    ON test_result (test_date);
CREATE INDEX test_result_outcome_idx ON test_result (outcome_id);
CREATE INDEX test_result_ts_idx      ON test_result (test_timestamp);
CREATE INDEX production_date_wk_idx  ON production_date (week_start);
