-- Populate 3NF tables deterministically from staging and IBGE reference.
INSERT INTO brazil_state (state_code, state_name, ibge_region)
SELECT state_code, state_name, ibge_region
FROM state_reference
ORDER BY state_code;

INSERT INTO order_status (status_id, status_code, status_group, is_delivered, is_canceled)
SELECT row_number() OVER (ORDER BY s.order_status COLLATE "C"),
       s.order_status,
       CASE s.order_status
           WHEN 'delivered' THEN 'delivered'
           WHEN 'canceled' THEN 'canceled'
           WHEN 'unavailable' THEN 'unavailable'
           ELSE 'in_progress'
       END,
       s.order_status = 'delivered',
       s.order_status = 'canceled'
FROM (SELECT DISTINCT order_status FROM stage) s;

INSERT INTO customer_account (account_id, customer_unique_id)
SELECT row_number() OVER (ORDER BY s.customer_unique_id COLLATE "C"),
       s.customer_unique_id
FROM (SELECT DISTINCT customer_unique_id FROM stage) s;

INSERT INTO customer (customer_id, account_id, state_code)
SELECT s.customer_id, ca.account_id, s.customer_state
FROM stage s
JOIN customer_account ca USING (customer_unique_id)
ORDER BY s.customer_id COLLATE "C";

INSERT INTO orders (
    order_id, customer_id, status_id, purchase_date, approved_date, carrier_date,
    delivered_date, estimated_date, carrier_after_delivered, approved_after_carrier
)
SELECT s.order_id, s.customer_id, os.status_id, s.purchase_date, s.approved_date, s.carrier_date,
       s.delivered_date, s.estimated_date, s.carrier_after_delivered, s.approved_after_carrier
FROM stage s
JOIN order_status os ON os.status_code = s.order_status
ORDER BY s.purchase_date, s.order_id COLLATE "C";
