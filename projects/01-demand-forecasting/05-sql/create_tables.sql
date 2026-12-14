-- Staging: one row per City 3 store x product x eval date (18,536 rows) + hourly vectors.
CREATE TEMP TABLE stage (
    obs_id               integer PRIMARY KEY,
    city_id              smallint NOT NULL,
    store_id             integer NOT NULL,
    management_group_id  smallint NOT NULL,
    first_category_id    smallint NOT NULL,
    second_category_id   smallint NOT NULL,
    third_category_id    smallint NOT NULL,
    product_id           integer NOT NULL,
    dt                   date NOT NULL,
    sale_amount          numeric(10,4) NOT NULL,
    stock_hour6_22_cnt   smallint NOT NULL,
    discount             numeric(8,4) NOT NULL,
    holiday_flag         smallint NOT NULL,
    activity_flag        smallint NOT NULL,
    precpt               numeric(8,4) NOT NULL,
    avg_temperature      numeric(8,4) NOT NULL,
    avg_humidity         numeric(8,4) NOT NULL,
    avg_wind_level       numeric(8,4) NOT NULL,
    pred_lag7            numeric(10,4) NOT NULL,
    pred_ma4             numeric(10,6) NOT NULL,
    train4w_oos_days     smallint NOT NULL,
    hours_sale           text NOT NULL,
    hours_stock_status   text NOT NULL
) ON COMMIT DROP;

-- 3NF operational model (11 tables)
CREATE TABLE city (
    city_id smallint PRIMARY KEY
);
CREATE TABLE store (
    store_id integer PRIMARY KEY,
    city_id  smallint NOT NULL REFERENCES city
);
CREATE TABLE management_group (
    management_group_id smallint PRIMARY KEY
);
CREATE TABLE first_category (
    first_category_id   smallint PRIMARY KEY,
    management_group_id smallint NOT NULL REFERENCES management_group
);
CREATE TABLE second_category (
    second_category_id smallint PRIMARY KEY,
    first_category_id  smallint NOT NULL REFERENCES first_category
);
CREATE TABLE third_category (
    third_category_id  smallint PRIMARY KEY,
    second_category_id smallint NOT NULL REFERENCES second_category
);
CREATE TABLE product (
    product_id        integer PRIMARY KEY,
    third_category_id smallint NOT NULL REFERENCES third_category
);
CREATE TABLE calendar_date (
    dt           date PRIMARY KEY,
    holiday_flag boolean NOT NULL,
    iso_weekday  smallint NOT NULL
);
CREATE TABLE store_day_weather (
    store_id        integer NOT NULL REFERENCES store,
    dt              date NOT NULL REFERENCES calendar_date,
    precpt          numeric(8,4) NOT NULL,
    avg_temperature numeric(8,4) NOT NULL,
    avg_humidity    numeric(8,4) NOT NULL,
    avg_wind_level  numeric(8,4) NOT NULL,
    PRIMARY KEY (store_id, dt)
);
CREATE TABLE daily_observation (
    obs_id             integer PRIMARY KEY,
    store_id           integer NOT NULL REFERENCES store,
    product_id         integer NOT NULL REFERENCES product,
    dt                 date NOT NULL REFERENCES calendar_date,
    sale_amount        numeric(10,4) NOT NULL,
    stock_hour6_22_cnt smallint NOT NULL,
    discount           numeric(8,4) NOT NULL,
    activity_flag      boolean NOT NULL,
    pred_lag7          numeric(10,4) NOT NULL,
    pred_ma4           numeric(10,6) NOT NULL,
    train4w_oos_days   smallint NOT NULL,
    UNIQUE (store_id, product_id, dt),
    FOREIGN KEY (store_id, dt) REFERENCES store_day_weather (store_id, dt)
);
CREATE TABLE hourly_observation (
    obs_id      integer NOT NULL REFERENCES daily_observation,
    hour_of_day smallint NOT NULL,
    hour_sale   numeric(10,4) NOT NULL,
    is_stockout boolean NOT NULL,
    PRIMARY KEY (obs_id, hour_of_day)
);

CREATE INDEX daily_obs_dt_idx      ON daily_observation (dt);
CREATE INDEX daily_obs_store_idx   ON daily_observation (store_id);
CREATE INDEX daily_obs_product_idx ON daily_observation (product_id);
CREATE INDEX hourly_obs_hour_idx   ON hourly_observation (hour_of_day);
