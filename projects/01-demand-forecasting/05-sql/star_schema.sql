-- Dimensional layer for reporting. Grain of fact_forecast_eval: one City 3 store x product x eval date.
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    day_name     text NOT NULL,
    iso_weekday  smallint NOT NULL,
    holiday_flag smallint NOT NULL CHECK (holiday_flag IN (0, 1))
);
INSERT INTO dim_date
SELECT to_char(dt, 'YYYYMMDD')::int, dt,
       CASE iso_weekday
            WHEN 1 THEN 'Senin' WHEN 2 THEN 'Selasa' WHEN 3 THEN 'Rabu'
            WHEN 4 THEN 'Kamis' WHEN 5 THEN 'Jumat' WHEN 6 THEN 'Sabtu' ELSE 'Minggu' END,
       iso_weekday, holiday_flag::int
FROM calendar_date ORDER BY dt;

CREATE TABLE dim_store AS
SELECT store_id AS store_key, store_id, city_id
FROM store ORDER BY store_id;
ALTER TABLE dim_store ADD PRIMARY KEY (store_key),
    ALTER store_id SET NOT NULL, ALTER city_id SET NOT NULL;

CREATE TABLE dim_product AS
SELECT p.product_id AS product_key, p.product_id,
       p.third_category_id, tc.second_category_id,
       sc.first_category_id, fc.management_group_id
FROM product p
JOIN third_category tc USING (third_category_id)
JOIN second_category sc USING (second_category_id)
JOIN first_category fc USING (first_category_id)
ORDER BY p.product_id;
ALTER TABLE dim_product ADD PRIMARY KEY (product_key),
    ALTER product_id SET NOT NULL, ALTER third_category_id SET NOT NULL,
    ALTER second_category_id SET NOT NULL, ALTER first_category_id SET NOT NULL,
    ALTER management_group_id SET NOT NULL;

CREATE TABLE dim_stockout_band (
    band_key      smallint PRIMARY KEY,
    stockout_band text NOT NULL UNIQUE,
    min_hours     smallint NOT NULL,
    max_hours     smallint NOT NULL
);
INSERT INTO dim_stockout_band VALUES
    (0, '0 jam (tersedia)', 0, 0),
    (1, '1-4 jam', 1, 4),
    (2, '5-11 jam', 5, 11),
    (3, '12-16 jam (parah)', 12, 16);

CREATE TABLE fact_forecast_eval (
    obs_id             integer PRIMARY KEY,
    date_key           integer NOT NULL REFERENCES dim_date,
    store_key          integer NOT NULL REFERENCES dim_store,
    product_key        integer NOT NULL REFERENCES dim_product,
    band_key           smallint NOT NULL REFERENCES dim_stockout_band,
    sale_amount        numeric(10,4) NOT NULL CHECK (sale_amount >= 0),
    pred_lag7          numeric(10,4) NOT NULL CHECK (pred_lag7 >= 0),
    pred_ma4           numeric(10,6) NOT NULL CHECK (pred_ma4 >= 0),
    abs_err_lag7       numeric(10,4) NOT NULL CHECK (abs_err_lag7 >= 0),
    abs_err_ma4        numeric(10,6) NOT NULL CHECK (abs_err_ma4 >= 0),
    signed_err_lag7    numeric(10,4) NOT NULL,
    signed_err_ma4     numeric(10,6) NOT NULL,
    stockout_hours     smallint NOT NULL CHECK (stockout_hours BETWEEN 0 AND 16),
    stockout_day_flag  smallint NOT NULL CHECK (stockout_day_flag IN (0, 1)),
    full_day_oos_flag  smallint NOT NULL CHECK (full_day_oos_flag IN (0, 1)),
    zero_sale_flag     smallint NOT NULL CHECK (zero_sale_flag IN (0, 1)),
    discount           numeric(8,4) NOT NULL CHECK (discount >= 0 AND discount <= 1.2),
    discount_zero_flag smallint NOT NULL CHECK (discount_zero_flag IN (0, 1)),
    activity_flag      smallint NOT NULL CHECK (activity_flag IN (0, 1)),
    train4w_oos_days   smallint NOT NULL CHECK (train4w_oos_days BETWEEN 0 AND 4),
    precpt             numeric(8,4) NOT NULL CHECK (precpt >= 0),
    avg_temperature    numeric(8,4) NOT NULL,
    CHECK (full_day_oos_flag <= stockout_day_flag)
);

INSERT INTO fact_forecast_eval
SELECT o.obs_id,
       to_char(o.dt, 'YYYYMMDD')::int,
       o.store_id,
       o.product_id,
       b.band_key,
       o.sale_amount,
       o.pred_lag7,
       o.pred_ma4,
       abs(o.pred_lag7 - o.sale_amount),
       abs(o.pred_ma4 - o.sale_amount),
       o.pred_lag7 - o.sale_amount,
       o.pred_ma4 - o.sale_amount,
       o.stock_hour6_22_cnt,
       (o.stock_hour6_22_cnt > 0)::int,
       (o.stock_hour6_22_cnt = 16)::int,
       (o.sale_amount = 0)::int,
       o.discount,
       (o.discount = 0)::int,
       o.activity_flag::int,
       o.train4w_oos_days,
       w.precpt,
       w.avg_temperature
FROM daily_observation o
JOIN store_day_weather w USING (store_id, dt)
JOIN dim_stockout_band b ON o.stock_hour6_22_cnt BETWEEN b.min_hours AND b.max_hours;

CREATE INDEX fact_eval_date_idx    ON fact_forecast_eval (date_key);
CREATE INDEX fact_eval_store_idx   ON fact_forecast_eval (store_key);
CREATE INDEX fact_eval_product_idx ON fact_forecast_eval (product_key);
CREATE INDEX fact_eval_band_idx    ON fact_forecast_eval (band_key);
