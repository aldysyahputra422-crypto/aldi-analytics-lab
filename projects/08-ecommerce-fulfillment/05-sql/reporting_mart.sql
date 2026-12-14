-- Flat reporting mart matching 02_CLEAN_DATA (1 row = 1 order, 45,101 rows).
CREATE VIEW reporting_mart AS
SELECT f.order_id,
       o.customer_id,
       s.status_code AS order_status,
       s.status_group,
       d.full_date AS purchase_date,
       d.month_start,
       o.approved_date,
       o.carrier_date,
       o.delivered_date,
       o.estimated_date,
       g.state_code AS customer_state,
       g.state_name,
       g.ibge_region,
       f.delivered_eval_flag,
       f.on_time_flag,
       f.late_flag,
       f.canceled_flag,
       f.lead_time_days,
       f.days_vs_estimate
FROM fact_order f
JOIN orders o USING (order_id)
JOIN dim_date d USING (date_key)
JOIN dim_geography g USING (geography_key)
JOIN dim_status s USING (status_key);
