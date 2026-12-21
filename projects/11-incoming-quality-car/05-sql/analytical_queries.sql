-- name: kpi
SELECT sum(checked_qty) AS checked, sum(ok_qty) AS ok, sum(ng_qty) AS ng,
       sum(oleng_04_qty) AS oleng_04, sum(oleng_05_qty) AS oleng_05, sum(borderline_qty) AS borderline,
       round(100.0 * sum(ng_qty) / sum(checked_qty), 2) AS ng_pct,
       round(100.0 * sum(borderline_qty) / sum(checked_qty), 2) AS borderline_pct,
       round(100.0 * sum(oleng_05_qty) / sum(checked_qty), 2) AS at_limit_pct,
       round(100.0 * sum(ok_qty) / sum(checked_qty), 2) AS ok_pct
FROM reporting_mart;

-- name: daily
SELECT recheck_date, day_name, count(*) AS sub_batches, sum(checked_qty) AS checked, sum(ng_qty) AS ng,
       sum(borderline_qty) AS borderline,
       round(100.0 * sum(ng_qty) / sum(checked_qty), 2) AS ng_pct,
       round(100.0 * sum(borderline_qty) / sum(checked_qty), 2) AS borderline_pct,
       sum(sum(checked_qty)) OVER (ORDER BY recheck_date) AS cumulative_checked
FROM reporting_mart GROUP BY 1, 2 ORDER BY 1;

-- name: surface
SELECT surface, count(*) AS sub_batches, sum(checked_qty) AS checked, sum(ng_qty) AS ng,
       round(100.0 * sum(ng_qty) / sum(checked_qty), 2) AS ng_pct,
       round(100.0 * sum(borderline_qty) / sum(checked_qty), 2) AS borderline_pct
FROM reporting_mart GROUP BY 1 ORDER BY 1;

-- name: sub_batch_spread
SELECT source_row, recheck_date, checked_qty, ng_qty,
       round(100.0 * ng_qty / checked_qty, 2) AS ng_pct,
       round(100.0 * borderline_qty / checked_qty, 2) AS borderline_pct
FROM reporting_mart ORDER BY source_row;

-- name: lead_times
-- Elapsed calendar days between recorded milestones; the complaint date was never written down.
WITH e AS (SELECT event_id, event_date FROM case_event)
SELECT 'Lot 20260902 datang -> recheck dimulai' AS interval_name,
       (SELECT event_date FROM e WHERE event_id = 'E04') - (SELECT event_date FROM e WHERE event_id = 'E01') AS days
UNION ALL SELECT 'Lot 20260916 datang -> recheck dimulai',
       (SELECT event_date FROM e WHERE event_id = 'E04') - (SELECT event_date FROM e WHERE event_id = 'E02')
UNION ALL SELECT 'Recheck dimulai -> recheck selesai',
       (SELECT event_date FROM e WHERE event_id = 'E05') - (SELECT event_date FROM e WHERE event_id = 'E04')
UNION ALL SELECT 'Recheck dimulai -> CAR terbit',
       (SELECT event_date FROM e WHERE event_id = 'E07') - (SELECT event_date FROM e WHERE event_id = 'E04')
UNION ALL SELECT 'Recheck selesai -> CAR terbit',
       (SELECT event_date FROM e WHERE event_id = 'E07') - (SELECT event_date FROM e WHERE event_id = 'E05')
UNION ALL SELECT 'CAR terbit -> eskalasi ke Direktur (disposisi belum ada)',
       (SELECT event_date FROM e WHERE event_id = 'E08') - (SELECT event_date FROM e WHERE event_id = 'E07')
UNION ALL SELECT 'Recheck dimulai -> eskalasi ke Direktur',
       (SELECT event_date FROM e WHERE event_id = 'E08') - (SELECT event_date FROM e WHERE event_id = 'E04');

-- name: bpm_compliance
SELECT b.step_no, b.pic, b.step, b.sla_days,
       count(e.event_id) AS recorded_events,
       count(e.event_id) FILTER (WHERE e.written) AS written_events
FROM bpm_step b LEFT JOIN case_event e USING (step_no)
GROUP BY 1, 2, 3, 4 ORDER BY 1;

-- name: event_channels
SELECT channel, written, count(*) AS events, count(*) FILTER (WHERE event_date IS NULL) AS undated
FROM case_event GROUP BY 1, 2 ORDER BY written DESC, events DESC, channel;
