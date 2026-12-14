-- Staging: one row per clean positive invoice line item from UCI Online Retail.
CREATE TEMP TABLE stage (
    line_id      integer PRIMARY KEY,
    invoice_no   text NOT NULL,
    stock_code   text NOT NULL,
    description  text NOT NULL,
    quantity     integer NOT NULL,
    invoice_ts   timestamp NOT NULL,
    invoice_date date NOT NULL,
    unit_price   numeric(12, 4) NOT NULL,
    customer_id  integer NOT NULL,
    country      text NOT NULL
) ON COMMIT DROP;

-- 3NF operational model
CREATE TABLE country (
    country_id   smallint PRIMARY KEY,
    country_name text NOT NULL UNIQUE,
    region_group text NOT NULL
);

CREATE TABLE customer (
    customer_id        integer PRIMARY KEY,
    cohort_month       date NOT NULL,
    first_invoice_date date NOT NULL
);

CREATE TABLE product (
    stock_code            text PRIMARY KEY,
    canonical_description text NOT NULL,
    is_non_product        boolean NOT NULL
);

CREATE TABLE invoice (
    invoice_no   text PRIMARY KEY,
    customer_id  integer NOT NULL REFERENCES customer,
    country_id   smallint NOT NULL REFERENCES country,
    invoice_date date NOT NULL,
    invoice_ts   timestamp NOT NULL
);

CREATE TABLE invoice_line (
    line_id          integer PRIMARY KEY,
    invoice_no       text NOT NULL REFERENCES invoice,
    stock_code       text NOT NULL REFERENCES product,
    line_description text NOT NULL,
    line_ts          timestamp NOT NULL,
    quantity         integer NOT NULL,
    unit_price       numeric(12, 4) NOT NULL,
    line_revenue     numeric(14, 4) NOT NULL
);

CREATE INDEX invoice_customer_idx     ON invoice (customer_id);
CREATE INDEX invoice_date_idx         ON invoice (invoice_date);
CREATE INDEX invoice_country_idx      ON invoice (country_id);
CREATE INDEX invoice_line_invoice_idx ON invoice_line (invoice_no);
CREATE INDEX invoice_line_product_idx ON invoice_line (stock_code);
