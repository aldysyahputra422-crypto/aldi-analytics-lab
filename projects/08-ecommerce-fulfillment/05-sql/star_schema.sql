-- Dimensional layer for reporting. Grain of fact_order: one 2017 Olist order.
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    month_start  date NOT NULL,
    month_number smallint NOT NULL,
    quarter      smallint NOT NULL,
    iso_weekday  smallint NOT NULL
);

INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d, date_trunc('month', d)::date,
       extract(month FROM d), extract(quarter FROM d), extract(isodow FROM d)
FROM generate_series(DATE '2017-01-01', DATE '2017-12-31', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_geography (
    geography_key smallint PRIMARY KEY,
    state_code    char(2) NOT NULL UNIQUE,
    state_name    text NOT NULL,
    ibge_region   text NOT NULL
);

INSERT INTO dim_geography
SELECT row_number() OVER (ORDER BY state_code COLLATE "C"), state_code, state_name, ibge_region
FROM brazil_state;

CREATE TABLE dim_status (
    status_key   smallint PRIMARY KEY,
    status_code  text NOT NULL UNIQUE,
    status_group text NOT NULL,
    is_delivered boolean NOT NULL,
    is_canceled  boolean NOT NULL
);

INSERT INTO dim_status
SELECT status_id, status_code, status_group, is_delivered, is_canceled
FROM order_status;

CREATE TABLE fact_order (
    order_id            char(32) PRIMARY KEY,
    date_key            integer NOT NULL REFERENCES dim_date (date_key),
    geography_key       smallint NOT NULL REFERENCES dim_geography (geography_key),
    status_key          smallint NOT NULL REFERENCES dim_status (status_key),
    order_count         smallint NOT NULL CHECK (order_count = 1),
    delivered_eval_flag smallint NOT NULL CHECK (delivered_eval_flag IN (0, 1)),
    on_time_flag        smallint NOT NULL CHECK (on_time_flag IN (0, 1)),
    late_flag           smallint NOT NULL CHECK (late_flag IN (0, 1)),
    canceled_flag       smallint NOT NULL CHECK (canceled_flag IN (0, 1)),
    unavailable_flag    smallint NOT NULL CHECK (unavailable_flag IN (0, 1)),
    lead_time_days      smallint CHECK (lead_time_days IS NULL OR lead_time_days >= 0),
    days_vs_estimate    smallint,
    CHECK (on_time_flag + late_flag = delivered_eval_flag),
    CHECK (NOT (delivered_eval_flag = 1 AND canceled_flag = 1))
);

INSERT INTO fact_order
SELECT o.order_id,
       to_char(o.purchase_date, 'YYYYMMDD')::int,
       g.geography_key,
       o.status_id,
       1,
       (os.is_delivered AND o.delivered_date IS NOT NULL)::int,
       (os.is_delivered AND o.delivered_date IS NOT NULL AND o.delivered_date <= o.estimated_date)::int,
       (os.is_delivered AND o.delivered_date IS NOT NULL AND o.delivered_date > o.estimated_date)::int,
       os.is_canceled::int,
       (os.status_code = 'unavailable')::int,
       CASE WHEN os.is_delivered AND o.delivered_date IS NOT NULL THEN (o.delivered_date - o.purchase_date) END,
       CASE WHEN os.is_delivered AND o.delivered_date IS NOT NULL THEN (o.delivered_date - o.estimated_date) END
FROM orders o
JOIN customer c USING (customer_id)
JOIN dim_geography g ON g.state_code = c.state_code
JOIN order_status os USING (status_id);

CREATE INDEX fact_order_date_idx ON fact_order (date_key);
CREATE INDEX fact_order_geo_idx ON fact_order (geography_key);
CREATE INDEX fact_order_status_idx ON fact_order (status_key);
