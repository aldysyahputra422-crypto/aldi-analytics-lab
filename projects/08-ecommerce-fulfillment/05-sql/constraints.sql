-- Foreign keys, domain checks, and supporting indexes on 3NF tables.
ALTER TABLE brazil_state
    ADD CONSTRAINT brazil_state_code_chk CHECK (state_code ~ '^[A-Z]{2}$'),
    ADD CONSTRAINT brazil_state_name_chk CHECK (btrim(state_name) <> ''),
    ADD CONSTRAINT brazil_state_region_chk CHECK (ibge_region IN ('Norte', 'Nordeste', 'Centro-Oeste', 'Sudeste', 'Sul'));

ALTER TABLE order_status
    ADD CONSTRAINT order_status_code_chk CHECK (btrim(status_code) <> ''),
    ADD CONSTRAINT order_status_group_chk CHECK (status_group IN ('delivered', 'canceled', 'unavailable', 'in_progress')),
    ADD CONSTRAINT order_status_flags_chk CHECK (NOT (is_delivered AND is_canceled));

ALTER TABLE customer_account
    ADD CONSTRAINT customer_account_uid_chk CHECK (customer_unique_id ~ '^[0-9a-f]{32}$');

ALTER TABLE customer
    ADD CONSTRAINT customer_id_chk CHECK (customer_id ~ '^[0-9a-f]{32}$'),
    ADD CONSTRAINT customer_account_fk FOREIGN KEY (account_id) REFERENCES customer_account (account_id),
    ADD CONSTRAINT customer_state_fk FOREIGN KEY (state_code) REFERENCES brazil_state (state_code);

ALTER TABLE orders
    ADD CONSTRAINT orders_id_chk CHECK (order_id ~ '^[0-9a-f]{32}$'),
    ADD CONSTRAINT orders_customer_fk FOREIGN KEY (customer_id) REFERENCES customer (customer_id),
    ADD CONSTRAINT orders_status_fk FOREIGN KEY (status_id) REFERENCES order_status (status_id),
    ADD CONSTRAINT orders_purchase_2017_chk CHECK (purchase_date >= DATE '2017-01-01' AND purchase_date <= DATE '2017-12-31'),
    ADD CONSTRAINT orders_approved_ge_purchase_chk CHECK (approved_date IS NULL OR approved_date >= purchase_date),
    ADD CONSTRAINT orders_carrier_ge_purchase_chk CHECK (carrier_date IS NULL OR carrier_date >= purchase_date),
    ADD CONSTRAINT orders_delivered_ge_purchase_chk CHECK (delivered_date IS NULL OR delivered_date >= purchase_date),
    ADD CONSTRAINT orders_estimated_ge_purchase_chk CHECK (estimated_date >= purchase_date);

CREATE INDEX customer_account_idx ON customer (account_id);
CREATE INDEX customer_state_idx ON customer (state_code);
CREATE INDEX orders_purchase_date_idx ON orders (purchase_date);
CREATE INDEX orders_status_idx ON orders (status_id);
