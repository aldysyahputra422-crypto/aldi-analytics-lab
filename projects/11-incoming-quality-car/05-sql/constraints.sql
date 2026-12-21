SET search_path TO p11;

ALTER TABLE stage ADD CONSTRAINT stage_qty_nonneg
    CHECK (ok_qty >= 0 AND ng_qty >= 0 AND oleng_04_qty >= 0 AND oleng_05_qty >= 0);
ALTER TABLE stage ADD CONSTRAINT stage_surface_known CHECK (surface IN ('Sudah sandblast', 'Belum sandblast'));
ALTER TABLE recheck_batch ADD CONSTRAINT batch_qty_nonneg
    CHECK (ok_qty >= 0 AND ng_qty >= 0 AND oleng_04_qty >= 0 AND oleng_05_qty >= 0);
ALTER TABLE recheck_batch ADD CONSTRAINT batch_not_empty
    CHECK (ok_qty + ng_qty + oleng_04_qty + oleng_05_qty > 0);
ALTER TABLE recheck_day ADD CONSTRAINT day_name_matches
    CHECK (day_name = (ARRAY['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'])[extract(dow FROM recheck_date)::int + 1]);
ALTER TABLE lot ADD CONSTRAINT lot_no_is_arrival
    CHECK (lot_no = to_char(arrival_date, 'YYYYMMDD'));
ALTER TABLE lot ADD CONSTRAINT lot_result_known CHECK (incoming_result IN ('OK', 'Reject'));
ALTER TABLE bpm_step ADD CONSTRAINT sla_positive CHECK (sla_days IS NULL OR sla_days > 0);
ALTER TABLE case_event ADD CONSTRAINT channel_known
    CHECK (channel IN ('IIR', 'Telepon (tanpa laporan tertulis)', 'Internal', 'Lisan', 'CAR', 'Email'));
ALTER TABLE case_event ADD CONSTRAINT written_matches_channel
    CHECK (written = (channel IN ('IIR', 'CAR', 'Email')));
