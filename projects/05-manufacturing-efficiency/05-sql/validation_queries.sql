DO $$
BEGIN
    -- Lossless round trip: reporting_mart rebuilt from 3NF + star equals staging in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT m.source_row,
                   m.test_timestamp,
                   m.test_date,
                   m.test_timestamp::time AS test_time,
                   m.hour_of_day,
                   m.raw_label,
                   m.outcome_label
            FROM reporting_mart m
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch'; END IF;

    -- Snapshot totals reconciliation.
    IF (SELECT ROW(count(*), count(DISTINCT source_row), sum(fail_flag), sum(pass_flag),
                   sum(partial_week_flag), sum(low_base_flag), sum(duplicate_ts_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(1567::bigint, 1567::bigint, 104::bigint, 1463::bigint,
                            107::bigint, 34::bigint, 65::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- Entity cardinality checks.
    IF (SELECT ROW((SELECT count(*) FROM test_outcome),
                   (SELECT count(*) FROM production_week),
                   (SELECT count(*) FROM production_date),
                   (SELECT count(*) FROM hour_shift),
                   (SELECT count(*) FROM test_result),
                   (SELECT count(*) FROM dim_date),
                   (SELECT count(*) FROM dim_shift),
                   (SELECT count(*) FROM dim_outcome),
                   (SELECT count(*) FROM fact_test_result)))
       IS DISTINCT FROM ROW(2::bigint, 14::bigint, 91::bigint, 24::bigint, 1567::bigint,
                            91::bigint, 24::bigint, 2::bigint, 1567::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- Negative tests: each invalid insert must be rejected by a declared constraint.
    BEGIN
        INSERT INTO test_outcome VALUES (9, 0, 'Invalid', 0, 1);
        RAISE EXCEPTION 'invalid raw_label accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO test_outcome VALUES (9, 1, 'Dual', 1, 1);
        RAISE EXCEPTION 'non-exclusive flags accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO production_week VALUES (DATE '2008-07-20', 2008, 29, '2008-W29-BAD', false);
        RAISE EXCEPTION 'non-Monday week_start accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO production_date VALUES (DATE '2008-12-01', DATE '2008-10-13', DATE '2008-12-01', 1, 'Senin', false);
        RAISE EXCEPTION 'out-of-window date accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO test_result VALUES (99999, TIMESTAMP '2008-07-19 11:55:00', DATE '2008-07-20', 11, 1);
        RAISE EXCEPTION 'timestamp-date mismatch accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO test_result VALUES (99999, TIMESTAMP '2008-07-19 11:55:00', DATE '2008-07-19', 12, 1);
        RAISE EXCEPTION 'timestamp-hour mismatch accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO test_result VALUES (99999, TIMESTAMP '2008-07-19 11:55:00', DATE '2008-07-19', 11, 99);
        RAISE EXCEPTION 'orphan outcome_id accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO test_result SELECT * FROM test_result LIMIT 1;
        RAISE EXCEPTION 'duplicate source_row accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_test_result
        SELECT source_row + 90000, date_key, shift_key, outcome_key, test_timestamp, 1, 1, 1, 0
        FROM fact_test_result LIMIT 1;
        RAISE EXCEPTION 'invalid fact flags accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO hour_shift VALUES (24, 'Invalid', 1);
        RAISE EXCEPTION 'hour_of_day = 24 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
