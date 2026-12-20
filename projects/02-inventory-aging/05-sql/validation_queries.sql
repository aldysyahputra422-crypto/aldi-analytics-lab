DO $$
BEGIN
    -- 1. Lossless round trip: mart + handling flags rebuilt from 3NF + star equals staging in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT m.lot_id, m.as_of, m.sku, m.sku_name, m.category, m.storage_zone,
                   m.supplier, m.uom, m.received_on, m.expires_on, m.qty, m.unit_cost_idr,
                   (SELECT string_agg(hf.flag_name, ', ' ORDER BY hf.flag_name COLLATE "C")
                      FROM lot_handling_flag lhf
                      JOIN handling_flag hf USING (flag_id)
                     WHERE lhf.lot_id = m.lot_id)
            FROM reporting_mart m
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch between stage and 3NF/star mart'; END IF;

    -- 2. Entity cardinality checks matching CONTRACT.md (40 SKUs, 4 lots/SKU = 160 lots, 12 weekly snapshots).
    IF (SELECT ROW((SELECT count(*) FROM category),
                   (SELECT count(*) FROM storage_zone),
                   (SELECT count(*) FROM supplier),
                   (SELECT count(*) FROM sku),
                   (SELECT count(*) FROM lot),
                   (SELECT count(*) FROM dim_date),
                   (SELECT count(*) FROM dim_expiry_bucket),
                   (SELECT count(*) FROM lot_balance),
                   (SELECT count(*) FROM fact_lot_balance)))
       IS DISTINCT FROM ROW(4::bigint, 3::bigint, 5::bigint, 40::bigint, 160::bigint,
                            12::bigint, 4::bigint,
                            (SELECT count(*) FROM stage),
                            (SELECT count(*) FROM stage))
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- 3. Boundary test cases on latest snapshot: -1, 0, 30, 31 days and zero-balance lots.
    IF NOT EXISTS (
        SELECT 1 FROM reporting_mart
        WHERE is_latest_snapshot = 1 AND days_to_expiry = -1 AND qty > 0
          AND expired_flag = 1 AND at_risk_flag = 0
    ) THEN RAISE EXCEPTION 'missing or misclassified -1 day boundary case'; END IF;

    IF NOT EXISTS (
        SELECT 1 FROM reporting_mart
        WHERE is_latest_snapshot = 1 AND days_to_expiry = 0 AND qty > 0
          AND expired_flag = 0 AND at_risk_flag = 1
    ) THEN RAISE EXCEPTION 'missing or misclassified 0 day boundary case'; END IF;

    IF NOT EXISTS (
        SELECT 1 FROM reporting_mart
        WHERE is_latest_snapshot = 1 AND days_to_expiry = 30 AND qty > 0
          AND expired_flag = 0 AND at_risk_flag = 1
    ) THEN RAISE EXCEPTION 'missing or misclassified 30 day boundary case'; END IF;

    IF NOT EXISTS (
        SELECT 1 FROM reporting_mart
        WHERE is_latest_snapshot = 1 AND days_to_expiry = 31 AND qty > 0
          AND expired_flag = 0 AND at_risk_flag = 0
    ) THEN RAISE EXCEPTION 'missing or misclassified 31 day boundary case'; END IF;

    IF NOT EXISTS (
        SELECT 1 FROM reporting_mart
        WHERE is_latest_snapshot = 1 AND qty = 0 AND stock_value_idr = 0 AND active_lot_flag = 0
    ) THEN RAISE EXCEPTION 'missing zero-balance lot on latest snapshot'; END IF;

    -- 4. Negative tests: every invalid insert below must be rejected by a declared constraint.
    BEGIN
        INSERT INTO lot VALUES ('LOT-999-A', 'SKU-001', 1, DATE '2026-06-01', DATE '2026-06-30', 10000);
        RAISE EXCEPTION 'shelf life below 60 days accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot VALUES ('LOT-999-B', 'SKU-001', 1, DATE '2026-01-01', DATE '2027-06-01', 10000);
        RAISE EXCEPTION 'shelf life above 365 days accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot VALUES ('LOT-999-C', 'SKU-001', 1, DATE '2026-03-01', DATE '2026-09-01', 500);
        RAISE EXCEPTION 'unit cost below Rp1,000 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot VALUES ('LOT-999-D', 'SKU-999', 1, DATE '2026-03-01', DATE '2026-09-01', 10000);
        RAISE EXCEPTION 'orphan sku accepted in lot';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot_balance VALUES ('LOT-999-A', DATE '2026-06-30', 10);
        RAISE EXCEPTION 'orphan lot accepted in lot_balance';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot_balance VALUES ('LOT-001-A', DATE '2026-06-30', 150);
        RAISE EXCEPTION 'qty above 100 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO lot_balance SELECT * FROM lot_balance LIMIT 1;
        RAISE EXCEPTION 'duplicate (lot_id, as_of) accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_lot_balance
        SELECT lot_key, date_key + 1, sku_key, supplier_key, bucket_key,
               qty, unit_cost_idr, stock_value_idr, age_days, days_to_expiry,
               1, 1, active_lot_flag, expired_value_idr, at_risk_value_idr,
               cold_chain_flag, fefo_priority_flag
        FROM fact_lot_balance LIMIT 1;
        RAISE EXCEPTION 'simultaneous expired_flag and at_risk_flag accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO category (category_id, category_name) VALUES (99, '   ');
        RAISE EXCEPTION 'blank category name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
