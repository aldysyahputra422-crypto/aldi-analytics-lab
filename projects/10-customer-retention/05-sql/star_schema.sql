-- Dimensional layer for retention reporting. Grain of fact_invoice: one clean positive invoice.
CREATE TABLE dim_date (
    date_key         integer PRIMARY KEY,
    full_date        date NOT NULL UNIQUE,
    month_start      date NOT NULL,
    year_num         smallint NOT NULL,
    month_num        smallint NOT NULL,
    quarter          smallint NOT NULL,
    is_partial_month boolean NOT NULL
);

INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int,
       d,
       date_trunc('month', d)::date,
       extract(year FROM d)::smallint,
       extract(month FROM d)::smallint,
       extract(quarter FROM d)::smallint,
       date_trunc('month', d)::date = DATE '2011-12-01'
FROM generate_series(DATE '2010-12-01', DATE '2011-12-09', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_cohort (
    cohort_key   integer PRIMARY KEY,
    cohort_month date NOT NULL UNIQUE,
    cohort_label text NOT NULL,
    is_mature_m1 boolean NOT NULL,
    cohort_size  integer NOT NULL
);

INSERT INTO dim_cohort
SELECT to_char(cohort_month, 'YYYYMM')::int,
       cohort_month,
       to_char(cohort_month, 'YYYY-MM'),
       cohort_month <= DATE '2011-10-01',
       count(*)
FROM customer
GROUP BY cohort_month;

CREATE TABLE dim_country AS
SELECT country_id AS country_key, country_name, region_group
FROM country;
ALTER TABLE dim_country
    ADD PRIMARY KEY (country_key),
    ADD UNIQUE (country_name),
    ALTER country_name SET NOT NULL,
    ALTER region_group SET NOT NULL;

CREATE TABLE dim_customer (
    customer_key        integer PRIMARY KEY,
    cohort_month        date NOT NULL,
    first_invoice_date  date NOT NULL,
    first_country       text NOT NULL,
    first_region_group  text NOT NULL,
    first_order_revenue numeric(12, 2) NOT NULL,
    first_order_tier    text NOT NULL,
    total_invoices      integer NOT NULL,
    total_revenue_gbp   numeric(14, 2) NOT NULL,
    recency_days        integer NOT NULL,
    is_repeat_customer  boolean NOT NULL,
    is_mature_m1        boolean NOT NULL,
    is_m1_retained      boolean NOT NULL,
    rfm_segment         text NOT NULL
);

WITH inv_agg AS (
    SELECT i.invoice_no,
           i.customer_id,
           i.invoice_date,
           i.invoice_ts,
           date_trunc('month', i.invoice_date)::date AS order_month,
           co.country_name,
           co.region_group,
           round(sum(il.line_revenue), 2) AS revenue_gbp,
           row_number() OVER (PARTITION BY i.customer_id ORDER BY i.invoice_ts, i.invoice_no) AS inv_seq
    FROM invoice i
    JOIN country co USING (country_id)
    JOIN invoice_line il USING (invoice_no)
    GROUP BY i.invoice_no, i.customer_id, i.invoice_date, i.invoice_ts, co.country_name, co.region_group
),
cust_agg AS (
    SELECT c.customer_id,
           c.cohort_month,
           c.first_invoice_date,
           max(CASE WHEN ia.inv_seq = 1 THEN ia.country_name END) AS first_country,
           max(CASE WHEN ia.inv_seq = 1 THEN ia.region_group END) AS first_region_group,
           max(CASE WHEN ia.inv_seq = 1 THEN ia.revenue_gbp END) AS first_order_revenue,
           count(*) AS total_invoices,
           round(sum(ia.revenue_gbp), 2) AS total_revenue_gbp,
           (DATE '2011-12-09' - max(ia.invoice_date))::int AS recency_days,
           count(*) >= 2 AS is_repeat_customer,
           c.cohort_month <= DATE '2011-10-01' AS is_mature_m1,
           bool_or(ia.order_month = (c.cohort_month + INTERVAL '1 month')::date) AS is_m1_retained
    FROM customer c
    JOIN inv_agg ia USING (customer_id)
    GROUP BY c.customer_id, c.cohort_month, c.first_invoice_date
)
INSERT INTO dim_customer
SELECT customer_id,
       cohort_month,
       first_invoice_date,
       first_country,
       first_region_group,
       first_order_revenue,
       CASE
           WHEN first_order_revenue < 150 THEN '<£150'
           WHEN first_order_revenue < 300 THEN '£150–£300'
           WHEN first_order_revenue < 600 THEN '£300–£600'
           ELSE '≥£600'
       END AS first_order_tier,
       total_invoices,
       total_revenue_gbp,
       recency_days,
       is_repeat_customer,
       is_mature_m1,
       is_m1_retained,
       CASE
           WHEN total_invoices >= 5 AND recency_days <= 30 THEN 'Champion'
           WHEN total_invoices >= 3 AND recency_days <= 90 THEN 'Loyal'
           WHEN total_invoices <= 2 AND recency_days <= 45 THEN 'Recent / New'
           WHEN total_invoices >= 3 AND recency_days > 90 THEN 'At Risk'
           ELSE 'One-Time / Hibernating'
       END AS rfm_segment
FROM cust_agg;

CREATE TABLE fact_invoice (
    invoice_no                  text PRIMARY KEY,
    date_key                    integer NOT NULL REFERENCES dim_date,
    cohort_key                  integer NOT NULL REFERENCES dim_cohort,
    customer_key                integer NOT NULL REFERENCES dim_customer,
    country_key                 smallint NOT NULL REFERENCES dim_country,
    invoice_count               smallint NOT NULL CHECK (invoice_count = 1),
    invoice_seq                 integer NOT NULL CHECK (invoice_seq >= 1),
    line_item_count             integer NOT NULL CHECK (line_item_count >= 1),
    distinct_sku_count          integer NOT NULL CHECK (distinct_sku_count >= 1),
    total_quantity              integer NOT NULL CHECK (total_quantity >= 1),
    revenue_gbp                 numeric(14, 2) NOT NULL CHECK (revenue_gbp > 0),
    month_offset                smallint NOT NULL CHECK (month_offset >= 0),
    is_first_invoice_flag       smallint NOT NULL CHECK (is_first_invoice_flag IN (0, 1)),
    mature_cohort_customer_flag smallint NOT NULL CHECK (mature_cohort_customer_flag IN (0, 1)),
    m1_retained_customer_flag   smallint NOT NULL CHECK (m1_retained_customer_flag IN (0, 1)),
    repeat_customer_flag        smallint NOT NULL CHECK (repeat_customer_flag IN (0, 1)),
    is_m1_invoice_flag          smallint NOT NULL CHECK (is_m1_invoice_flag IN (0, 1)),
    is_partial_month_flag       smallint NOT NULL CHECK (is_partial_month_flag IN (0, 1)),
    CHECK (m1_retained_customer_flag <= mature_cohort_customer_flag),
    CHECK (mature_cohort_customer_flag <= is_first_invoice_flag),
    CHECK (repeat_customer_flag <= is_first_invoice_flag)
);

WITH inv_base AS (
    SELECT i.invoice_no,
           i.invoice_date,
           i.invoice_ts,
           i.customer_id,
           i.country_id,
           count(*) AS line_item_count,
           count(DISTINCT il.stock_code) AS distinct_sku_count,
           sum(il.quantity) AS total_quantity,
           round(sum(il.line_revenue), 2) AS revenue_gbp,
           row_number() OVER (PARTITION BY i.customer_id ORDER BY i.invoice_ts, i.invoice_no) AS invoice_seq
    FROM invoice i
    JOIN invoice_line il USING (invoice_no)
    GROUP BY i.invoice_no, i.invoice_date, i.invoice_ts, i.customer_id, i.country_id
)
INSERT INTO fact_invoice
SELECT b.invoice_no,
       to_char(b.invoice_date, 'YYYYMMDD')::int,
       to_char(dc.cohort_month, 'YYYYMM')::int,
       b.customer_id,
       b.country_id,
       1,
       b.invoice_seq,
       b.line_item_count,
       b.distinct_sku_count,
       b.total_quantity,
       b.revenue_gbp,
       ((extract(year FROM d.month_start) - extract(year FROM dc.cohort_month)) * 12
        + (extract(month FROM d.month_start) - extract(month FROM dc.cohort_month)))::smallint AS month_offset,
       (b.invoice_seq = 1)::int,
       (b.invoice_seq = 1 AND dc.is_mature_m1)::int,
       (b.invoice_seq = 1 AND dc.is_mature_m1 AND dc.is_m1_retained)::int,
       (b.invoice_seq = 1 AND dc.is_repeat_customer)::int,
       (d.month_start = (dc.cohort_month + INTERVAL '1 month')::date)::int,
       d.is_partial_month::int
FROM inv_base b
JOIN dim_date d ON d.full_date = b.invoice_date
JOIN dim_customer dc ON dc.customer_key = b.customer_id;

CREATE INDEX fact_invoice_date_idx     ON fact_invoice (date_key);
CREATE INDEX fact_invoice_cohort_idx   ON fact_invoice (cohort_key);
CREATE INDEX fact_invoice_customer_idx ON fact_invoice (customer_key);
CREATE INDEX fact_invoice_country_idx  ON fact_invoice (country_key);
