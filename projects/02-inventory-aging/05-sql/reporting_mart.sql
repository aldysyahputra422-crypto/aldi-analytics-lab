-- One row per (lot_id, as_of), denormalized from the star for Google Sheets and Looker Studio (SIMULASI).
-- Balances are semi-additive: filter to a single as_of date before summing stock_value_idr or qty.
CREATE VIEW reporting_mart AS
SELECT dl.lot_id,
       d.full_date AS as_of,
       d.is_latest_snapshot::int AS is_latest_snapshot,
       ds.sku_code AS sku,
       ds.sku_name,
       ds.category_name AS category,
       ds.zone_name AS storage_zone,
       ds.temp_range_c,
       sup.supplier_name AS supplier,
       ds.uom,
       dl.received_on,
       dl.expires_on,
       f.qty,
       f.unit_cost_idr,
       f.stock_value_idr,
       f.age_days,
       f.days_to_expiry,
       eb.bucket_label AS expiry_bucket,
       f.expired_flag,
       f.at_risk_flag,
       f.active_lot_flag,
       f.expired_value_idr,
       f.at_risk_value_idr,
       f.cold_chain_flag,
       f.fefo_priority_flag
FROM fact_lot_balance f
JOIN dim_date d USING (date_key)
JOIN dim_lot dl USING (lot_key)
JOIN dim_sku ds USING (sku_key)
JOIN dim_supplier sup USING (supplier_key)
JOIN dim_expiry_bucket eb USING (bucket_key);
