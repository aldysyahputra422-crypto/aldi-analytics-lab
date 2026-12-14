-- Staging: one row per published CFPB complaint (clean CSV, no ZIP code).
CREATE TEMP TABLE stage (
    complaint_id         bigint PRIMARY KEY,
    date_received        date NOT NULL,
    product              text NOT NULL,
    sub_product          text NOT NULL,
    issue                text NOT NULL,
    sub_issue            text,
    company_public_response text,
    company              text NOT NULL,
    state                text,
    tags                 text,
    submitted_via        text NOT NULL,
    date_sent_to_company date NOT NULL,
    company_response     text NOT NULL,
    timely_response      text NOT NULL
) ON COMMIT DROP;
CREATE TEMP TABLE state_reference (
    state_code text PRIMARY KEY, state_name text NOT NULL, census_region text NOT NULL
) ON COMMIT DROP;

-- 3NF operational model
CREATE TABLE product (
    product_id   smallint PRIMARY KEY,
    product_name text NOT NULL UNIQUE
);
CREATE TABLE sub_product (
    sub_product_id   smallint PRIMARY KEY,
    product_id       smallint NOT NULL REFERENCES product,
    sub_product_name text NOT NULL UNIQUE
);
CREATE TABLE issue (
    issue_id   smallint PRIMARY KEY,
    issue_name text NOT NULL UNIQUE
);
CREATE TABLE sub_issue (
    sub_issue_id   smallint PRIMARY KEY,
    issue_id       smallint NOT NULL REFERENCES issue,
    sub_issue_name text NOT NULL,
    UNIQUE (issue_id, sub_issue_name),
    UNIQUE (sub_issue_id, issue_id)
);
CREATE TABLE company (
    company_id   integer PRIMARY KEY,
    company_name text NOT NULL UNIQUE
);
CREATE TABLE state (
    state_code    char(2) PRIMARY KEY,
    state_name    text NOT NULL UNIQUE,
    census_region text NOT NULL
);
CREATE TABLE channel (
    channel_id   smallint PRIMARY KEY,
    channel_name text NOT NULL UNIQUE
);
CREATE TABLE company_response (
    response_id        smallint PRIMARY KEY,
    response_name      text NOT NULL UNIQUE,
    is_monetary_relief boolean NOT NULL,
    is_any_relief      boolean NOT NULL
);
CREATE TABLE public_response (
    public_response_id   smallint PRIMARY KEY,
    public_response_text text NOT NULL UNIQUE
);
CREATE TABLE tag (
    tag_id   smallint PRIMARY KEY,
    tag_name text NOT NULL UNIQUE
);
CREATE TABLE complaint (
    complaint_id         bigint PRIMARY KEY,
    date_received        date NOT NULL,
    date_sent_to_company date NOT NULL,
    company_id           integer NOT NULL REFERENCES company,
    sub_product_id       smallint NOT NULL REFERENCES sub_product,
    issue_id             smallint NOT NULL REFERENCES issue,
    sub_issue_id         smallint,
    state_code           char(2) REFERENCES state,
    channel_id           smallint NOT NULL REFERENCES channel,
    response_id          smallint NOT NULL REFERENCES company_response,
    public_response_id   smallint REFERENCES public_response,
    timely_response      boolean NOT NULL,
    FOREIGN KEY (sub_issue_id, issue_id) REFERENCES sub_issue (sub_issue_id, issue_id)
);
CREATE TABLE complaint_tag (
    complaint_id bigint NOT NULL REFERENCES complaint,
    tag_id       smallint NOT NULL REFERENCES tag,
    PRIMARY KEY (complaint_id, tag_id)
);
CREATE INDEX complaint_date_idx    ON complaint (date_received);
CREATE INDEX complaint_company_idx ON complaint (company_id);
CREATE INDEX complaint_product_idx ON complaint (sub_product_id);
CREATE INDEX complaint_issue_idx   ON complaint (issue_id, sub_issue_id);
CREATE INDEX complaint_state_idx   ON complaint (state_code);
CREATE INDEX complaint_tag_tag_idx ON complaint_tag (tag_id);
