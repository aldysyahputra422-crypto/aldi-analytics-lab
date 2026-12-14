DO $$
DECLARE
    line_rev numeric(14, 2);
    fact_rev numeric(14, 2);
    mart_rev numeric(14, 2);
BEGIN
    -- Lossless round trip: 3NF operational tables reconstruct staging exactly in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT il.line_id,
                   il.invoice_no,
                   il.stock_code,
                   il.line_description,
                   il.quantity,
                   il.line_ts,
                   i.invoice_date,
                   il.unit_price,
                   i.customer_id,
                   co.country_name
            FROM invoice_line il
            JOIN invoice i USING (invoice_no)
            JOIN customer c USING (customer_id)
            JOIN country co USING (country_id)
            JOIN product p USING (stock_code)
        ),
        orig AS (
            SELECT line_id, invoice_no, stock_code, description, quantity,
                   invoice_ts, invoice_date, unit_price, customer_id, country
            FROM stage
        )
        (TABLE restored EXCEPT ALL TABLE orig)
        UNION ALL
        (TABLE orig EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION '3NF round trip mismatch'; END IF;

    -- Revenue reconciliation across 3NF, star schema, and reporting mart.
    SELECT round(sum(line_revenue), 2) INTO line_rev FROM invoice_line;
    SELECT sum(revenue_gbp) INTO fact_rev FROM fact_invoice;
    SELECT sum(revenue_gbp) INTO mart_rev FROM reporting_mart;
    IF line_rev IS DISTINCT FROM fact_rev OR fact_rev IS DISTINCT FROM mart_rev THEN
        RAISE EXCEPTION 'revenue mismatch: line=%, fact=%, mart=%', line_rev, fact_rev, mart_rev;
    END IF;

    -- Snapshot totals check.
    IF (SELECT ROW(count(*), count(DISTINCT invoice_no), sum(is_first_invoice_flag),
                   sum(repeat_customer_flag), sum(mature_cohort_customer_flag),
                   sum(m1_retained_customer_flag), sum(revenue_gbp))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(18532::bigint, 18532::bigint, 4338::bigint,
                            2845::bigint, 3974::bigint, 940::bigint, 8911407.90::numeric)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- Entity cardinality check.
    IF (SELECT ROW((SELECT count(*) FROM country), (SELECT count(*) FROM customer),
                   (SELECT count(*) FROM product), (SELECT count(*) FROM invoice),
                   (SELECT count(*) FROM invoice_line), (SELECT count(*) FROM dim_cohort),
                   (SELECT count(*) FROM dim_customer), (SELECT count(*) FROM fact_invoice)))
       IS DISTINCT FROM ROW(37::bigint, 4338::bigint, 3665::bigint, 18532::bigint,
                            397884::bigint, 13::bigint, 4338::bigint, 18532::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- Negative tests: each must be rejected by a declared constraint.
    BEGIN
        INSERT INTO invoice SELECT * FROM invoice LIMIT 1;
        RAISE EXCEPTION 'duplicate invoice accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO invoice (invoice_no, customer_id, country_id, invoice_date, invoice_ts)
        VALUES ('999999', -1, 1, DATE '2011-01-15', TIMESTAMP '2011-01-15 10:00:00');
        RAISE EXCEPTION 'orphan customer accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO invoice (invoice_no, customer_id, country_id, invoice_date, invoice_ts)
        SELECT 'C99999', customer_id, country_id, invoice_date, invoice_ts FROM invoice LIMIT 1;
        RAISE EXCEPTION 'cancellation invoice_no accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO invoice_line (line_id, invoice_no, stock_code, line_description, line_ts, quantity, unit_price, line_revenue)
        SELECT 9999999, invoice_no, stock_code, line_description, line_ts, 0, unit_price, 0 FROM invoice_line LIMIT 1;
        RAISE EXCEPTION 'non-positive quantity accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO invoice_line (line_id, invoice_no, stock_code, line_description, line_ts, quantity, unit_price, line_revenue)
        SELECT 9999999, invoice_no, stock_code, line_description, line_ts, 2, -1.00, -2.00 FROM invoice_line LIMIT 1;
        RAISE EXCEPTION 'negative unit_price accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO country (country_id, country_name, region_group) VALUES (99, 'Testland', 'Mars');
        RAISE EXCEPTION 'invalid region_group accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO country (country_id, country_name, region_group) VALUES (99, '   ', 'International');
        RAISE EXCEPTION 'blank country_name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_invoice
        SELECT '999998', date_key, cohort_key, customer_key, country_key, 1, 1, 1, 1, 1, 10.00, 0,
               1, 0, 1, 0, 0, 0
        FROM fact_invoice LIMIT 1;
        RAISE EXCEPTION 'm1_retained without mature cohort accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
