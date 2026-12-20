DO $$
BEGIN
    -- Lossless round trip: 3NF + star mart rebuilt equals staging in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT m.pick_id, m.wave_number, m.wave_date, m.reference, m.size_us,
                   (f.size_nonstandard_flag = 1), m.quantity_to_pick,
                   m.location_code, m.aisle_code, m.operator_name
            FROM reporting_mart m
            JOIN fact_pick f USING (pick_id)
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch'; END IF;

    -- Snapshot totals check.
    IF (SELECT ROW(count(*), count(DISTINCT pick_id), sum(quantity_to_pick),
                   sum(first_wave_flag), sum(first_wave_loc_flag),
                   sum(high_loc_wave_first_flag), sum(unmatched_loc_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(36465::bigint, 36465::bigint, 36465::bigint,
                            1568::bigint, 18865::bigint, 386::bigint, 1818::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- Entity cardinality check across 3NF and star fact.
    IF (SELECT ROW((SELECT count(*) FROM abc_class),
                   (SELECT count(*) FROM product),
                   (SELECT count(*) FROM aisle),
                   (SELECT count(*) FROM storage_location),
                   (SELECT count(*) FROM operator),
                   (SELECT count(*) FROM wave),
                   (SELECT count(*) FROM wave_operator),
                   (SELECT count(*) FROM pick_event),
                   (SELECT count(*) FROM fact_pick)))
       IS DISTINCT FROM ROW(3::bigint, 171::bigint, 14::bigint, 1081::bigint,
                            10::bigint, 1568::bigint, 1591::bigint, 36465::bigint, 36465::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- Join preservation: wave-level order reconciliation must not inflate picked units.
    IF (SELECT sum(picked_units) FROM dim_wave) <> 36465
       OR (SELECT sum(unique_locations) FROM dim_wave) <> 18865
    THEN RAISE EXCEPTION 'wave aggregation mismatch'; END IF;

    -- Negative tests: each must be rejected by a declared constraint.
    BEGIN
        INSERT INTO pick_event
        SELECT pick_id + 9000000, wave_number, product_id, location_id, operator_id,
               size_us, size_nonstandard_flag, 2
        FROM pick_event LIMIT 1;
        RAISE EXCEPTION 'quantity_to_pick != 1 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO pick_event
        SELECT pick_id + 9000000, wave_number, -1, location_id, operator_id,
               size_us, size_nonstandard_flag, 1
        FROM pick_event LIMIT 1;
        RAISE EXCEPTION 'orphan product accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO pick_event
        SELECT p.pick_id + 9000000, p.wave_number, p.product_id, p.location_id,
               (SELECT o.operator_id FROM operator o
                 WHERE NOT EXISTS (SELECT 1 FROM wave_operator wo
                                    WHERE wo.wave_number = p.wave_number
                                      AND wo.operator_id = o.operator_id)
                 LIMIT 1),
               p.size_us, p.size_nonstandard_flag, 1
        FROM pick_event p LIMIT 1;
        RAISE EXCEPTION 'operator not assigned to wave accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO pick_event SELECT * FROM pick_event LIMIT 1;
        RAISE EXCEPTION 'duplicate pick_id accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO wave_operator SELECT * FROM wave_operator LIMIT 1;
        RAISE EXCEPTION 'duplicate wave_operator accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO storage_location (location_id, location_code, aisle_code, is_mapped, coord_x, coord_y, coord_z)
        VALUES (9999, 'Z-99-99', 'I', TRUE, NULL, 0, 1);
        RAISE EXCEPTION 'mapped location without coordinates accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_pick
        SELECT pick_id + 9000000, date_key, wave_key, product_key, location_key, operator_key,
               size_us, 1, 0, 1, 0, 0, 1
        FROM fact_pick LIMIT 1;
        RAISE EXCEPTION 'high_loc_wave_first_flag without first_wave_flag accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO operator (operator_id, operator_name) VALUES (999, '   ');
        RAISE EXCEPTION 'blank operator name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
