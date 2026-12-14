-- Dimensional layer for reporting. Grain of fact_complaint: one published complaint.
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    month_start  date NOT NULL,
    month_number smallint NOT NULL,
    quarter      smallint NOT NULL,
    iso_weekday  smallint NOT NULL
);
INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d, date_trunc('month', d)::date, extract(month FROM d),
       extract(quarter FROM d), extract(isodow FROM d)
FROM generate_series(DATE '2024-01-01', DATE '2024-12-31', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_product AS
SELECT sp.sub_product_id AS product_key, p.product_name, sp.sub_product_name
FROM sub_product sp JOIN product p USING (product_id);
ALTER TABLE dim_product ADD PRIMARY KEY (product_key),
    ALTER product_name SET NOT NULL, ALTER sub_product_name SET NOT NULL;

CREATE TABLE dim_issue (
    issue_key      smallint PRIMARY KEY,
    issue_id       smallint NOT NULL,
    sub_issue_id   smallint,
    issue_name     text NOT NULL,
    sub_issue_name text
);
CREATE UNIQUE INDEX dim_issue_natural_key ON dim_issue (issue_id, coalesce(sub_issue_id, 0));
INSERT INTO dim_issue
SELECT row_number() OVER (ORDER BY i.issue_name COLLATE "C", si.sub_issue_name COLLATE "C" NULLS FIRST),
       i.issue_id, si.sub_issue_id, i.issue_name, si.sub_issue_name
FROM (SELECT DISTINCT issue_id, sub_issue_id FROM complaint) k
JOIN issue i USING (issue_id) LEFT JOIN sub_issue si USING (sub_issue_id);

CREATE TABLE dim_company AS SELECT company_id AS company_key, company_name FROM company;
ALTER TABLE dim_company ADD PRIMARY KEY (company_key), ALTER company_name SET NOT NULL;

CREATE TABLE dim_geography (
    geography_key smallint PRIMARY KEY,
    state_code    char(2) UNIQUE,
    state_name    text NOT NULL,
    census_region text NOT NULL
);
INSERT INTO dim_geography VALUES (0, NULL, 'Not provided', 'Not provided');
INSERT INTO dim_geography
SELECT row_number() OVER (ORDER BY state_code), state_code, state_name, census_region FROM state;

CREATE TABLE dim_channel AS SELECT channel_id AS channel_key, channel_name FROM channel;
ALTER TABLE dim_channel ADD PRIMARY KEY (channel_key), ALTER channel_name SET NOT NULL;

CREATE TABLE dim_response AS
SELECT response_id AS response_key, response_name, is_monetary_relief, is_any_relief FROM company_response;
ALTER TABLE dim_response ADD PRIMARY KEY (response_key), ALTER response_name SET NOT NULL,
    ALTER is_monetary_relief SET NOT NULL, ALTER is_any_relief SET NOT NULL;

CREATE TABLE fact_complaint (
    complaint_id         bigint PRIMARY KEY,
    date_key             integer NOT NULL REFERENCES dim_date,
    product_key          smallint NOT NULL REFERENCES dim_product,
    issue_key            smallint NOT NULL REFERENCES dim_issue,
    company_key          integer NOT NULL REFERENCES dim_company,
    geography_key        smallint NOT NULL REFERENCES dim_geography,
    channel_key          smallint NOT NULL REFERENCES dim_channel,
    response_key         smallint NOT NULL REFERENCES dim_response,
    complaint_count      smallint NOT NULL CHECK (complaint_count = 1),
    late_flag            smallint NOT NULL CHECK (late_flag IN (0, 1)),
    monetary_relief_flag smallint NOT NULL CHECK (monetary_relief_flag IN (0, 1)),
    any_relief_flag      smallint NOT NULL CHECK (any_relief_flag IN (0, 1)),
    older_american_flag  smallint NOT NULL CHECK (older_american_flag IN (0, 1)),
    servicemember_flag   smallint NOT NULL CHECK (servicemember_flag IN (0, 1)),
    days_to_company      smallint NOT NULL CHECK (days_to_company >= 0),
    CHECK (monetary_relief_flag <= any_relief_flag)
);
INSERT INTO fact_complaint
SELECT c.complaint_id, to_char(c.date_received, 'YYYYMMDD')::int, c.sub_product_id, di.issue_key,
       c.company_id, coalesce(g.geography_key, 0), c.channel_id, c.response_id, 1,
       (NOT c.timely_response)::int, r.is_monetary_relief::int, r.is_any_relief::int,
       (EXISTS (SELECT 1 FROM complaint_tag ct JOIN tag t USING (tag_id)
                WHERE ct.complaint_id = c.complaint_id AND t.tag_name = 'Older American'))::int,
       (EXISTS (SELECT 1 FROM complaint_tag ct JOIN tag t USING (tag_id)
                WHERE ct.complaint_id = c.complaint_id AND t.tag_name = 'Servicemember'))::int,
       c.date_sent_to_company - c.date_received
FROM complaint c
JOIN company_response r USING (response_id)
JOIN dim_issue di ON di.issue_id = c.issue_id AND di.sub_issue_id IS NOT DISTINCT FROM c.sub_issue_id
LEFT JOIN dim_geography g ON g.state_code = c.state_code;
CREATE INDEX fact_date_idx ON fact_complaint (date_key);
CREATE INDEX fact_company_idx ON fact_complaint (company_key);
