DO $$
BEGIN
    -- 1. Lossless round trip (daily): 3NF rebuilt matches stage in both directions.
    IF EXISTS (
        WITH restored AS (
            SELECT o.obs_id, st.city_id, o.store_id, fc.management_group_id, sc.first_category_id,
                   tc.second_category_id, p.third_category_id, o.product_id, o.dt,
                   o.sale_amount, o.stock_hour6_22_cnt, o.discount,
                   cd.holiday_flag::int::smallint, o.activity_flag::int::smallint,
                   w.precpt, w.avg_temperature, w.avg_humidity, w.avg_wind_level,
                   o.pred_lag7, o.pred_ma4, o.train4w_oos_days
            FROM daily_observation o
            JOIN store st USING (store_id)
            JOIN product p USING (product_id)
            JOIN third_category tc USING (third_category_id)
            JOIN second_category sc USING (second_category_id)
            JOIN first_category fc USING (first_category_id)
            JOIN calendar_date cd USING (dt)
            JOIN store_day_weather w USING (store_id, dt)
        ),
        src AS (
            SELECT obs_id, city_id, store_id, management_group_id, first_category_id,
                   second_category_id, third_category_id, product_id, dt,
                   sale_amount, stock_hour6_22_cnt, discount, holiday_flag, activity_flag,
                   precpt, avg_temperature, avg_humidity, avg_wind_level,
                   pred_lag7, pred_ma4, train4w_oos_days
            FROM stage
        )
        (TABLE restored EXCEPT ALL TABLE src)
        UNION ALL
        (TABLE src EXCEPT ALL TABLE restored)
    ) THEN RAISE EXCEPTION 'daily round trip mismatch'; END IF;

    -- 2. Lossless 1NF check: hourly sum equals daily sale_amount and daytime OOS count (06..21) equals stock_hour6_22_cnt.
    IF EXISTS (
        SELECT 1
        FROM daily_observation o
        JOIN (
            SELECT obs_id,
                   count(*) AS n_hours,
                   sum(hour_sale) AS sum_sale,
                   sum(is_stockout::int) FILTER (WHERE hour_of_day BETWEEN 6 AND 21) AS sum_oos
            FROM hourly_observation
            GROUP BY obs_id
        ) h USING (obs_id)
        WHERE h.n_hours <> 24
           OR abs(h.sum_sale - o.sale_amount) > 0.001
           OR h.sum_oos <> o.stock_hour6_22_cnt
    ) THEN RAISE EXCEPTION 'hourly 1NF reconciliation mismatch'; END IF;

    -- 3. Star & mart cardinality and additive totals check.
    IF (SELECT ROW(count(*), count(DISTINCT obs_id), sum(stockout_day_flag),
                   sum(full_day_oos_flag), sum(zero_sale_flag), sum(discount_zero_flag))
        FROM reporting_mart)
       IS DISTINCT FROM ROW(18536::bigint, 18536::bigint, 7486::bigint,
                            1976::bigint, 2096::bigint, 32::bigint)
    THEN RAISE EXCEPTION 'reporting_mart totals mismatch'; END IF;

    IF (SELECT ROW((SELECT count(*) FROM city),
                   (SELECT count(*) FROM store),
                   (SELECT count(*) FROM management_group),
                   (SELECT count(*) FROM first_category),
                   (SELECT count(*) FROM second_category),
                   (SELECT count(*) FROM third_category),
                   (SELECT count(*) FROM product),
                   (SELECT count(*) FROM calendar_date),
                   (SELECT count(*) FROM store_day_weather),
                   (SELECT count(*) FROM daily_observation),
                   (SELECT count(*) FROM hourly_observation),
                   (SELECT count(*) FROM fact_forecast_eval)))
       IS DISTINCT FROM ROW(1::bigint, 101::bigint, 7::bigint, 23::bigint, 43::bigint, 96::bigint,
                            173::bigint, 7::bigint, 707::bigint, 18536::bigint, 444864::bigint, 18536::bigint)
    THEN RAISE EXCEPTION 'entity cardinality mismatch'; END IF;

    -- 4. Negative tests (8 constraint checks): each must be rejected.
    BEGIN
        INSERT INTO calendar_date VALUES (DATE '2024-06-25', false, 2);
        RAISE EXCEPTION 'out-of-window date accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_observation
        SELECT obs_id + 900000, store_id, product_id, dt, -0.5, stock_hour6_22_cnt,
               discount, activity_flag, pred_lag7, pred_ma4, train4w_oos_days
        FROM daily_observation LIMIT 1;
        RAISE EXCEPTION 'negative sale_amount accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_observation
        SELECT obs_id + 900000, store_id, product_id, dt, sale_amount, 17,
               discount, activity_flag, pred_lag7, pred_ma4, train4w_oos_days
        FROM daily_observation LIMIT 1;
        RAISE EXCEPTION 'stock_hour6_22_cnt > 16 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_observation
        SELECT obs_id + 900000, -1, product_id, dt, sale_amount, stock_hour6_22_cnt,
               discount, activity_flag, pred_lag7, pred_ma4, train4w_oos_days
        FROM daily_observation LIMIT 1;
        RAISE EXCEPTION 'orphan store accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL; END;

    BEGIN
        INSERT INTO daily_observation
        SELECT obs_id + 900000, store_id, product_id, dt, sale_amount, stock_hour6_22_cnt,
               discount, activity_flag, pred_lag7, pred_ma4, train4w_oos_days
        FROM daily_observation LIMIT 1;
        RAISE EXCEPTION 'duplicate (store_id, product_id, dt) accepted';
    EXCEPTION WHEN unique_violation THEN NULL; END;

    BEGIN
        INSERT INTO hourly_observation VALUES (1, 24, 0.0, false);
        RAISE EXCEPTION 'hour_of_day = 24 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO store_day_weather VALUES (106, DATE '2024-06-26', 0, 25, 105, 1);
        RAISE EXCEPTION 'humidity > 100 accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;

    BEGIN
        INSERT INTO fact_forecast_eval
        SELECT obs_id + 900000, date_key, store_key, product_key, band_key,
               sale_amount, pred_lag7, pred_ma4, abs_err_lag7, abs_err_ma4,
               signed_err_lag7, signed_err_ma4, 0, 0, 1, 0, discount, 0, 0, 0, 0, 25
        FROM fact_forecast_eval LIMIT 1;
        RAISE EXCEPTION 'full_day_oos_flag > stockout_day_flag accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
