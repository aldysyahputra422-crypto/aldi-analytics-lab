DO $$
BEGIN
    -- Lossless round trip: the mart rebuilt from 3NF + star equals staging, both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT m.complaint_id, m.date_received, m.product, m.sub_product, m.issue, m.sub_issue,
                   pr.public_response_text, m.company, m.state,
                   (SELECT string_agg(t.tag_name, ', ' ORDER BY t.tag_name)
                      FROM complaint_tag ct JOIN tag t USING (tag_id)
                     WHERE ct.complaint_id = m.complaint_id),
                   m.submitted_via, m.date_received + m.days_to_company, m.company_response, m.timely_response
            FROM reporting_mart m JOIN complaint c USING (complaint_id)
            LEFT JOIN public_response pr USING (public_response_id)
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch'; END IF;

    IF (SELECT ROW(count(*), count(DISTINCT complaint_id), sum(late_flag), sum(monetary_relief_flag),
                   sum(any_relief_flag), sum(older_american_flag), sum(servicemember_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(23074::bigint, 23074::bigint, 823::bigint, 3103::bigint, 4152::bigint,
                            2354::bigint, 1957::bigint)
    THEN RAISE EXCEPTION 'snapshot totals mismatch'; END IF;

    IF (SELECT ROW((SELECT count(*) FROM product), (SELECT count(*) FROM sub_product),
                   (SELECT count(*) FROM issue), (SELECT count(*) FROM sub_issue),
                   (SELECT count(*) FROM company), (SELECT count(*) FROM state),
                   (SELECT count(*) FROM channel), (SELECT count(*) FROM company_response),
                   (SELECT count(*) FROM public_response), (SELECT count(*) FROM tag),
                   (SELECT count(*) FROM complaint), (SELECT count(*) FROM complaint_tag),
                   (SELECT count(*) FROM fact_complaint)))
       IS DISTINCT FROM ROW(2::bigint, 12::bigint, 21::bigint, 19::bigint, 436::bigint, 57::bigint,
                            4::bigint, 4::bigint, 9::bigint, 2::bigint, 23074::bigint, 4311::bigint,
                            23074::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- Negative tests: each must be rejected by a declared constraint.
    BEGIN
        INSERT INTO complaint SELECT complaint_id + 900000000, date_received, date_received - 1,
               company_id, sub_product_id, issue_id, sub_issue_id, state_code, channel_id,
               response_id, public_response_id, timely_response FROM complaint LIMIT 1;
        RAISE EXCEPTION 'sent-before-received accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint SELECT complaint_id + 900000000, date_received, date_sent_to_company,
               -1, sub_product_id, issue_id, sub_issue_id, state_code, channel_id,
               response_id, public_response_id, timely_response FROM complaint LIMIT 1;
        RAISE EXCEPTION 'orphan company accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint SELECT c.complaint_id + 900000000, c.date_received, c.date_sent_to_company,
               c.company_id, c.sub_product_id, c.issue_id,
               (SELECT sub_issue_id FROM sub_issue WHERE issue_id <> c.issue_id LIMIT 1),
               c.state_code, c.channel_id, c.response_id, c.public_response_id, c.timely_response
        FROM complaint c LIMIT 1;
        RAISE EXCEPTION 'sub-issue of another issue accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint SELECT * FROM complaint LIMIT 1;
        RAISE EXCEPTION 'duplicate complaint accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint_tag SELECT * FROM complaint_tag LIMIT 1;
        RAISE EXCEPTION 'duplicate tag link accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;
    BEGIN
        INSERT INTO fact_complaint SELECT complaint_id + 900000000, date_key, product_key, issue_key,
               company_key, geography_key, channel_key, response_key, 1, 2, 0, 0, 0, 0, 0
        FROM fact_complaint LIMIT 1;
        RAISE EXCEPTION 'invalid late flag accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO fact_complaint SELECT complaint_id + 900000000, date_key, product_key, issue_key,
               company_key, geography_key, channel_key, response_key, 1, 0, 1, 0, 0, 0, 0
        FROM fact_complaint LIMIT 1;
        RAISE EXCEPTION 'monetary relief without any relief accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO channel (channel_id, channel_name) VALUES (99, '   ');
        RAISE EXCEPTION 'blank channel name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
