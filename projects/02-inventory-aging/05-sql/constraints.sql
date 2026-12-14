ALTER TABLE category ADD CONSTRAINT category_name_nonblank CHECK (length(trim(category_name)) > 0);
ALTER TABLE storage_zone
    ADD CONSTRAINT zone_name_nonblank CHECK (length(trim(zone_name)) > 0),
    ADD CONSTRAINT temp_range_nonblank CHECK (length(trim(temp_range_c)) > 0);
ALTER TABLE supplier
    ADD CONSTRAINT supplier_name_nonblank CHECK (length(trim(supplier_name)) > 0),
    ADD CONSTRAINT supplier_lead_time_pos CHECK (lead_time_days > 0);
ALTER TABLE sku
    ADD CONSTRAINT sku_code_format CHECK (sku_code ~ '^SKU-[0-9]{3}$'),
    ADD CONSTRAINT sku_name_nonblank CHECK (length(trim(sku_name)) > 0),
    ADD CONSTRAINT sku_uom_domain CHECK (uom IN ('karton', 'dus', 'pak'));
ALTER TABLE lot
    ADD CONSTRAINT lot_id_format CHECK (lot_id ~ '^LOT-[0-9]{3}-[A-D]$'),
    ADD CONSTRAINT lot_shelf_life_range CHECK (expires_on >= received_on + 60 AND expires_on <= received_on + 365),
    ADD CONSTRAINT lot_unit_cost_range CHECK (unit_cost_idr BETWEEN 1000 AND 50000);
ALTER TABLE lot_balance
    ADD CONSTRAINT lot_balance_qty_range CHECK (qty BETWEEN 0 AND 100),
    ADD CONSTRAINT lot_balance_as_of_range CHECK (as_of BETWEEN DATE '2026-04-14' AND DATE '2026-06-30');
ALTER TABLE handling_flag ADD CONSTRAINT flag_name_nonblank CHECK (length(trim(flag_name)) > 0);
