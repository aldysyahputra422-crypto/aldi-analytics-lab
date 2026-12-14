-- One row per clean positive invoice, denormalized from the star for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
SELECT f.invoice_no,
       d.full_date AS invoice_date,
       d.month_start AS order_month,
       f.customer_key AS customer_id,
       ch.cohort_month,
       ch.cohort_label,
       CASE WHEN ch.is_mature_m1 THEN 'Matang' ELSE 'Tersensor' END AS cohort_status,
       co.country_name AS country,
       co.region_group,
       dc.first_order_tier,
       dc.rfm_segment,
       f.invoice_seq,
       f.month_offset,
       f.line_item_count,
       f.distinct_sku_count,
       f.total_quantity,
       f.revenue_gbp,
       f.is_first_invoice_flag,
       f.mature_cohort_customer_flag,
       f.m1_retained_customer_flag,
       f.repeat_customer_flag,
       f.is_m1_invoice_flag,
       f.is_partial_month_flag
FROM fact_invoice f
JOIN dim_date d USING (date_key)
JOIN dim_cohort ch USING (cohort_key)
JOIN dim_customer dc USING (customer_key)
JOIN dim_country co USING (country_key);
