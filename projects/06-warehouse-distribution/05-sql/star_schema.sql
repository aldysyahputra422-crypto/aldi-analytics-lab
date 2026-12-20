-- Dimensional layer for reporting. Grain of fact_pick: one pick unit (pick_id).
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    month_start  date NOT NULL,
    week_start   date NOT NULL,
    month_number smallint NOT NULL,
    iso_weekday  smallint NOT NULL
);
INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d, date_trunc('month', d)::date,
       date_trunc('week', d)::date, extract(month FROM d), extract(isodow FROM d)
FROM generate_series(DATE '2023-09-01', DATE '2023-10-19', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_wave (
    wave_key         integer PRIMARY KEY,
    wave_number      integer NOT NULL UNIQUE,
    wave_date        date NOT NULL,
    order_count      integer NOT NULL,
    ordered_units    integer NOT NULL,
    picked_units     integer NOT NULL,
    unique_locations smallint NOT NULL,
    unique_aisles    smallint NOT NULL,
    operator_count   smallint NOT NULL,
    location_band    text NOT NULL,
    high_loc_flag    smallint NOT NULL CHECK (high_loc_flag IN (0, 1))
);
INSERT INTO dim_wave
WITH agg AS (
    SELECT pe.wave_number,
           sum(pe.quantity_to_pick)::int AS picked_units,
           count(DISTINCT pe.location_id)::smallint AS unique_locations,
           count(DISTINCT sl.aisle_code)::smallint AS unique_aisles,
           count(DISTINCT pe.operator_id)::smallint AS operator_count
    FROM pick_event pe
    JOIN storage_location sl USING (location_id)
    GROUP BY pe.wave_number
)
SELECT w.wave_number, w.wave_number, w.wave_date, w.order_count, w.ordered_units,
       a.picked_units, a.unique_locations, a.unique_aisles, a.operator_count,
       CASE
           WHEN a.unique_locations = 1 THEN '1 lokasi'
           WHEN a.unique_locations <= 5 THEN '2-5 lokasi'
           WHEN a.unique_locations <= 10 THEN '6-10 lokasi'
           WHEN a.unique_locations <= 17 THEN '11-17 lokasi'
           WHEN a.unique_locations <= 19 THEN '18-19 lokasi'
           ELSE '>=20 lokasi'
       END,
       (a.unique_locations >= 18)::int
FROM wave w
JOIN agg a USING (wave_number)
ORDER BY w.wave_number;

CREATE TABLE dim_product AS
SELECT p.product_id AS product_key, p.reference, p.abc_code, ac.class_label, p.sector
FROM product p
JOIN abc_class ac USING (abc_code);
ALTER TABLE dim_product ADD PRIMARY KEY (product_key),
    ADD UNIQUE (reference),
    ALTER reference SET NOT NULL, ALTER abc_code SET NOT NULL,
    ALTER class_label SET NOT NULL, ALTER sector SET NOT NULL;

CREATE TABLE dim_location AS
SELECT sl.location_id AS location_key, sl.location_code, sl.aisle_code, a.zone_group,
       sl.is_mapped, sl.coord_x, sl.coord_y, sl.coord_z
FROM storage_location sl
JOIN aisle a USING (aisle_code);
ALTER TABLE dim_location ADD PRIMARY KEY (location_key),
    ADD UNIQUE (location_code),
    ALTER location_code SET NOT NULL, ALTER aisle_code SET NOT NULL,
    ALTER zone_group SET NOT NULL, ALTER is_mapped SET NOT NULL;

CREATE TABLE dim_operator AS
SELECT operator_id AS operator_key, operator_name FROM operator;
ALTER TABLE dim_operator ADD PRIMARY KEY (operator_key),
    ADD UNIQUE (operator_name),
    ALTER operator_name SET NOT NULL;

CREATE TABLE fact_pick (
    pick_id                  integer PRIMARY KEY,
    date_key                 integer NOT NULL REFERENCES dim_date,
    wave_key                 integer NOT NULL REFERENCES dim_wave,
    product_key              smallint NOT NULL REFERENCES dim_product,
    location_key             smallint NOT NULL REFERENCES dim_location,
    operator_key             smallint NOT NULL REFERENCES dim_operator,
    size_us                  numeric(5,1) NOT NULL CHECK (size_us > 0),
    quantity_to_pick         smallint NOT NULL CHECK (quantity_to_pick = 1),
    first_wave_flag          smallint NOT NULL CHECK (first_wave_flag IN (0, 1)),
    first_wave_loc_flag      smallint NOT NULL CHECK (first_wave_loc_flag IN (0, 1)),
    unmatched_loc_flag       smallint NOT NULL CHECK (unmatched_loc_flag IN (0, 1)),
    size_nonstandard_flag    smallint NOT NULL CHECK (size_nonstandard_flag IN (0, 1)),
    high_loc_wave_first_flag smallint NOT NULL CHECK (high_loc_wave_first_flag IN (0, 1)),
    CHECK (high_loc_wave_first_flag <= first_wave_flag),
    CHECK (first_wave_flag <= first_wave_loc_flag)
);

INSERT INTO fact_pick
WITH ranked AS (
    SELECT pe.*,
           w.wave_date,
           dw.high_loc_flag,
           sl.is_mapped,
           row_number() OVER (PARTITION BY pe.wave_number ORDER BY pe.pick_id) AS rn_wave,
           row_number() OVER (PARTITION BY pe.wave_number, pe.location_id ORDER BY pe.pick_id) AS rn_wloc
    FROM pick_event pe
    JOIN wave w USING (wave_number)
    JOIN dim_wave dw USING (wave_number)
    JOIN storage_location sl USING (location_id)
)
SELECT r.pick_id,
       to_char(r.wave_date, 'YYYYMMDD')::int,
       r.wave_number,
       r.product_id,
       r.location_id,
       r.operator_id,
       r.size_us,
       r.quantity_to_pick,
       (r.rn_wave = 1)::int,
       (r.rn_wloc = 1)::int,
       (NOT r.is_mapped)::int,
       r.size_nonstandard_flag::int,
       (r.rn_wave = 1 AND r.high_loc_flag = 1)::int
FROM ranked r
ORDER BY r.pick_id;

CREATE INDEX fact_pick_date_idx     ON fact_pick (date_key);
CREATE INDEX fact_pick_wave_idx     ON fact_pick (wave_key);
CREATE INDEX fact_pick_operator_idx ON fact_pick (operator_key);
CREATE INDEX fact_pick_location_idx ON fact_pick (location_key);
