ALTER TABLE abc_class
    ADD CONSTRAINT abc_code_domain CHECK (abc_code IN ('A', 'B', 'C')),
    ADD CHECK (length(trim(class_label)) > 0);

ALTER TABLE product
    ADD CHECK (length(trim(reference)) > 0),
    ADD CHECK (length(trim(sector)) > 0);

ALTER TABLE aisle
    ADD CONSTRAINT aisle_code_nonblank CHECK (length(trim(aisle_code)) > 0),
    ADD CONSTRAINT zone_group_domain CHECK (zone_group IN ('Standard rack', 'Unmapped / reserve'));

ALTER TABLE storage_location
    ADD CHECK (length(trim(location_code)) > 0),
    ADD CONSTRAINT mapped_coords_consistent CHECK (
        (is_mapped AND coord_x IS NOT NULL AND coord_y IS NOT NULL AND coord_z IS NOT NULL)
        OR (NOT is_mapped AND coord_x IS NULL AND coord_y IS NULL AND coord_z IS NULL)
    );

ALTER TABLE operator
    ADD CONSTRAINT operator_name_nonblank CHECK (length(trim(operator_name)) > 0);

ALTER TABLE wave
    ADD CONSTRAINT wave_date_scope CHECK (wave_date BETWEEN DATE '2023-09-01' AND DATE '2023-10-19'),
    ADD CONSTRAINT wave_orders_positive CHECK (order_count > 0),
    ADD CONSTRAINT wave_ordered_units_positive CHECK (ordered_units > 0);

ALTER TABLE pick_event
    ADD CONSTRAINT pick_qty_is_one CHECK (quantity_to_pick = 1),
    ADD CONSTRAINT pick_size_positive CHECK (size_us > 0),
    ADD CONSTRAINT pick_size_flag_consistent CHECK (size_nonstandard_flag = (size_us > 20));
