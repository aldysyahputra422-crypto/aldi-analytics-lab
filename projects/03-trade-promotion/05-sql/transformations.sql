-- Surrogate keys follow byte order (COLLATE "C") so every rebuild assigns identical ids.
INSERT INTO category
SELECT row_number() OVER (ORDER BY category_name COLLATE "C"), category_name
FROM (SELECT DISTINCT category_name FROM stage) s;

INSERT INTO brand
SELECT row_number() OVER (ORDER BY s.brand_name COLLATE "C"), c.category_id, s.brand_name
FROM (SELECT DISTINCT category_name, brand_name FROM stage) s
JOIN category c ON c.category_name = s.category_name;

INSERT INTO sku
SELECT DISTINCT s.sku_code, b.brand_id, s.sku_name, s.list_price, s.cost
FROM stage s
JOIN brand b ON b.brand_name = s.brand_name
ORDER BY s.sku_code;

INSERT INTO promo_mechanic
SELECT row_number() OVER (ORDER BY discount_rate, mechanic_name COLLATE "C"), mechanic_name, discount_rate
FROM (SELECT DISTINCT mechanic_name, discount_rate FROM stage) s;

INSERT INTO promo_campaign
SELECT DISTINCT s.promo_id, m.mechanic_id, s.promo_name, s.promo_start, s.promo_end
FROM stage s
JOIN promo_mechanic m ON m.mechanic_name = s.mechanic_name
WHERE s.promo_id IS NOT NULL
ORDER BY s.promo_id;

INSERT INTO tag
SELECT row_number() OVER (ORDER BY t COLLATE "C"), t
FROM (SELECT DISTINCT unnest(string_to_array(promo_tags, ', ')) AS t FROM stage WHERE promo_tags IS NOT NULL) s;

INSERT INTO daily_sale
SELECT s.sale_id, s.sale_date, s.sku_code, s.promo_id, s.units
FROM stage s
ORDER BY s.sale_id;

INSERT INTO sale_tag
SELECT s.sale_id, t.tag_id
FROM stage s
CROSS JOIN LATERAL unnest(string_to_array(s.promo_tags, ', ')) AS x(tag_name)
JOIN tag t ON t.tag_name = x.tag_name
WHERE s.promo_tags IS NOT NULL;
