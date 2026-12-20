-- Populate 3NF tables deterministically from staging.
INSERT INTO city
SELECT DISTINCT city_id FROM stage ORDER BY 1;

INSERT INTO store
SELECT DISTINCT store_id, city_id FROM stage ORDER BY 1;

INSERT INTO management_group
SELECT DISTINCT management_group_id FROM stage ORDER BY 1;

INSERT INTO first_category
SELECT DISTINCT first_category_id, management_group_id FROM stage ORDER BY 1;

INSERT INTO second_category
SELECT DISTINCT second_category_id, first_category_id FROM stage ORDER BY 1;

INSERT INTO third_category
SELECT DISTINCT third_category_id, second_category_id FROM stage ORDER BY 1;

INSERT INTO product
SELECT DISTINCT product_id, third_category_id FROM stage ORDER BY 1;

INSERT INTO calendar_date
SELECT DISTINCT dt, holiday_flag = 1, extract(isodow FROM dt)::smallint
FROM stage ORDER BY 1;

INSERT INTO store_day_weather
SELECT DISTINCT store_id, dt, precpt, avg_temperature, avg_humidity, avg_wind_level
FROM stage ORDER BY 1, 2;

INSERT INTO daily_observation
SELECT obs_id, store_id, product_id, dt, sale_amount, stock_hour6_22_cnt,
       discount, activity_flag = 1, pred_lag7, pred_ma4, train4w_oos_days
FROM stage ORDER BY obs_id;

-- 1NF expansion: split 24-element hourly arrays into atomic rows (obs_id, hour_of_day).
INSERT INTO hourly_observation
SELECT s.obs_id,
       (hs.ord - 1)::smallint AS hour_of_day,
       hs.val::numeric(10,4) AS hour_sale,
       (ho.val::int = 1) AS is_stockout
FROM stage s
CROSS JOIN LATERAL unnest(string_to_array(s.hours_sale, ',')) WITH ORDINALITY AS hs(val, ord)
JOIN LATERAL unnest(string_to_array(s.hours_stock_status, ',')) WITH ORDINALITY AS ho(val, ord)
  ON ho.ord = hs.ord;
