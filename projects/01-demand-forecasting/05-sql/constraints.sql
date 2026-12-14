ALTER TABLE calendar_date
    ADD CONSTRAINT calendar_eval_window CHECK (dt BETWEEN DATE '2024-06-26' AND DATE '2024-07-02'),
    ADD CONSTRAINT calendar_iso_weekday CHECK (iso_weekday BETWEEN 1 AND 7);

ALTER TABLE store_day_weather
    ADD CONSTRAINT weather_precpt_nonneg CHECK (precpt >= 0),
    ADD CONSTRAINT weather_humidity_pct CHECK (avg_humidity BETWEEN 0 AND 100),
    ADD CONSTRAINT weather_wind_nonneg CHECK (avg_wind_level >= 0);

ALTER TABLE daily_observation
    ADD CONSTRAINT daily_sale_nonneg CHECK (sale_amount >= 0),
    ADD CONSTRAINT daily_stockout_hours_range CHECK (stock_hour6_22_cnt BETWEEN 0 AND 16),
    ADD CONSTRAINT daily_discount_range CHECK (discount >= 0 AND discount <= 1.2),
    ADD CONSTRAINT daily_pred_lag7_nonneg CHECK (pred_lag7 >= 0),
    ADD CONSTRAINT daily_pred_ma4_nonneg CHECK (pred_ma4 >= 0),
    ADD CONSTRAINT daily_train4w_oos_range CHECK (train4w_oos_days BETWEEN 0 AND 4);

ALTER TABLE hourly_observation
    ADD CONSTRAINT hourly_hour_range CHECK (hour_of_day BETWEEN 0 AND 23),
    ADD CONSTRAINT hourly_sale_nonneg CHECK (hour_sale >= 0);
