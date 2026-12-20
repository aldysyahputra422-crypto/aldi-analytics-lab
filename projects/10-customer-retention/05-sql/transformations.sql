-- Load 3NF operational tables from staging.
INSERT INTO country (country_id, country_name, region_group)
SELECT row_number() OVER (ORDER BY country COLLATE "C"),
       country,
       CASE WHEN country = 'United Kingdom' THEN 'United Kingdom' ELSE 'International' END
FROM (SELECT DISTINCT country FROM stage) c;

INSERT INTO customer (customer_id, cohort_month, first_invoice_date)
SELECT customer_id,
       date_trunc('month', min(invoice_date))::date,
       min(invoice_date)
FROM stage
GROUP BY customer_id;

INSERT INTO product (stock_code, canonical_description, is_non_product)
WITH desc_freq AS (
    SELECT stock_code, description, count(*) AS freq,
           row_number() OVER (PARTITION BY stock_code ORDER BY count(*) DESC, description COLLATE "C") AS rn
    FROM stage
    GROUP BY stock_code, description
)
SELECT stock_code,
       description,
       stock_code IN ('POST', 'M', 'C2', 'DOT', 'BANK CHARGES', 'PADS')
FROM desc_freq
WHERE rn = 1;

INSERT INTO invoice (invoice_no, customer_id, country_id, invoice_date, invoice_ts)
SELECT s.invoice_no,
       s.customer_id,
       co.country_id,
       s.invoice_date,
       min(s.invoice_ts)
FROM stage s
JOIN country co ON co.country_name = s.country
GROUP BY s.invoice_no, s.customer_id, co.country_id, s.invoice_date;

INSERT INTO invoice_line (line_id, invoice_no, stock_code, line_description, line_ts, quantity, unit_price, line_revenue)
SELECT line_id,
       invoice_no,
       stock_code,
       description,
       invoice_ts,
       quantity,
       unit_price,
       round(quantity * unit_price, 4)
FROM stage;
