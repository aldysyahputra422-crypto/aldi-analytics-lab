-- Dimensional layer for reporting (SIMULASI). Grain of fact_lot_balance: one lot on one snapshot date.
-- Balances are semi-additive: never sum qty or stock_value_idr across different as_of dates.

CREATE TABLE dim_date (
    date_key           integer PRIMARY KEY,
    full_date          date NOT NULL UNIQUE,
    month_start        date NOT NULL,
    iso_week           smallint NOT NULL,
    is_latest_snapshot boolean NOT NULL
);

INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int,
       d,
       date_trunc('month', d)::date,
       extract(week FROM d)::smallint,
       d = (SELECT max(as_of) FROM lot_balance)
FROM (SELECT DISTINCT as_of AS d FROM lot_balance) s
ORDER BY d;

CREATE TABLE dim_sku (
    sku_key       smallint PRIMARY KEY,
    sku_code      text NOT NULL UNIQUE,
    sku_name      text NOT NULL,
    category_name text NOT NULL,
    zone_name     text NOT NULL,
    temp_range_c  text NOT NULL,
    uom           text NOT NULL
);

INSERT INTO dim_sku
SELECT row_number() OVER (ORDER BY s.sku_code COLLATE "C"),
       s.sku_code, s.sku_name, c.category_name, z.zone_name, z.temp_range_c, s.uom
FROM sku s
JOIN category c USING (category_id)
JOIN storage_zone z USING (zone_id);

CREATE TABLE dim_supplier (
    supplier_key   smallint PRIMARY KEY,
    supplier_name  text NOT NULL UNIQUE,
    lead_time_days smallint NOT NULL
);

INSERT INTO dim_supplier
SELECT supplier_id, supplier_name, lead_time_days
FROM supplier
ORDER BY supplier_id;

CREATE TABLE dim_lot (
    lot_key         integer PRIMARY KEY,
    lot_id          text NOT NULL UNIQUE,
    received_on     date NOT NULL,
    expires_on      date NOT NULL,
    shelf_life_days smallint NOT NULL,
    unit_cost_idr   integer NOT NULL
);

INSERT INTO dim_lot
SELECT row_number() OVER (ORDER BY l.lot_id COLLATE "C"),
       l.lot_id, l.received_on, l.expires_on,
       (l.expires_on - l.received_on)::smallint,
       l.unit_cost_idr
FROM lot l;

CREATE TABLE dim_expiry_bucket (
    bucket_key   smallint PRIMARY KEY,
    bucket_code  text NOT NULL UNIQUE,
    bucket_label text NOT NULL UNIQUE,
    sort_order   smallint NOT NULL UNIQUE,
    is_expired   boolean NOT NULL,
    is_at_risk   boolean NOT NULL,
    CHECK (NOT (is_expired AND is_at_risk))
);

INSERT INTO dim_expiry_bucket VALUES
    (1, 'EXPIRED',      '<0 hari (Kedaluwarsa)', 1, true,  false),
    (2, 'AT_RISK_0_30', '0-30 hari (Berisiko)',  2, false, true),
    (3, 'WATCH_31_60',  '31-60 hari (Pantau)',   3, false, false),
    (4, 'SAFE_61_PLUS', '>60 hari (Aman)',       4, false, false);

CREATE TABLE fact_lot_balance (
    lot_key            integer  NOT NULL REFERENCES dim_lot,
    date_key           integer  NOT NULL REFERENCES dim_date,
    sku_key            smallint NOT NULL REFERENCES dim_sku,
    supplier_key       smallint NOT NULL REFERENCES dim_supplier,
    bucket_key         smallint NOT NULL REFERENCES dim_expiry_bucket,
    qty                integer  NOT NULL CHECK (qty BETWEEN 0 AND 100),
    unit_cost_idr      integer  NOT NULL CHECK (unit_cost_idr BETWEEN 1000 AND 50000),
    stock_value_idr    bigint   NOT NULL CHECK (stock_value_idr = qty::bigint * unit_cost_idr),
    age_days           smallint NOT NULL CHECK (age_days >= 0),
    days_to_expiry     smallint NOT NULL,
    expired_flag       smallint NOT NULL CHECK (expired_flag IN (0, 1)),
    at_risk_flag       smallint NOT NULL CHECK (at_risk_flag IN (0, 1)),
    active_lot_flag    smallint NOT NULL CHECK (active_lot_flag IN (0, 1)),
    expired_value_idr  bigint   NOT NULL CHECK (expired_value_idr >= 0),
    at_risk_value_idr  bigint   NOT NULL CHECK (at_risk_value_idr >= 0),
    cold_chain_flag    smallint NOT NULL CHECK (cold_chain_flag IN (0, 1)),
    fefo_priority_flag smallint NOT NULL CHECK (fefo_priority_flag IN (0, 1)),
    PRIMARY KEY (lot_key, date_key),
    CHECK (expired_flag + at_risk_flag <= 1),
    CHECK (expired_value_idr <= stock_value_idr AND at_risk_value_idr <= stock_value_idr)
);

INSERT INTO fact_lot_balance
SELECT dl.lot_key,
       to_char(lb.as_of, 'YYYYMMDD')::int,
       ds.sku_key,
       l.supplier_id,
       CASE
           WHEN (l.expires_on - lb.as_of) < 0             THEN 1
           WHEN (l.expires_on - lb.as_of) BETWEEN 0 AND 30  THEN 2
           WHEN (l.expires_on - lb.as_of) BETWEEN 31 AND 60 THEN 3
           ELSE 4
       END,
       lb.qty,
       l.unit_cost_idr,
       lb.qty::bigint * l.unit_cost_idr,
       (lb.as_of - l.received_on)::smallint,
       (l.expires_on - lb.as_of)::smallint,
       ((l.expires_on - lb.as_of) < 0)::int,
       ((l.expires_on - lb.as_of) BETWEEN 0 AND 30)::int,
       (lb.qty > 0)::int,
       CASE WHEN (l.expires_on - lb.as_of) < 0 THEN lb.qty::bigint * l.unit_cost_idr ELSE 0 END,
       CASE WHEN (l.expires_on - lb.as_of) BETWEEN 0 AND 30 THEN lb.qty::bigint * l.unit_cost_idr ELSE 0 END,
       (EXISTS (
           SELECT 1 FROM lot_handling_flag lhf
           JOIN handling_flag hf USING (flag_id)
           WHERE lhf.lot_id = l.lot_id AND hf.flag_name = 'Rantai Dingin'
       ))::int,
       (EXISTS (
           SELECT 1 FROM lot_handling_flag lhf
           JOIN handling_flag hf USING (flag_id)
           WHERE lhf.lot_id = l.lot_id AND hf.flag_name = 'Prioritas FEFO'
       ))::int
FROM lot_balance lb
JOIN lot l USING (lot_id)
JOIN dim_lot dl ON dl.lot_id = l.lot_id
JOIN dim_sku ds ON ds.sku_code = l.sku_code;

CREATE INDEX fact_date_idx     ON fact_lot_balance (date_key);
CREATE INDEX fact_sku_idx      ON fact_lot_balance (sku_key);
CREATE INDEX fact_supplier_idx ON fact_lot_balance (supplier_key);
CREATE INDEX fact_bucket_idx   ON fact_lot_balance (bucket_key);
