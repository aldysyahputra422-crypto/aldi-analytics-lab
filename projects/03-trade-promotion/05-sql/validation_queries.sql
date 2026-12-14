DO $$
BEGIN
    -- 1. Lossless round trip: 3NF + star + mart equals staging in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT ds.sale_id,
                   ds.sale_date,
                   s.sku_code,
                   s.sku_name,
                   b.brand_name,
                   c.category_name,
                   pc.promo_id,
                   pc.promo_name,
                   coalesce(pm.mechanic_name, 'Regular (0%)') AS mechanic_name,
                   pc.start_date AS promo_start,
                   pc.end_date AS promo_end,
                   (SELECT string_agg(t.tag_name, ', ' ORDER BY t.tag_name)
                      FROM sale_tag st JOIN tag t USING (tag_id)
                     WHERE st.sale_id = ds.sale_id) AS promo_tags,
                   s.list_price,
                   s.cost,
                   coalesce(pm.discount_rate, 0.00::numeric(4,2)) AS discount_rate,
                   ds.units
            FROM daily_sale ds
            JOIN sku s USING (sku_code)
            JOIN brand b USING (brand_id)
            JOIN category c USING (category_id)
            LEFT JOIN promo_campaign pc USING (promo_id)
            LEFT JOIN promo_mechanic pm USING (mechanic_id)
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch between 3NF and stage'; END IF;

    -- 2. Star schema row count and additive total reconciliation vs 3NF.
    IF (SELECT count(*) FROM fact_daily_sale) <> (SELECT count(*) FROM daily_sale)
       OR (SELECT sum(units) FROM fact_daily_sale) <> (SELECT sum(units) FROM daily_sale)
    THEN RAISE EXCEPTION 'fact_daily_sale row or unit count mismatch vs daily_sale'; END IF;

    -- 3. Entity cardinalities.
    IF (SELECT ROW((SELECT count(*) FROM category), (SELECT count(*) FROM brand),
                   (SELECT count(*) FROM sku), (SELECT count(*) FROM promo_mechanic),
                   (SELECT count(*) FROM promo_campaign), (SELECT count(*) FROM tag),
                   (SELECT count(*) FROM daily_sale), (SELECT count(*) FROM fact_daily_sale),
                   (SELECT count(*) FROM dim_date), (SELECT count(*) FROM dim_sku),
                   (SELECT count(*) FROM dim_promo)))
       IS DISTINCT FROM ROW(4::bigint, 8::bigint, 20::bigint, 3::bigint, 6::bigint, 3::bigint,
                            1680::bigint, 1680::bigint, 84::bigint, 20::bigint, 7::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- 4. Exact snapshot totals reconciliation (SIMULASI seed 202603).
    IF (SELECT ROW(count(*), sum(units)::bigint, sum(gross_revenue)::bigint, sum(discount_value)::bigint,
                   sum(net_revenue)::bigint, sum(cogs)::bigint, sum(gross_margin)::bigint,
                   sum(promo_flag)::bigint, sum(negative_margin_flag)::bigint, sum(zero_volume_flag)::bigint,
                   sum(breakeven_met_flag)::bigint, sum(margin_erosion_flag)::bigint,
                   (SELECT count(*) FROM sale_tag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(1680::bigint, 70075::bigint, 2090502000::bigint, 131049400::bigint,
                            1959452600::bigint, 1472651300::bigint, 486801300::bigint,
                            504::bigint, 105::bigint, 42::bigint, 100::bigint, 404::bigint,
                            688::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- 5. Negative constraint tests (8 tests): each invalid insert must be rejected.
    BEGIN
        INSERT INTO daily_sale VALUES (999999, DATE '2026-04-01', 'SKU-01', NULL, 10);
        RAISE EXCEPTION 'out-of-window sale_date accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_sale VALUES (999999, DATE '2026-01-05', 'SKU-01', NULL, 200);
        RAISE EXCEPTION 'units > 150 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_sale VALUES (999999, DATE '2026-01-05', 'SKU-99', NULL, 10);
        RAISE EXCEPTION 'orphan sku_code accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        UPDATE daily_sale SET promo_id = 'PRM-99' WHERE sale_id = 1;
        RAISE EXCEPTION 'orphan promo_id accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_sale VALUES (999999, DATE '2026-01-05', 'SKU-01', NULL, 10);
        RAISE EXCEPTION 'duplicate (sku_code, sale_date) accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO promo_mechanic VALUES (99, 'Invalid 35%', 0.35);
        RAISE EXCEPTION 'invalid discount_rate domain accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO sku VALUES ('SKU-98', 1, 'Bad Cost SKU', 20000, 19500);
        RAISE EXCEPTION 'cost outside 55-85 pct range accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO category VALUES (99, '   ');
        RAISE EXCEPTION 'blank category name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
