-- One row per pick unit, denormalized from the star for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
SELECT f.pick_id,
       w.wave_number,
       d.full_date AS wave_date,
       d.month_start,
       d.week_start,
       p.reference,
       p.abc_code,
       f.size_us,
       l.location_code,
       l.aisle_code,
       CASE WHEN l.is_mapped THEN 'Mapped' ELSE 'Unmapped' END AS location_mapped,
       o.operator_name,
       w.wave_number::text || '|' || l.location_code AS wave_location_key,
       w.location_band,
       f.quantity_to_pick,
       f.first_wave_flag,
       f.first_wave_loc_flag,
       f.unmatched_loc_flag,
       f.high_loc_wave_first_flag
FROM fact_pick f
JOIN dim_date d USING (date_key)
JOIN dim_wave w USING (wave_key)
JOIN dim_product p USING (product_key)
JOIN dim_location l USING (location_key)
JOIN dim_operator o USING (operator_key);
