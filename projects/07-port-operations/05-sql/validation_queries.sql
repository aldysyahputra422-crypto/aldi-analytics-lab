DO $$
BEGIN
    -- 1. Lossless round trip: 3NF + star mart rebuilt equals staging in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT m.period_code::text,
                   m.period_label::text,
                   m.year_num,
                   m.semester_num,
                   m.period_start,
                   m.economy_code,
                   m.economy_name,
                   m.market_code::text,
                   m.market_name,
                   m.calls,
                   NULLIF(m.calls_status, 'Reported'),
                   m.median_days,
                   NULLIF(m.median_days_status, 'Reported'),
                   m.avg_age_years,
                   m.avg_size_gt,
                   m.avg_capacity_dwt,
                   m.avg_capacity_teu,
                   m.max_size_gt,
                   m.max_capacity_dwt,
                   m.max_capacity_teu
            FROM reporting_mart m
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch'; END IF;

    -- 2. Snapshot totals and double-counting guard: All ships (00) == sum of 8 specific markets for every cell with All ships.
    IF (SELECT ROW(count(*), sum(has_calls_flag), sum(has_median_days_flag),
                   sum(calls) FILTER (WHERE economy_code = '360' AND market_code = '00'),
                   sum(calls) FILTER (WHERE economy_code = '360' AND market_code <> '00'))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(2388::bigint, 2316::bigint, 1792::bigint, 1070979::bigint, 1070979::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    IF EXISTS (
        SELECT period_code, economy_code
        FROM reporting_mart
        WHERE has_calls_flag = 1
        GROUP BY period_code, economy_code
        HAVING max(calls) FILTER (WHERE market_code = '00')
               IS DISTINCT FROM sum(calls) FILTER (WHERE market_code <> '00')
    ) THEN RAISE EXCEPTION 'All ships does not equal sum of specific ship markets'; END IF;

    -- 3. Entity cardinalities across 3NF and star schema.
    IF (SELECT ROW((SELECT count(*) FROM region),
                   (SELECT count(*) FROM economy),
                   (SELECT count(*) FROM cargo_segment),
                   (SELECT count(*) FROM commercial_market),
                   (SELECT count(*) FROM period),
                   (SELECT count(*) FROM missing_status),
                   (SELECT count(*) FROM port_call_observation),
                   (SELECT count(*) FROM dim_period),
                   (SELECT count(*) FROM dim_economy),
                   (SELECT count(*) FROM dim_market),
                   (SELECT count(*) FROM dim_missing_status),
                   (SELECT count(*) FROM fact_port_call)))
       IS DISTINCT FROM ROW(6::bigint, 23::bigint, 5::bigint, 9::bigint, 12::bigint, 2::bigint,
                            2388::bigint, 12::bigint, 23::bigint, 9::bigint, 3::bigint, 2388::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- 4. Negative constraint tests (8 tests): each invalid insert MUST fail with the declared constraint.
    BEGIN
        INSERT INTO port_call_observation (period_code, economy_code, market_code, calls, calls_missing_id, median_days, median_days_missing_id)
        VALUES ('2023S02', '999', '00', 100, NULL, 1.0, NULL);
        RAISE EXCEPTION 'orphan economy accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO port_call_observation (period_code, economy_code, market_code, calls, calls_missing_id, median_days, median_days_missing_id)
        VALUES ('2023S02', '360', '99', 100, NULL, 1.0, NULL);
        RAISE EXCEPTION 'orphan market accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO port_call_observation SELECT * FROM port_call_observation LIMIT 1;
        RAISE EXCEPTION 'duplicate observation accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO port_call_observation (period_code, economy_code, market_code, calls, calls_missing_id, median_days, median_days_missing_id)
        VALUES ('2018S01', '124', '08', -5, NULL, 1.0, NULL);
        RAISE EXCEPTION 'negative calls accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO port_call_observation (period_code, economy_code, market_code, calls, calls_missing_id, median_days, median_days_missing_id)
        VALUES ('2018S01', '124', '08', NULL, NULL, 1.0, NULL);
        RAISE EXCEPTION 'null calls without missing status accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO port_call_observation (period_code, economy_code, market_code, calls, calls_missing_id, median_days, median_days_missing_id)
        VALUES ('2018S01', '124', '08', 10, NULL, 0, NULL);
        RAISE EXCEPTION 'zero median_days accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO period VALUES ('2023S03', '2023-S3', 2023, 3, DATE '2023-09-01');
        RAISE EXCEPTION 'invalid semester accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO economy VALUES ('361', 'Invalid World Flag', 'SEA', true);
        RAISE EXCEPTION 'non-0000 economy marked as world accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
