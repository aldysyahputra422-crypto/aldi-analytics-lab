ALTER TABLE award
    ADD CONSTRAINT award_date_2023 CHECK (award_date BETWEEN DATE '2023-01-01' AND DATE '2023-12-31'),
    ADD CONSTRAINT award_value_positive CHECK (award_value_idr > 0);

ALTER TABLE procurement_process
    ADD CONSTRAINT tender_min_value_positive CHECK (tender_min_value_idr > 0),
    ADD CONSTRAINT tender_pub_date_valid CHECK (
        tender_date_published IS NULL
        OR (tender_date_published >= DATE '2008-01-01' AND tender_date_published <= DATE '2023-12-31')
    ),
    ADD CONSTRAINT placeholder_pub_implies_null CHECK (NOT placeholder_pub_date OR tender_date_published IS NULL);

ALTER TABLE buyer_type
    ADD CONSTRAINT buyer_type_code_format CHECK (buyer_type_code ~ '^[A-Z]$'),
    ADD CHECK (length(trim(buyer_type_name)) > 0);

ALTER TABLE buyer
    ADD CHECK (length(trim(buyer_id)) > 0),
    ADD CHECK (length(trim(buyer_name)) > 0);

ALTER TABLE procuring_entity
    ADD CHECK (procuring_entity_id > 0),
    ADD CHECK (length(trim(procuring_entity_name)) > 0);

ALTER TABLE procurement_category
    ADD CHECK (length(trim(category_code)) > 0),
    ADD CHECK (length(trim(category_label)) > 0);

ALTER TABLE procurement_subcategory
    ADD CHECK (length(trim(subcategory_code)) > 0),
    ADD CHECK (length(trim(subcategory_label)) > 0);

ALTER TABLE currency
    ADD CONSTRAINT currency_code_format CHECK (currency_code ~ '^[A-Z]{3}$'),
    ADD CHECK (length(trim(currency_name)) > 0);

ALTER TABLE supplier
    ADD CONSTRAINT supplier_code_format CHECK (supplier_code ~ '^SUP-[0-9]{5}$'),
    ADD CONSTRAINT supplier_raw_id_positive CHECK (raw_id_count >= 1);
