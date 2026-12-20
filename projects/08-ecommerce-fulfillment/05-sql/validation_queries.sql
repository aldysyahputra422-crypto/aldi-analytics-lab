DO $$
BEGIN
    -- 1. Lossless round trip: 3NF reconstruction equals stage in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT o.order_id, o.customer_id, ca.customer_unique_id, os.status_code,
                   o.purchase_date, o.approved_date, o.carrier_date, o.delivered_date, o.estimated_date,
                   c.state_code, o.carrier_after_delivered, o.approved_after_carrier
            FROM orders o
            JOIN customer c USING (customer_id)
            JOIN customer_account ca USING (account_id)
            JOIN order_status os USING (status_id)
            JOIN brazil_state bs USING (state_code)
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION '3NF round trip mismatch'; END IF;

    -- 2. Snapshot totals on reporting_mart.
    IF (SELECT ROW(count(*), count(DISTINCT order_id), sum(delivered_eval_flag),
                   sum(on_time_flag), sum(late_flag), sum(canceled_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(45101::bigint, 45101::bigint, 43426::bigint,
                            40973::bigint, 2453::bigint, 265::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- 3. Entity cardinalities across 3NF and star schema.
    IF (SELECT ROW((SELECT count(*) FROM brazil_state),
                   (SELECT count(*) FROM order_status),
                   (SELECT count(*) FROM customer_account),
                   (SELECT count(*) FROM customer),
                   (SELECT count(*) FROM orders),
                   (SELECT count(*) FROM dim_date),
                   (SELECT count(*) FROM dim_geography),
                   (SELECT count(*) FROM dim_status),
                   (SELECT count(*) FROM fact_order)))
       IS DISTINCT FROM ROW(27::bigint, 8::bigint, 43713::bigint, 45101::bigint, 45101::bigint,
                            365::bigint, 27::bigint, 8::bigint, 45101::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- 4. Negative tests: every invalid write must be rejected by a declared constraint.
    BEGIN
        INSERT INTO orders (order_id, customer_id, status_id, purchase_date, delivered_date, estimated_date,
                            carrier_after_delivered, approved_after_carrier)
        SELECT 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', customer_id, status_id, DATE '2017-05-10',
               DATE '2017-05-09', DATE '2017-05-20', false, false
        FROM orders LIMIT 1;
        RAISE EXCEPTION 'delivered-before-purchase accepted';
    EXCEPTION WHEN check_violation OR unique_violation THEN NULL; END;

    -- Test delivered-before-purchase with a fresh valid customer.
    BEGIN
        INSERT INTO customer_account VALUES (999999, 'ffffffffffffffffffffffffffffffff');
        INSERT INTO customer VALUES ('eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee', 999999, 'SP');
        INSERT INTO orders VALUES (
            'dddddddddddddddddddddddddddddddd', 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee', 1,
            DATE '2017-05-10', NULL, NULL, DATE '2017-05-09', DATE '2017-05-20', false, false
        );
        RAISE EXCEPTION 'delivered-before-purchase accepted';
    EXCEPTION WHEN check_violation THEN
        DELETE FROM customer WHERE customer_id = 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee';
        DELETE FROM customer_account WHERE account_id = 999999;
    END;

    BEGIN
        INSERT INTO customer_account VALUES (999998, 'fffffffffffffffffffffffffffffffe');
        INSERT INTO customer VALUES ('eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeed', 999998, 'SP');
        INSERT INTO orders VALUES (
            'dddddddddddddddddddddddddddddddc', 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeed', 1,
            DATE '2017-05-10', NULL, NULL, NULL, DATE '2017-05-01', false, false
        );
        RAISE EXCEPTION 'estimated-before-purchase accepted';
    EXCEPTION WHEN check_violation THEN
        DELETE FROM customer WHERE customer_id = 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeed';
        DELETE FROM customer_account WHERE account_id = 999998;
    END;

    BEGIN
        INSERT INTO customer_account VALUES (999997, 'fffffffffffffffffffffffffffffffd');
        INSERT INTO customer VALUES ('eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeec', 999997, 'SP');
        INSERT INTO orders VALUES (
            'dddddddddddddddddddddddddddddddb', 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeec', 1,
            DATE '2018-01-01', NULL, NULL, NULL, DATE '2018-01-15', false, false
        );
        RAISE EXCEPTION 'purchase outside 2017 accepted';
    EXCEPTION WHEN check_violation THEN
        DELETE FROM customer WHERE customer_id = 'eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeec';
        DELETE FROM customer_account WHERE account_id = 999997;
    END;

    BEGIN
        INSERT INTO orders VALUES (
            'ddddddddddddddddddddddddddddddda', '00000000000000000000000000000000', 1,
            DATE '2017-05-10', NULL, NULL, NULL, DATE '2017-05-20', false, false
        );
        RAISE EXCEPTION 'orphan customer accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO customer VALUES ('cccccccccccccccccccccccccccccccc', 1, 'ZZ');
        RAISE EXCEPTION 'orphan state accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO orders SELECT * FROM orders LIMIT 1;
        RAISE EXCEPTION 'duplicate order accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_order
        SELECT 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', date_key, geography_key, status_key,
               1, 1, 1, 1, 0, 0, 5, 0
        FROM fact_order LIMIT 1;
        RAISE EXCEPTION 'inconsistent on_time + late flags accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO brazil_state VALUES ('XX', '   ', 'Sudeste');
        RAISE EXCEPTION 'blank state name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
