-- Surrogate keys follow byte order (COLLATE "C") so every rebuild assigns the same ids.
INSERT INTO product
SELECT row_number() OVER (ORDER BY product COLLATE "C"), product
FROM (SELECT DISTINCT product FROM stage) s;

INSERT INTO sub_product
SELECT row_number() OVER (ORDER BY s.sub_product COLLATE "C"), p.product_id, s.sub_product
FROM (SELECT DISTINCT product, sub_product FROM stage) s JOIN product p ON p.product_name = s.product;

INSERT INTO issue
SELECT row_number() OVER (ORDER BY issue COLLATE "C"), issue
FROM (SELECT DISTINCT issue FROM stage) s;

INSERT INTO sub_issue
SELECT row_number() OVER (ORDER BY i.issue_name COLLATE "C", s.sub_issue COLLATE "C"), i.issue_id, s.sub_issue
FROM (SELECT DISTINCT issue, sub_issue FROM stage WHERE sub_issue IS NOT NULL) s
JOIN issue i ON i.issue_name = s.issue;

INSERT INTO company
SELECT row_number() OVER (ORDER BY company COLLATE "C"), company
FROM (SELECT DISTINCT company FROM stage) s;

INSERT INTO state
SELECT r.state_code, r.state_name, r.census_region
FROM state_reference r WHERE r.state_code IN (SELECT state FROM stage);

INSERT INTO channel
SELECT row_number() OVER (ORDER BY submitted_via COLLATE "C"), submitted_via
FROM (SELECT DISTINCT submitted_via FROM stage) s;

INSERT INTO company_response
SELECT row_number() OVER (ORDER BY company_response COLLATE "C"), company_response,
       company_response = 'Closed with monetary relief',
       company_response IN ('Closed with monetary relief', 'Closed with non-monetary relief')
FROM (SELECT DISTINCT company_response FROM stage) s;

INSERT INTO public_response
SELECT row_number() OVER (ORDER BY company_public_response COLLATE "C"), company_public_response
FROM (SELECT DISTINCT company_public_response FROM stage WHERE company_public_response IS NOT NULL) s;

INSERT INTO tag
SELECT row_number() OVER (ORDER BY t COLLATE "C"), t
FROM (SELECT DISTINCT unnest(string_to_array(tags, ', ')) AS t FROM stage) s;

INSERT INTO complaint
SELECT s.complaint_id, s.date_received, s.date_sent_to_company, c.company_id, sp.sub_product_id,
       i.issue_id, si.sub_issue_id, s.state, ch.channel_id, r.response_id, pr.public_response_id,
       s.timely_response = 'Yes'
FROM stage s
JOIN company c ON c.company_name = s.company
JOIN sub_product sp ON sp.sub_product_name = s.sub_product
JOIN issue i ON i.issue_name = s.issue
LEFT JOIN sub_issue si ON si.issue_id = i.issue_id AND si.sub_issue_name = s.sub_issue
JOIN channel ch ON ch.channel_name = s.submitted_via
JOIN company_response r ON r.response_name = s.company_response
LEFT JOIN public_response pr ON pr.public_response_text = s.company_public_response;

INSERT INTO complaint_tag
SELECT s.complaint_id, t.tag_id
FROM stage s CROSS JOIN LATERAL unnest(string_to_array(s.tags, ', ')) AS x(tag_name)
JOIN tag t ON t.tag_name = x.tag_name;
