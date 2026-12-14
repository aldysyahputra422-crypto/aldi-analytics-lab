-- Staging: one row per simulated SKU-day (SIMULASI, seed 202603, 20 SKUs x 84 days).
CREATE TEMP TABLE stage (
    sale_id       integer PRIMARY KEY,
    sale_date     date NOT NULL,
    sku_code      text NOT NULL,
    sku_name      text NOT NULL,
    brand_name    text NOT NULL,
    category_name text NOT NULL,
    promo_id      text,
    promo_name    text,
    mechanic_name text NOT NULL,
    promo_start   date,
    promo_end     date,
    promo_tags    text,
    list_price    integer NOT NULL,
    cost          integer NOT NULL,
    discount_rate numeric(4,2) NOT NULL,
    units         smallint NOT NULL
) ON COMMIT DROP;

-- 3NF operational model (8 tables)
CREATE TABLE category (
    category_id   smallint PRIMARY KEY,
    category_name text NOT NULL UNIQUE
);

CREATE TABLE brand (
    brand_id    smallint PRIMARY KEY,
    category_id smallint NOT NULL REFERENCES category,
    brand_name  text NOT NULL UNIQUE
);

CREATE TABLE sku (
    sku_code   text PRIMARY KEY,
    brand_id   smallint NOT NULL REFERENCES brand,
    sku_name   text NOT NULL UNIQUE,
    list_price integer NOT NULL,
    cost       integer NOT NULL
);

CREATE TABLE promo_mechanic (
    mechanic_id   smallint PRIMARY KEY,
    mechanic_name text NOT NULL UNIQUE,
    discount_rate numeric(4,2) NOT NULL UNIQUE
);

CREATE TABLE promo_campaign (
    promo_id    text PRIMARY KEY,
    mechanic_id smallint NOT NULL REFERENCES promo_mechanic,
    promo_name  text NOT NULL UNIQUE,
    start_date  date NOT NULL,
    end_date    date NOT NULL
);

CREATE TABLE tag (
    tag_id   smallint PRIMARY KEY,
    tag_name text NOT NULL UNIQUE
);

CREATE TABLE daily_sale (
    sale_id   integer PRIMARY KEY,
    sale_date date NOT NULL,
    sku_code  text NOT NULL REFERENCES sku,
    promo_id  text REFERENCES promo_campaign,
    units     smallint NOT NULL,
    UNIQUE (sku_code, sale_date)
);

CREATE TABLE sale_tag (
    sale_id integer NOT NULL REFERENCES daily_sale,
    tag_id  smallint NOT NULL REFERENCES tag,
    PRIMARY KEY (sale_id, tag_id)
);

CREATE INDEX daily_sale_date_idx  ON daily_sale (sale_date);
CREATE INDEX daily_sale_sku_idx   ON daily_sale (sku_code);
CREATE INDEX daily_sale_promo_idx ON daily_sale (promo_id);
CREATE INDEX sale_tag_tag_idx     ON sale_tag (tag_id);
