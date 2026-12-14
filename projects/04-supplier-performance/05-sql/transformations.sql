-- Surrogate keys follow byte order (COLLATE "C") so every rebuild assigns identical ids.
INSERT INTO buyer_type
SELECT DISTINCT buyer_type_code, buyer_type_name
FROM stage
WHERE buyer_type_code IS NOT NULL;

INSERT INTO buyer
SELECT DISTINCT buyer_id, buyer_name, buyer_type_code
FROM stage
WHERE buyer_id IS NOT NULL;

INSERT INTO procuring_entity
SELECT DISTINCT procuring_entity_id, procuring_entity_name
FROM stage
ORDER BY procuring_entity_id;

INSERT INTO procurement_category
SELECT row_number() OVER (ORDER BY category_code COLLATE "C"), category_code, category_label
FROM (SELECT DISTINCT category_code, category_label FROM stage) s;

INSERT INTO procurement_subcategory
SELECT row_number() OVER (ORDER BY s.subcategory_code COLLATE "C"),
       c.category_id, s.subcategory_code, s.subcategory_label
FROM (SELECT DISTINCT category_code, subcategory_code, subcategory_label FROM stage) s
JOIN procurement_category c USING (category_code);

INSERT INTO currency
SELECT DISTINCT currency_code,
       CASE currency_code WHEN 'IDR' THEN 'Indonesian Rupiah' ELSE currency_code END
FROM stage;

INSERT INTO supplier
SELECT row_number() OVER (ORDER BY supplier_code COLLATE "C"), supplier_code, raw_id_count
FROM supplier_meta;

INSERT INTO procurement_process
SELECT s.ocid, s.buyer_id, s.procuring_entity_id, sc.subcategory_id,
       s.tender_date_published, s.tender_min_value_idr,
       s.placeholder_pub_date, s.has_status_note
FROM stage s
JOIN procurement_subcategory sc ON sc.subcategory_code = s.subcategory_code;

INSERT INTO award
SELECT ocid, award_id, award_date, award_value_idr, currency_code
FROM stage;

INSERT INTO award_supplier
SELECT s.ocid, s.award_id, sup.supplier_id
FROM stage s
CROSS JOIN LATERAL unnest(string_to_array(s.supplier_codes, ', ')) AS x(code)
JOIN supplier sup ON sup.supplier_code = x.code;
