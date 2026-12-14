-- Staging: one row per awarded goods/services procurement process (ICW/OCDS 2023, anonymized suppliers).
CREATE TEMP TABLE stage (
    ocid                     text PRIMARY KEY,
    award_id                 text NOT NULL UNIQUE,
    award_date               date NOT NULL,
    buyer_id                 text,
    buyer_name               text,
    buyer_type_code          text,
    buyer_type_name          text,
    procuring_entity_id      integer NOT NULL,
    procuring_entity_name    text NOT NULL,
    category_code            text NOT NULL,
    category_label           text NOT NULL,
    subcategory_code         text NOT NULL,
    subcategory_label        text NOT NULL,
    tender_date_published    date,
    tender_min_value_idr     numeric(18,2) NOT NULL,
    award_value_idr          numeric(18,2) NOT NULL,
    currency_code            char(3) NOT NULL,
    supplier_codes           text NOT NULL,
    supplier_count           smallint NOT NULL,
    placeholder_pub_date     boolean NOT NULL,
    has_status_note          boolean NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE supplier_meta (
    supplier_code text PRIMARY KEY,
    raw_id_count  smallint NOT NULL
) ON COMMIT DROP;

-- 3NF operational model
CREATE TABLE buyer_type (
    buyer_type_code char(1) PRIMARY KEY,
    buyer_type_name text NOT NULL UNIQUE
);

CREATE TABLE buyer (
    buyer_id        text PRIMARY KEY,
    buyer_name      text NOT NULL UNIQUE,
    buyer_type_code char(1) NOT NULL REFERENCES buyer_type
);

CREATE TABLE procuring_entity (
    procuring_entity_id   integer PRIMARY KEY,
    procuring_entity_name text NOT NULL UNIQUE
);

CREATE TABLE procurement_category (
    category_id    smallint PRIMARY KEY,
    category_code  text NOT NULL UNIQUE,
    category_label text NOT NULL UNIQUE
);

CREATE TABLE procurement_subcategory (
    subcategory_id    smallint PRIMARY KEY,
    category_id       smallint NOT NULL REFERENCES procurement_category,
    subcategory_code  text NOT NULL UNIQUE,
    subcategory_label text NOT NULL UNIQUE
);

CREATE TABLE currency (
    currency_code char(3) PRIMARY KEY,
    currency_name text NOT NULL UNIQUE
);

CREATE TABLE supplier (
    supplier_id   integer PRIMARY KEY,
    supplier_code text NOT NULL UNIQUE,
    raw_id_count  smallint NOT NULL
);

CREATE TABLE procurement_process (
    ocid                  text PRIMARY KEY,
    buyer_id              text REFERENCES buyer,
    procuring_entity_id   integer NOT NULL REFERENCES procuring_entity,
    subcategory_id        smallint NOT NULL REFERENCES procurement_subcategory,
    tender_date_published date,
    tender_min_value_idr  numeric(18,2) NOT NULL,
    placeholder_pub_date  boolean NOT NULL,
    has_status_note       boolean NOT NULL
);

CREATE TABLE award (
    ocid            text NOT NULL REFERENCES procurement_process,
    award_id        text NOT NULL UNIQUE,
    award_date      date NOT NULL,
    award_value_idr numeric(18,2) NOT NULL,
    currency_code   char(3) NOT NULL REFERENCES currency,
    PRIMARY KEY (ocid, award_id)
);

CREATE TABLE award_supplier (
    ocid        text NOT NULL,
    award_id    text NOT NULL,
    supplier_id integer NOT NULL REFERENCES supplier,
    PRIMARY KEY (ocid, award_id, supplier_id),
    FOREIGN KEY (ocid, award_id) REFERENCES award (ocid, award_id)
);

CREATE INDEX process_buyer_idx        ON procurement_process (buyer_id);
CREATE INDEX process_pe_idx           ON procurement_process (procuring_entity_id);
CREATE INDEX process_subcat_idx       ON procurement_process (subcategory_id);
CREATE INDEX award_date_idx           ON award (award_date);
CREATE INDEX award_supplier_sup_idx   ON award_supplier (supplier_id);
