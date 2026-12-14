ALTER TABLE complaint
    ADD CONSTRAINT complaint_received_2024 CHECK (date_received BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'),
    ADD CONSTRAINT complaint_sent_after_received CHECK (date_sent_to_company >= date_received);
ALTER TABLE state ADD CONSTRAINT state_code_format CHECK (state_code ~ '^[A-Z]{2}$');
ALTER TABLE state ADD CONSTRAINT state_region_domain CHECK (census_region IN
    ('Northeast','Midwest','South','West','Territory','Military mail'));
ALTER TABLE company_response ADD CONSTRAINT monetary_implies_relief CHECK (NOT is_monetary_relief OR is_any_relief);
ALTER TABLE product ADD CHECK (length(trim(product_name)) > 0);
ALTER TABLE sub_product ADD CHECK (length(trim(sub_product_name)) > 0);
ALTER TABLE issue ADD CHECK (length(trim(issue_name)) > 0);
ALTER TABLE sub_issue ADD CHECK (length(trim(sub_issue_name)) > 0);
ALTER TABLE company ADD CHECK (length(trim(company_name)) > 0);
ALTER TABLE tag ADD CHECK (length(trim(tag_name)) > 0);
ALTER TABLE state ADD CHECK (length(trim(state_name)) > 0);
ALTER TABLE channel ADD CHECK (length(trim(channel_name)) > 0);
ALTER TABLE company_response ADD CHECK (length(trim(response_name)) > 0);
ALTER TABLE public_response ADD CHECK (length(trim(public_response_text)) > 0);
