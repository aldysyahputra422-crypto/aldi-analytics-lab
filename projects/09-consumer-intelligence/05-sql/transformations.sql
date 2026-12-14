INSERT INTO product
SELECT row_number() OVER (ORDER BY product COLLATE "C"), product
FROM (SELECT DISTINCT product FROM stage) AS names;
INSERT INTO issue
SELECT row_number() OVER (ORDER BY issue COLLATE "C"), issue
FROM (SELECT DISTINCT issue FROM stage) AS names;
INSERT INTO complaint_month
SELECT month_start, product_id, issue_id, complaints, late, monetary
FROM stage JOIN product USING (product) JOIN issue USING (issue);
