-- name: kpi
SELECT count(*) AS invoices,
       sum(is_first_invoice_flag) AS customers,
       sum(repeat_customer_flag) AS repeat_customers,
       round(sum(repeat_customer_flag)::numeric / sum(is_first_invoice_flag), 4) AS repeat_rate,
       round(count(*)::numeric / sum(is_first_invoice_flag), 2) AS purchase_frequency,
       sum(mature_cohort_customer_flag) AS mature_customers,
       sum(m1_retained_customer_flag) AS m1_retained_customers,
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4) AS m1_retention_rate,
       sum(revenue_gbp) AS total_revenue_gbp,
       round(sum(revenue_gbp) / count(*), 2) AS aov_gbp,
       round(sum(revenue_gbp) / sum(is_first_invoice_flag), 2) AS revenue_per_customer_gbp,
       count(DISTINCT country) AS countries
FROM reporting_mart;

-- name: cohort_m1
SELECT cohort_month,
       cohort_label,
       cohort_status,
       sum(is_first_invoice_flag) AS cohort_size,
       count(DISTINCT CASE WHEN month_offset = 1 THEN customer_id END) AS m1_active,
       round(count(DISTINCT CASE WHEN month_offset = 1 THEN customer_id END)::numeric
             / sum(is_first_invoice_flag), 4) AS m1_rate,
       count(DISTINCT CASE WHEN month_offset = 2 THEN customer_id END) AS m2_active,
       count(DISTINCT CASE WHEN month_offset = 3 THEN customer_id END) AS m3_active,
       sum(repeat_customer_flag) AS repeat_customers,
       round(sum(repeat_customer_flag)::numeric / sum(is_first_invoice_flag), 4) AS repeat_rate,
       count(*) AS total_invoices,
       round(count(*)::numeric / sum(is_first_invoice_flag), 2) AS frequency,
       round(sum(CASE WHEN is_first_invoice_flag = 1 THEN revenue_gbp ELSE 0 END)
             / sum(is_first_invoice_flag), 2) AS avg_first_order_gbp,
       sum(revenue_gbp) AS total_revenue_gbp
FROM reporting_mart
GROUP BY cohort_month, cohort_label, cohort_status
ORDER BY cohort_month;

-- name: cohort_matrix
WITH sizes AS (
    SELECT cohort_month, cohort_label, cohort_size
    FROM dim_cohort
)
SELECT s.cohort_label,
       m.month_offset,
       s.cohort_size,
       count(DISTINCT m.customer_id) AS active_customers,
       round(count(DISTINCT m.customer_id)::numeric / s.cohort_size, 4) AS retention_rate
FROM reporting_mart m
JOIN sizes s USING (cohort_month)
GROUP BY s.cohort_label, s.cohort_month, m.month_offset, s.cohort_size
ORDER BY s.cohort_month, m.month_offset;

-- name: monthly_trend
SELECT order_month,
       to_char(order_month, 'YYYY-MM') AS month_label,
       max(is_partial_month_flag) AS is_partial_month,
       count(*) AS invoices,
       count(DISTINCT customer_id) AS active_customers,
       sum(is_first_invoice_flag) AS new_customers,
       count(DISTINCT customer_id) - sum(is_first_invoice_flag) AS returning_customers,
       sum(revenue_gbp) AS revenue_gbp,
       round(sum(revenue_gbp) / count(*), 2) AS aov_gbp
FROM reporting_mart
GROUP BY order_month
ORDER BY order_month;

-- name: region_m1
SELECT region_group,
       sum(mature_cohort_customer_flag) AS mature_customers,
       sum(m1_retained_customer_flag) AS m1_retained,
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4) AS m1_rate,
       sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END) AS repeat_customers,
       round(sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END)::numeric
             / sum(mature_cohort_customer_flag), 4) AS repeat_rate,
       count(*) FILTER (WHERE cohort_status = 'Matang') AS invoices,
       round(count(*) FILTER (WHERE cohort_status = 'Matang')::numeric
             / sum(mature_cohort_customer_flag), 2) AS frequency,
       sum(revenue_gbp) FILTER (WHERE cohort_status = 'Matang') AS revenue_gbp
FROM reporting_mart
GROUP BY region_group
ORDER BY mature_customers DESC;

