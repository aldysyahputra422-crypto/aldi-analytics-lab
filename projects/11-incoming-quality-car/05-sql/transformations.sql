SET search_path TO p11;

INSERT INTO supplier VALUES (1, 'Supplier A');
INSERT INTO part VALUES (1, 'Part X', 1);
INSERT INTO lot VALUES ('20260902', 1, '2026-09-02', 'OK'), ('20260916', 1, '2026-09-16', 'OK');
INSERT INTO surface_condition VALUES (1, 'Sudah sandblast'), (2, 'Belum sandblast');
INSERT INTO recheck_day SELECT DISTINCT recheck_date, day_name FROM stage;
INSERT INTO recheck_batch
SELECT s.source_row, 1, s.recheck_date, c.surface_id, s.ok_qty, s.ng_qty, s.oleng_04_qty, s.oleng_05_qty
FROM stage s JOIN surface_condition c ON c.surface_label = s.surface;
INSERT INTO bpm_step VALUES
    (1, 'Warehouse', 'Terima barang dari supplier, buat Incoming Inspection Request (IIR) ke IQC', NULL),
    (2, 'IQC', 'Inspeksi barang dan putuskan status OK / Reject', 1),
    (3, 'IQC', 'Jika Reject: terbitkan CAR ke Warehouse dan Procurement melalui email/portal', NULL),
    (4, 'Warehouse', 'Pindahkan barang NG ke Quarantine Area', NULL),
    (5, 'Procurement (Buyer)', 'Kirim CAR ke supplier, diskusi jadwal penggantian dengan supplier dan Inventory Controller', NULL),
    (6, 'Procurement (Buyer)', 'Putuskan disposisi Return / Scrap / Close PO, lalu follow-up PO pengganti', NULL),
    (7, 'IQC / QA', 'Jika NG sudah terkirim ke customer: informasikan ke QA Manager untuk dibahas dengan Marketing', NULL);
INSERT INTO case_event
SELECT event_id, event_date, actor, event, channel, channel IN ('IIR', 'CAR', 'Email'), bpm_step, source
FROM stage_event;
