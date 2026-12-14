-- Dimensional layer for reporting. Grain of fact_award: one awarded goods/services tender (ocid).
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    month_start  date NOT NULL,
    month_number smallint NOT NULL,
    quarter      smallint NOT NULL,
    iso_weekday  smallint NOT NULL
);
INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int, d, date_trunc('month', d)::date,
       extract(month FROM d), extract(quarter FROM d), extract(isodow FROM d)
FROM generate_series(DATE '2023-01-01', DATE '2023-12-31', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_buyer (
    buyer_key       integer PRIMARY KEY,
    buyer_id        text UNIQUE,
    buyer_name      text NOT NULL,
    buyer_type_code char(1),
    buyer_type_name text NOT NULL
);
INSERT INTO dim_buyer VALUES (0, NULL, 'Tidak tercatat', NULL, 'Tidak tercatat');
INSERT INTO dim_buyer
SELECT row_number() OVER (ORDER BY b.buyer_id COLLATE "C"),
       b.buyer_id, b.buyer_name, b.buyer_type_code, bt.buyer_type_name
FROM buyer b
JOIN buyer_type bt USING (buyer_type_code);

CREATE TABLE dim_procuring_entity (
    procuring_entity_key  integer PRIMARY KEY,
    procuring_entity_id   integer NOT NULL UNIQUE,
    procuring_entity_name text NOT NULL
);
INSERT INTO dim_procuring_entity
SELECT row_number() OVER (ORDER BY procuring_entity_id), procuring_entity_id, procuring_entity_name
FROM procuring_entity;

CREATE TABLE dim_category (
    category_key      smallint PRIMARY KEY,
    category_code     text NOT NULL,
    category_label    text NOT NULL,
    subcategory_code  text NOT NULL UNIQUE,
    subcategory_label text NOT NULL
);
INSERT INTO dim_category
SELECT sc.subcategory_id, c.category_code, c.category_label, sc.subcategory_code, sc.subcategory_label
FROM procurement_subcategory sc
JOIN procurement_category c USING (category_id);

CREATE TABLE dim_supplier (
    supplier_key  integer PRIMARY KEY,
    supplier_code text NOT NULL UNIQUE,
    raw_id_count  smallint NOT NULL
);
INSERT INTO dim_supplier VALUES (0, 'MULTI_SUPPLIER', 0);
INSERT INTO dim_supplier
SELECT supplier_id, supplier_code, raw_id_count FROM supplier;

CREATE TABLE fact_award (
    ocid                        text PRIMARY KEY,
    award_id                    text NOT NULL UNIQUE,
    date_key                    integer NOT NULL REFERENCES dim_date,
    buyer_key                   integer NOT NULL REFERENCES dim_buyer,
    procuring_entity_key        integer NOT NULL REFERENCES dim_procuring_entity,
    category_key                smallint NOT NULL REFERENCES dim_category,
    supplier_key                integer NOT NULL REFERENCES dim_supplier,
    award_count                 smallint NOT NULL CHECK (award_count = 1),
    award_value_idr             numeric(18,2) NOT NULL CHECK (award_value_idr > 0),
    tender_min_value_idr        numeric(18,2) NOT NULL CHECK (tender_min_value_idr > 0),
    award_to_min_ratio          numeric(10,4) NOT NULL CHECK (award_to_min_ratio > 0),
    supplier_count              smallint NOT NULL CHECK (supplier_count >= 1),
    multi_supplier_flag         smallint NOT NULL CHECK (multi_supplier_flag IN (0, 1)),
    missing_buyer_flag          smallint NOT NULL CHECK (missing_buyer_flag IN (0, 1)),
    eligible_concentration_flag smallint NOT NULL CHECK (eligible_concentration_flag IN (0, 1)),
    placeholder_pub_date_flag   smallint NOT NULL CHECK (placeholder_pub_date_flag IN (0, 1)),
    days_pub_to_award           integer CHECK (days_pub_to_award IS NULL OR days_pub_to_award >= 0),
    CHECK (multi_supplier_flag = CASE WHEN supplier_count > 1 THEN 1 ELSE 0 END),
    CHECK (eligible_concentration_flag = CASE WHEN multi_supplier_flag = 0 AND missing_buyer_flag = 0 THEN 1 ELSE 0 END),
    CHECK (placeholder_pub_date_flag = 0 OR days_pub_to_award IS NULL)
);

WITH sup_agg AS (
    SELECT ocid, award_id,
           count(*)::smallint AS supplier_count,
           CASE WHEN count(*) = 1 THEN min(supplier_id) ELSE 0 END AS supplier_key
    FROM award_supplier
    GROUP BY ocid, award_id
)
INSERT INTO fact_award
SELECT a.ocid, a.award_id,
       to_char(a.award_date, 'YYYYMMDD')::int,
       coalesce(db.buyer_key, 0),
       dpe.procuring_entity_key,
       p.subcategory_id,
       sa.supplier_key,
       1,
       a.award_value_idr,
       p.tender_min_value_idr,
       round(a.award_value_idr / p.tender_min_value_idr, 4),
       sa.supplier_count,
       (sa.supplier_count > 1)::int,
       (p.buyer_id IS NULL)::int,
       (sa.supplier_count = 1 AND p.buyer_id IS NOT NULL)::int,
       p.placeholder_pub_date::int,
       CASE WHEN p.tender_date_published IS NOT NULL THEN (a.award_date - p.tender_date_published) ELSE NULL END
FROM award a
JOIN procurement_process p USING (ocid)
JOIN sup_agg sa USING (ocid, award_id)
JOIN dim_procuring_entity dpe ON dpe.procuring_entity_id = p.procuring_entity_id
LEFT JOIN dim_buyer db ON db.buyer_id = p.buyer_id;

CREATE INDEX fact_award_date_idx     ON fact_award (date_key);
CREATE INDEX fact_award_buyer_idx    ON fact_award (buyer_key);
CREATE INDEX fact_award_category_idx ON fact_award (category_key);
CREATE INDEX fact_award_supplier_idx ON fact_award (supplier_key);
