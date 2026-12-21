SET search_path TO p11;

CREATE VIEW reporting_mart AS
SELECT f.source_row, f.date_key AS recheck_date, d.day_name, s.surface_label AS surface,
       f.ok_qty, f.ng_qty, f.oleng_04_qty, f.oleng_05_qty, f.checked_qty,
       f.oleng_04_qty + f.oleng_05_qty AS borderline_qty
FROM fact_recheck f JOIN dim_date d USING (date_key) JOIN dim_surface s USING (surface_id);
