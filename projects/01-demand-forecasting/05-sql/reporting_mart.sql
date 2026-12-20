-- One row per City 3 store x product x eval date, flattened from the star for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
SELECT f.obs_id,
       d.full_date AS dt,
       d.day_name,
       d.holiday_flag,
       s.city_id,
       'Store ' || s.store_id AS store_label,
       s.store_id,
       'MG ' || p.management_group_id AS mgmt_group_label,
       p.management_group_id,
       'Cat ' || p.first_category_id AS first_cat_label,
       p.first_category_id,
       p.second_category_id,
       p.third_category_id,
       'SKU ' || p.product_id AS product_label,
       p.product_id,
       b.stockout_band,
       f.sale_amount,
       f.pred_lag7,
       f.pred_ma4,
       f.abs_err_lag7,
       f.abs_err_ma4,
       f.signed_err_lag7,
       f.signed_err_ma4,
       f.stockout_hours,
       f.stockout_day_flag,
       f.full_day_oos_flag,
       f.zero_sale_flag,
       f.discount,
       f.discount_zero_flag,
       f.activity_flag,
       f.train4w_oos_days
FROM fact_forecast_eval f
JOIN dim_date d USING (date_key)
JOIN dim_store s USING (store_key)
JOIN dim_product p USING (product_key)
JOIN dim_stockout_band b USING (band_key);
