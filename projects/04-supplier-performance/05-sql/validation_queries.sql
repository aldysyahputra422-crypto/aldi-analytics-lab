DO $$
BEGIN
    -- Lossless round trip: 3NF + star reconstructed to staging equals stage in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT a.ocid, a.award_id, a.award_date,
                   p.buyer_id, b.buyer_name, b.buyer_type_code, bt.buyer_type_name,
                   p.procuring_entity_id, pe.procuring_entity_name,
                   c.category_code, c.category_label,
                   sc.subcategory_code, sc.subcategory_label,
                   p.tender_date_published, p.tender_min_value_idr,
                   a.award_value_idr, a.currency_code,
                   (SELECT string_agg(s.supplier_code, ', ' ORDER BY s.supplier_code COLLATE "C")
                      FROM award_supplier asup JOIN supplier s USING (supplier_id)
                     WHERE asup.ocid = a.ocid AND asup.award_id = a.award_id) AS supplier_codes,
                   (SELECT count(*)::smallint FROM award_supplier asup
                     WHERE asup.ocid = a.ocid AND asup.award_id = a.award_id) AS supplier_count,
                   p.placeholder_pub_date, p.has_status_note
            FROM award a
            JOIN procurement_process p USING (ocid)
            JOIN procuring_entity pe USING (procuring_entity_id)
            JOIN procurement_subcategory sc USING (subcategory_id)
            JOIN procurement_category c USING (category_id)
            LEFT JOIN buyer b USING (buyer_id)
            LEFT JOIN buyer_type bt USING (buyer_type_code)
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION '3NF round trip mismatch'; END IF;

    -- Zero fan-out check: reporting_mart row count and sum(award_value_idr) equal stage exactly.
    IF (SELECT ROW(count(*), sum(award_value_idr), sum(tender_min_value_idr)) FROM reporting_mart)
       IS DISTINCT FROM
       (SELECT ROW(count(*), sum(award_value_idr), sum(tender_min_value_idr)) FROM stage)
    THEN RAISE EXCEPTION 'reporting_mart totals mismatch stage'; END IF;

    -- Snapshot totals check
    IF (SELECT ROW(count(*), count(DISTINCT ocid), sum(eligible_concentration_flag),
                   sum(multi_supplier_flag), sum(placeholder_pub_date_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(19594::bigint, 19594::bigint, 19590::bigint, 1::bigint, 48::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    -- Entity cardinality check
    IF (SELECT ROW((SELECT count(*) FROM buyer_type),
                   (SELECT count(*) FROM buyer),
                   (SELECT count(*) FROM procuring_entity),
                   (SELECT count(*) FROM procurement_category),
                   (SELECT count(*) FROM procurement_subcategory),
                   (SELECT count(*) FROM currency),
                   (SELECT count(*) FROM supplier),
                   (SELECT count(*) FROM procurement_process),
                   (SELECT count(*) FROM award),
                   (SELECT count(*) FROM award_supplier),
                   (SELECT count(*) FROM fact_award)))
       IS DISTINCT FROM ROW(7::bigint, 553::bigint, 558::bigint, 2::bigint, 3::bigint,
                            1::bigint, 6654::bigint, 19594::bigint, 19594::bigint,
                            19595::bigint, 19594::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- Negative tests: each invalid write must be rejected by a declared constraint.
    BEGIN
        INSERT INTO award SELECT ocid, award_id || '-bad1', DATE '2022-12-31', award_value_idr, currency_code
        FROM award LIMIT 1;
        RAISE EXCEPTION 'award outside 2023 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO award SELECT ocid, award_id || '-bad2', award_date, 0, currency_code
        FROM award LIMIT 1;
        RAISE EXCEPTION 'zero award_value_idr accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO procurement_process
        SELECT ocid || '-bad3', buyer_id, procuring_entity_id, subcategory_id,
               DATE '1970-01-01', tender_min_value_idr, false, false
        FROM procurement_process LIMIT 1;
        RAISE EXCEPTION 'placeholder 1970 pub date accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO procurement_process
        SELECT ocid || '-bad4', 'NO_SUCH_BUYER', procuring_entity_id, subcategory_id,
               tender_date_published, tender_min_value_idr, placeholder_pub_date, has_status_note
        FROM procurement_process LIMIT 1;
        RAISE EXCEPTION 'orphan buyer_id accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO award SELECT * FROM award LIMIT 1;
        RAISE EXCEPTION 'duplicate (ocid, award_id) accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO award_supplier SELECT * FROM award_supplier LIMIT 1;
        RAISE EXCEPTION 'duplicate award_supplier accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_award
        SELECT ocid || '-bad7', award_id || '-bad7', date_key, buyer_key, procuring_entity_key,
               category_key, supplier_key, 1, award_value_idr, tender_min_value_idr,
               award_to_min_ratio, 2, 1, 0, 1, 0, 10
        FROM fact_award LIMIT 1;
        RAISE EXCEPTION 'multi-supplier marked eligible accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO buyer_type (buyer_type_code, buyer_type_name) VALUES ('Z', '   ');
        RAISE EXCEPTION 'blank buyer_type_name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
