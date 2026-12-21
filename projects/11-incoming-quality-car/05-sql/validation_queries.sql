SET search_path TO p11;

DO $$
DECLARE r record;
BEGIN
    -- Column totals must equal the Total row printed in Lampiran 1.
    SELECT sum(ok_qty) ok, sum(ng_qty) ng, sum(oleng_04_qty) o4, sum(oleng_05_qty) o5, count(*) n INTO r FROM reporting_mart;
    IF (r.ok, r.ng, r.o4, r.o5, r.n) IS DISTINCT FROM (3987::bigint, 1022::bigint, 912::bigint, 563::bigint, 13::bigint) THEN
        RAISE EXCEPTION 'Totals do not reconcile with Lampiran 1: %', r;
    END IF;
    -- Round trip: staging -> 3NF -> mart -> staging.
    IF EXISTS (
        (SELECT source_row, recheck_date, day_name, surface, ok_qty, ng_qty, oleng_04_qty, oleng_05_qty FROM stage
         EXCEPT ALL
         SELECT source_row, recheck_date, day_name, surface, ok_qty, ng_qty, oleng_04_qty, oleng_05_qty FROM reporting_mart)
        UNION ALL
        (SELECT source_row, recheck_date, day_name, surface, ok_qty, ng_qty, oleng_04_qty, oleng_05_qty FROM reporting_mart
         EXCEPT ALL
         SELECT source_row, recheck_date, day_name, surface, ok_qty, ng_qty, oleng_04_qty, oleng_05_qty FROM stage)) THEN
        RAISE EXCEPTION 'Round trip mismatch between stage and reporting_mart';
    END IF;
    IF (SELECT count(*) FROM case_event) <> (SELECT count(*) FROM stage_event) THEN
        RAISE EXCEPTION 'Event count mismatch';
    END IF;
    -- Negative tests: each invalid insert must be rejected by a declared constraint.
    BEGIN
        INSERT INTO recheck_batch VALUES (99, 1, DATE '2026-10-24', 1, -1, 0, 0, 0);
        RAISE EXCEPTION 'negative quantity accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO recheck_batch VALUES (99, 1, DATE '2026-10-24', 1, 0, 0, 0, 0);
        RAISE EXCEPTION 'empty sub-batch accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO recheck_batch VALUES (99, 1, DATE '2026-10-25', 1, 1, 0, 0, 0);
        RAISE EXCEPTION 'unknown recheck day accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
    BEGIN
        INSERT INTO recheck_batch VALUES (99, 1, DATE '2026-10-24', 9, 1, 0, 0, 0);
        RAISE EXCEPTION 'unknown surface accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
    BEGIN
        INSERT INTO recheck_day VALUES (DATE '2026-11-01', 'Senin');
        RAISE EXCEPTION 'wrong day name accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO lot VALUES ('20260903', 1, DATE '2026-09-02', 'OK');
        RAISE EXCEPTION 'lot number not matching arrival accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO lot VALUES ('20260930', 1, DATE '2026-09-30', 'Lolos');
        RAISE EXCEPTION 'unknown incoming result accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO case_event VALUES ('X1', NULL, 'IQC', 'x', 'Lisan', true, NULL, 'x');
        RAISE EXCEPTION 'verbal event marked as written accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO case_event VALUES ('X2', NULL, 'IQC', 'x', 'WhatsApp', false, NULL, 'x');
        RAISE EXCEPTION 'unknown channel accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
    BEGIN
        INSERT INTO case_event VALUES ('X3', NULL, 'IQC', 'x', 'CAR', true, 9, 'x');
        RAISE EXCEPTION 'unknown BPM step accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;
END $$;