-- name: country_m1
SELECT country,
       region_group,
       sum(mature_cohort_customer_flag) AS mature_customers,
       sum(m1_retained_customer_flag) AS m1_retained,
       round(sum(m1_retained_customer_flag)::numeric / NULLIF(sum(mature_cohort_customer_flag), 0), 4) AS m1_rate,
       sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END) AS repeat_customers,
       round(sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END)::numeric
             / NULLIF(sum(mature_cohort_customer_flag), 0), 4) AS repeat_rate,
       count(*) FILTER (WHERE cohort_status = 'Matang') AS invoices,
       sum(revenue_gbp) FILTER (WHERE cohort_status = 'Matang') AS revenue_gbp
FROM reporting_mart
GROUP BY country, region_group
HAVING sum(mature_cohort_customer_flag) > 0
ORDER BY mature_customers DESC, revenue_gbp DESC;

-- name: first_order_tier_m1
SELECT first_order_tier,
       sum(mature_cohort_customer_flag) AS mature_customers,
       sum(m1_retained_customer_flag) AS m1_retained,
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4) AS m1_rate,
       sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END) AS repeat_customers,
       round(sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END)::numeric
             / sum(mature_cohort_customer_flag), 4) AS repeat_rate,
       sum(revenue_gbp) FILTER (WHERE cohort_status = 'Matang') AS revenue_gbp
FROM reporting_mart
GROUP BY first_order_tier
ORDER BY CASE first_order_tier
             WHEN '<£150' THEN 1
             WHEN '£150–£300' THEN 2
             WHEN '£300–£600' THEN 3
             ELSE 4
         END;

-- name: rfm_segments
SELECT rfm_segment,
       count(*) AS customers,
       round(count(*)::numeric / (SELECT count(*) FROM dim_customer), 4) AS customer_share,
       sum(total_invoices) AS invoices,
       sum(total_revenue_gbp) AS revenue_gbp,
       round(sum(total_revenue_gbp) / (SELECT sum(total_revenue_gbp) FROM dim_customer), 4) AS revenue_share,
       round(avg(recency_days), 1) AS avg_recency_days,
       round(avg(total_invoices), 2) AS avg_invoices,
       count(*) FILTER (WHERE is_mature_m1) AS mature_customers,
       count(*) FILTER (WHERE is_mature_m1 AND is_m1_retained) AS m1_retained,
       round(count(*) FILTER (WHERE is_mature_m1 AND is_m1_retained)::numeric
             / NULLIF(count(*) FILTER (WHERE is_mature_m1), 0), 4) AS m1_rate_mature
FROM dim_customer
GROUP BY rfm_segment
ORDER BY revenue_gbp DESC;

-- name: sensitivity_dec2010
SELECT 'Semua kohort matang (2010-12 s.d. 2011-10)' AS slice,
       sum(mature_cohort_customer_flag) AS customers,
       sum(m1_retained_customer_flag) AS m1_retained,
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4) AS m1_rate,
       round(sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END)::numeric
             / sum(mature_cohort_customer_flag), 4) AS repeat_rate,
       round(count(*) FILTER (WHERE cohort_status = 'Matang')::numeric
             / sum(mature_cohort_customer_flag), 2) AS frequency
FROM reporting_mart
UNION ALL
SELECT 'Kohort 2010-12 saja (tersensor kiri)',
       sum(mature_cohort_customer_flag),
       sum(m1_retained_customer_flag),
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4),
       round(sum(repeat_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4),
       round(count(*)::numeric / sum(mature_cohort_customer_flag), 2)
FROM reporting_mart
WHERE cohort_month = DATE '2010-12-01'
UNION ALL
SELECT 'Kohort matang 2011 saja (2011-01 s.d. 2011-10)',
       sum(mature_cohort_customer_flag),
       sum(m1_retained_customer_flag),
       round(sum(m1_retained_customer_flag)::numeric / sum(mature_cohort_customer_flag), 4),
       round(sum(CASE WHEN cohort_status = 'Matang' THEN repeat_customer_flag ELSE 0 END)::numeric
             / sum(mature_cohort_customer_flag), 4),
       round(count(*) FILTER (WHERE cohort_status = 'Matang')::numeric
             / sum(mature_cohort_customer_flag), 2)
FROM reporting_mart
WHERE cohort_month BETWEEN DATE '2011-01-01' AND DATE '2011-10-01';

-- name: non_product_lines
SELECT p.stock_code,
       p.canonical_description,
       count(*) AS line_items,
       count(DISTINCT il.invoice_no) AS invoices,
       round(sum(il.line_revenue), 2) AS revenue_gbp
FROM invoice_line il
JOIN product p USING (stock_code)
WHERE p.is_non_product
GROUP BY p.stock_code, p.canonical_description
ORDER BY line_items DESC;
