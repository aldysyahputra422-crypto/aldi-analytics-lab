DO $$
BEGIN
    IF EXISTS (
        WITH restored AS (
            SELECT month_start, product, issue, complaints, late, monetary
            FROM reporting_mart
        )
        (TABLE restored EXCEPT ALL TABLE stage)
        UNION ALL
        (TABLE stage EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'round trip mismatch'; END IF;
    IF (SELECT ROW(count(*),sum(complaints),sum(late),sum(monetary),sum(timely))
        FROM reporting_mart) IS DISTINCT FROM ROW(260::bigint,23074::bigint,823::bigint,3103::bigint,22251::bigint)
    THEN RAISE EXCEPTION 'snapshot mismatch'; END IF;
    BEGIN
        INSERT INTO complaint_month VALUES ('2024-01-01',1,1,1,2,0);
        RAISE EXCEPTION 'invalid count accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint_month VALUES ('2024-01-01',-1,1,1,0,0);
        RAISE EXCEPTION 'invalid FK accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
    BEGIN
        INSERT INTO complaint_month SELECT * FROM complaint_month LIMIT 1;
        RAISE EXCEPTION 'duplicate accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;
END $$;
