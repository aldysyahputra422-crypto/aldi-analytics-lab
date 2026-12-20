-- Staging: one row per pick unit in the September-October 2023 analytical scope.
CREATE TEMP TABLE stage (
    pick_id               integer PRIMARY KEY,
    wave_number           integer NOT NULL,
    wave_date             date NOT NULL,
    reference             text NOT NULL,
    size_us               numeric(5,1) NOT NULL,
    size_nonstandard_flag boolean NOT NULL,
    quantity_to_pick      smallint NOT NULL,
    location_code         text NOT NULL,
    aisle_code            text NOT NULL,
    operator_name         text NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE product_reference (
    reference text PRIMARY KEY,
    abc_code  char(1) NOT NULL,
    sector    text NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE location_reference (
    location_code text PRIMARY KEY,
    aisle_code    text NOT NULL,
    coord_x       integer NOT NULL,
    coord_y       integer NOT NULL,
    coord_z       integer NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE wave_reference (
    wave_number   integer PRIMARY KEY,
    wave_date     date NOT NULL,
    order_count   integer NOT NULL,
    ordered_units integer NOT NULL
) ON COMMIT DROP;

-- 3NF operational model
CREATE TABLE abc_class (
    abc_code    char(1) PRIMARY KEY,
    class_label text NOT NULL UNIQUE
);

CREATE TABLE product (
    product_id smallint PRIMARY KEY,
    reference  text NOT NULL UNIQUE,
    abc_code   char(1) NOT NULL REFERENCES abc_class,
    sector     text NOT NULL
);

CREATE TABLE aisle (
    aisle_code text PRIMARY KEY,
    zone_group text NOT NULL
);

CREATE TABLE storage_location (
    location_id   smallint PRIMARY KEY,
    location_code text NOT NULL UNIQUE,
    aisle_code    text NOT NULL REFERENCES aisle,
    is_mapped     boolean NOT NULL,
    coord_x       integer,
    coord_y       integer,
    coord_z       integer
);

CREATE TABLE operator (
    operator_id   smallint PRIMARY KEY,
    operator_name text NOT NULL UNIQUE
);

CREATE TABLE wave (
    wave_number   integer PRIMARY KEY,
    wave_date     date NOT NULL,
    order_count   integer NOT NULL,
    ordered_units integer NOT NULL
);

CREATE TABLE wave_operator (
    wave_number integer NOT NULL REFERENCES wave,
    operator_id smallint NOT NULL REFERENCES operator,
    PRIMARY KEY (wave_number, operator_id)
);

CREATE TABLE pick_event (
    pick_id               integer PRIMARY KEY,
    wave_number           integer NOT NULL REFERENCES wave,
    product_id            smallint NOT NULL REFERENCES product,
    location_id           smallint NOT NULL REFERENCES storage_location,
    operator_id           smallint NOT NULL REFERENCES operator,
    size_us               numeric(5,1) NOT NULL,
    size_nonstandard_flag boolean NOT NULL,
    quantity_to_pick      smallint NOT NULL,
    FOREIGN KEY (wave_number, operator_id) REFERENCES wave_operator (wave_number, operator_id)
);

CREATE INDEX pick_wave_idx     ON pick_event (wave_number);
CREATE INDEX pick_product_idx  ON pick_event (product_id);
CREATE INDEX pick_location_idx ON pick_event (location_id);
CREATE INDEX pick_operator_idx ON pick_event (operator_id);
CREATE INDEX wave_date_idx     ON wave (wave_date);
CREATE INDEX wave_op_op_idx    ON wave_operator (operator_id);
