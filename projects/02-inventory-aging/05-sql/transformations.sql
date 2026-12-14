-- Surrogate keys follow byte order (COLLATE "C") so every rebuild assigns the same ids.
INSERT INTO category
SELECT row_number() OVER (ORDER BY category COLLATE "C"), category
FROM (SELECT DISTINCT category FROM stage) s;

INSERT INTO storage_zone
SELECT row_number() OVER (ORDER BY r.zone_name COLLATE "C"), r.zone_name, r.temp_range_c
FROM zone_reference r
WHERE r.zone_name IN (SELECT storage_zone FROM stage);

INSERT INTO supplier
SELECT row_number() OVER (ORDER BY r.supplier_name COLLATE "C"), r.supplier_name, r.lead_time_days
FROM supplier_reference r
WHERE r.supplier_name IN (SELECT supplier FROM stage);

INSERT INTO sku
SELECT s.sku, s.sku_name, c.category_id, z.zone_id, s.uom
FROM (SELECT DISTINCT sku, sku_name, category, storage_zone, uom FROM stage) s
JOIN category c ON c.category_name = s.category
JOIN storage_zone z ON z.zone_name = s.storage_zone
ORDER BY s.sku COLLATE "C";

INSERT INTO lot
SELECT s.lot_id, s.sku, sup.supplier_id, s.received_on, s.expires_on, s.unit_cost_idr
FROM (SELECT DISTINCT lot_id, sku, supplier, received_on, expires_on, unit_cost_idr FROM stage) s
JOIN supplier sup ON sup.supplier_name = s.supplier
ORDER BY s.lot_id COLLATE "C";

INSERT INTO lot_balance
SELECT lot_id, as_of, qty
FROM stage
ORDER BY as_of, lot_id COLLATE "C";

INSERT INTO handling_flag
SELECT row_number() OVER (ORDER BY f COLLATE "C"), f
FROM (
    SELECT DISTINCT unnest(string_to_array(handling_flags, ', ')) AS f
    FROM stage
    WHERE handling_flags IS NOT NULL
) s;

INSERT INTO lot_handling_flag
SELECT s.lot_id, hf.flag_id
FROM (
    SELECT DISTINCT lot_id, unnest(string_to_array(handling_flags, ', ')) AS flag_name
    FROM stage
    WHERE handling_flags IS NOT NULL
) s
JOIN handling_flag hf ON hf.flag_name = s.flag_name
ORDER BY s.lot_id COLLATE "C", hf.flag_id;
