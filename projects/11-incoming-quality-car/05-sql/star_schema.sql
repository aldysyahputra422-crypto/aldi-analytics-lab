SET search_path TO p11;

CREATE VIEW dim_date AS
SELECT recheck_date AS date_key, day_name, extract(isodow FROM recheck_date)::int AS iso_dow FROM recheck_day;
CREATE VIEW dim_surface AS SELECT surface_id, surface_label FROM surface_condition;
CREATE VIEW fact_recheck AS
SELECT source_row, recheck_date AS date_key, surface_id, ok_qty, ng_qty, oleng_04_qty, oleng_05_qty,
       ok_qty + ng_qty + oleng_04_qty + oleng_05_qty AS checked_qty
FROM recheck_batch;
