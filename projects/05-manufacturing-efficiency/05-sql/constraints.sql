ALTER TABLE test_outcome
    ADD CONSTRAINT outcome_raw_domain CHECK (raw_label IN (-1, 1)),
    ADD CONSTRAINT outcome_flags_binary CHECK (fail_flag IN (0, 1) AND pass_flag IN (0, 1)),
    ADD CONSTRAINT outcome_flags_exclusive CHECK (fail_flag + pass_flag = 1),
    ADD CONSTRAINT outcome_label_nonblank CHECK (length(trim(outcome_label)) > 0);

ALTER TABLE production_week
    ADD CONSTRAINT week_iso_range CHECK (iso_week BETWEEN 1 AND 53),
    ADD CONSTRAINT week_monday CHECK (extract(isodow FROM week_start) = 1),
    ADD CONSTRAINT week_label_nonblank CHECK (length(trim(week_label)) > 0);

ALTER TABLE production_date
    ADD CONSTRAINT date_window CHECK (test_date BETWEEN DATE '2008-07-19' AND DATE '2008-10-17'),
    ADD CONSTRAINT date_weekday_range CHECK (iso_weekday BETWEEN 1 AND 7),
    ADD CONSTRAINT date_week_alignment CHECK (test_date >= week_start AND test_date <= week_start + 6),
    ADD CONSTRAINT date_day_name_nonblank CHECK (length(trim(day_name)) > 0);

ALTER TABLE hour_shift
    ADD CONSTRAINT hour_range CHECK (hour_of_day BETWEEN 0 AND 23),
    ADD CONSTRAINT shift_order_range CHECK (shift_order BETWEEN 1 AND 3),
    ADD CONSTRAINT shift_name_nonblank CHECK (length(trim(shift_name)) > 0);

ALTER TABLE test_result
    ADD CONSTRAINT result_row_positive CHECK (source_row >= 1),
    ADD CONSTRAINT result_ts_matches_date CHECK (test_timestamp::date = test_date),
    ADD CONSTRAINT result_ts_matches_hour CHECK (extract(hour FROM test_timestamp)::smallint = hour_of_day);
