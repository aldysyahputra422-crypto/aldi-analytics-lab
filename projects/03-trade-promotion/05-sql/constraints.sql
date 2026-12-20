ALTER TABLE daily_sale
    ADD CONSTRAINT daily_sale_date_window CHECK (sale_date BETWEEN DATE '2026-01-05' AND DATE '2026-03-29'),
    ADD CONSTRAINT daily_sale_units_range CHECK (units BETWEEN 0 AND 150);

ALTER TABLE sku
    ADD CONSTRAINT sku_code_format CHECK (sku_code ~ '^SKU-[0-9]{2}$'),
    ADD CONSTRAINT sku_price_range CHECK (list_price BETWEEN 10000 AND 90000),
    ADD CONSTRAINT sku_cost_ratio CHECK (cost >= floor(list_price * 0.55) AND cost <= ceil(list_price * 0.85) + 100),
    ADD CONSTRAINT sku_cost_below_price CHECK (cost < list_price);

ALTER TABLE promo_mechanic
    ADD CONSTRAINT mechanic_discount_domain CHECK (discount_rate IN (0.00, 0.10, 0.20));

ALTER TABLE promo_campaign
    ADD CONSTRAINT promo_id_format CHECK (promo_id ~ '^PRM-[0-9]{2}$'),
    ADD CONSTRAINT promo_dates_order CHECK (end_date >= start_date),
    ADD CONSTRAINT promo_window CHECK (start_date >= DATE '2026-01-05' AND end_date <= DATE '2026-03-29');

ALTER TABLE category ADD CHECK (length(trim(category_name)) > 0);
ALTER TABLE brand ADD CHECK (length(trim(brand_name)) > 0);
ALTER TABLE sku ADD CHECK (length(trim(sku_name)) > 0);
ALTER TABLE promo_mechanic ADD CHECK (length(trim(mechanic_name)) > 0);
ALTER TABLE promo_campaign ADD CHECK (length(trim(promo_name)) > 0);
ALTER TABLE tag ADD CHECK (length(trim(tag_name)) > 0);
