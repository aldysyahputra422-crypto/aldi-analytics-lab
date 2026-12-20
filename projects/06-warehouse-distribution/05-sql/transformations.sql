-- Surrogate keys follow byte order (COLLATE "C") so every rebuild assigns identical ids.
INSERT INTO abc_class (abc_code, class_label) VALUES
    ('A', 'Class A (fast-moving)'),
    ('B', 'Class B (medium-moving)'),
    ('C', 'Class C (slow-moving)');

INSERT INTO product
SELECT row_number() OVER (ORDER BY p.reference COLLATE "C"), p.reference, p.abc_code, p.sector
FROM product_reference p
WHERE p.reference IN (SELECT DISTINCT reference FROM stage);

INSERT INTO aisle
SELECT s.aisle_code,
       CASE WHEN bool_or(lr.location_code IS NOT NULL) THEN 'Standard rack' ELSE 'Unmapped / reserve' END
FROM (SELECT DISTINCT location_code, aisle_code FROM stage) s
LEFT JOIN location_reference lr USING (location_code)
GROUP BY s.aisle_code
ORDER BY s.aisle_code COLLATE "C";

INSERT INTO storage_location
SELECT row_number() OVER (ORDER BY s.location_code COLLATE "C"),
       s.location_code, s.aisle_code, (lr.location_code IS NOT NULL),
       lr.coord_x, lr.coord_y, lr.coord_z
FROM (SELECT DISTINCT location_code, aisle_code FROM stage) s
LEFT JOIN location_reference lr USING (location_code);

INSERT INTO operator
SELECT row_number() OVER (ORDER BY operator_name COLLATE "C"), operator_name
FROM (SELECT DISTINCT operator_name FROM stage) s;

INSERT INTO wave
SELECT wr.wave_number, wr.wave_date, wr.order_count, wr.ordered_units
FROM wave_reference wr
WHERE wr.wave_number IN (SELECT DISTINCT wave_number FROM stage);

INSERT INTO wave_operator
SELECT DISTINCT s.wave_number, o.operator_id
FROM stage s
JOIN operator o ON o.operator_name = s.operator_name;

INSERT INTO pick_event
SELECT s.pick_id, s.wave_number, p.product_id, sl.location_id, o.operator_id,
       s.size_us, s.size_nonstandard_flag, s.quantity_to_pick
FROM stage s
JOIN product p ON p.reference = s.reference
JOIN storage_location sl ON sl.location_code = s.location_code
JOIN operator o ON o.operator_name = s.operator_name;
