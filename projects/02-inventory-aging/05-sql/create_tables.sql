-- Staging: one row per (lot_id, as_of) snapshot balance from clean simulation CSV.
CREATE TEMP TABLE stage (
    lot_id          text NOT NULL,
    as_of           date NOT NULL,
    sku             text NOT NULL,
    sku_name        text NOT NULL,
    category        text NOT NULL,
    storage_zone    text NOT NULL,
    supplier        text NOT NULL,
    uom             text NOT NULL,
    received_on     date NOT NULL,
    expires_on      date NOT NULL,
    qty             integer NOT NULL,
    unit_cost_idr   integer NOT NULL,
    handling_flags  text,
    PRIMARY KEY (lot_id, as_of)
) ON COMMIT DROP;

CREATE TEMP TABLE zone_reference (
    zone_name    text PRIMARY KEY,
    temp_range_c text NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE supplier_reference (
    supplier_name  text PRIMARY KEY,
    lead_time_days smallint NOT NULL
) ON COMMIT DROP;

-- 3NF operational model (simulated FEFO lot ledger)
CREATE TABLE category (
    category_id   smallint PRIMARY KEY,
    category_name text NOT NULL UNIQUE
);

CREATE TABLE storage_zone (
    zone_id      smallint PRIMARY KEY,
    zone_name    text NOT NULL UNIQUE,
    temp_range_c text NOT NULL
);

CREATE TABLE supplier (
    supplier_id    smallint PRIMARY KEY,
    supplier_name  text NOT NULL UNIQUE,
    lead_time_days smallint NOT NULL
);

CREATE TABLE sku (
    sku_code    text PRIMARY KEY,
    sku_name    text NOT NULL UNIQUE,
    category_id smallint NOT NULL REFERENCES category,
    zone_id     smallint NOT NULL REFERENCES storage_zone,
    uom         text NOT NULL
);

CREATE TABLE lot (
    lot_id        text PRIMARY KEY,
    sku_code      text NOT NULL REFERENCES sku,
    supplier_id   smallint NOT NULL REFERENCES supplier,
    received_on   date NOT NULL,
    expires_on    date NOT NULL,
    unit_cost_idr integer NOT NULL
);

CREATE TABLE lot_balance (
    lot_id text NOT NULL REFERENCES lot,
    as_of  date NOT NULL,
    qty    integer NOT NULL,
    PRIMARY KEY (lot_id, as_of)
);

CREATE TABLE handling_flag (
    flag_id   smallint PRIMARY KEY,
    flag_name text NOT NULL UNIQUE
);

CREATE TABLE lot_handling_flag (
    lot_id  text NOT NULL REFERENCES lot,
    flag_id smallint NOT NULL REFERENCES handling_flag,
    PRIMARY KEY (lot_id, flag_id)
);

CREATE INDEX sku_category_idx         ON sku (category_id);
CREATE INDEX sku_zone_idx             ON sku (zone_id);
CREATE INDEX lot_sku_idx              ON lot (sku_code);
CREATE INDEX lot_supplier_idx         ON lot (supplier_id);
CREATE INDEX lot_expires_idx          ON lot (expires_on);
CREATE INDEX lot_balance_as_of_idx    ON lot_balance (as_of);
CREATE INDEX lot_handling_flag_id_idx ON lot_handling_flag (flag_id);
