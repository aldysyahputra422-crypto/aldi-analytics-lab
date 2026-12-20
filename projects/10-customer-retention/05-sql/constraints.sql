ALTER TABLE country
    ADD CONSTRAINT country_name_nonblank CHECK (length(trim(country_name)) > 0),
    ADD CONSTRAINT country_region_domain CHECK (region_group IN ('United Kingdom', 'International'));

ALTER TABLE customer
    ADD CONSTRAINT customer_first_date_window CHECK (first_invoice_date BETWEEN DATE '2010-12-01' AND DATE '2011-12-09'),
    ADD CONSTRAINT customer_cohort_month_match CHECK (cohort_month = date_trunc('month', first_invoice_date)::date);

ALTER TABLE product
    ADD CONSTRAINT product_code_nonblank CHECK (length(trim(stock_code)) > 0),
    ADD CONSTRAINT product_desc_nonblank CHECK (length(trim(canonical_description)) > 0);

ALTER TABLE invoice
    ADD CONSTRAINT invoice_no_digits CHECK (invoice_no ~ '^[0-9]{6}$'),
    ADD CONSTRAINT invoice_date_window CHECK (invoice_date BETWEEN DATE '2010-12-01' AND DATE '2011-12-09'),
    ADD CONSTRAINT invoice_ts_matches_date CHECK (invoice_ts::date = invoice_date);

ALTER TABLE invoice_line
    ADD CONSTRAINT line_qty_positive CHECK (quantity > 0),
    ADD CONSTRAINT line_price_positive CHECK (unit_price > 0),
    ADD CONSTRAINT line_revenue_exact CHECK (line_revenue = round(quantity * unit_price, 4)),
    ADD CONSTRAINT line_desc_nonblank CHECK (length(trim(line_description)) > 0);
