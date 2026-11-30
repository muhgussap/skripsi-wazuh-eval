# LEDGER.md: Ledger Item Penelitian

Diperbarui **Pembimbing** setelah Teknis memverifikasi dengan keluaran mentah dan Reviewer **mengusulkan penutupan** di `catatan/review_*.md`. Status: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`. Tanggal acuan awal: 30 November 2026.

**Aturan penutupan:** status `CLOSED` hanya sah jika kolom `Bukti` berisi **(a)** jalur `bukti/...` dengan keluaran mentah dan **(b)** jalur `catatan/review_...` yang menyarankan penutupan. Pengecualian historis: C-01 dan C-02 sudah `CLOSED` sebelum aturan ini berlaku; bukti aslinya tercatat di `PROJECT_CANON.md` Bagian 3. Aturan dua jalur berlaku untuk penutupan berikutnya.

| ID | Item | Pemilik | Status | Bukti |
|---|---|---|---|---|
| K-01 | Bukti `enabled 0` (sebaran EXECVE per jam 26 Nov, `journalctl -u auditd`, `auditctl -s`) | Teknis | DUGAAN-KUAT | - |
| K-02 | Keputusan baseline T1059.004 (A/B) | Peneliti | OPEN | - |
| K-03 | Alert per `agent.name` pada rentang evaluasi ("63 dari target" kurang akurat; 3 adalah rule 502 dari manager) | Teknis | OPEN | - |
| K-04 | Jumlah `IPT-SCAN-IN` per jendela iterasi (dugaan: iterasi 1 sekitar 120, lainnya sekitar 12-13) | Teknis | OPEN | - |
| K-05 | Sumber rule 5715 di jendela BENIGN (skrip tidak punya login sukses yang disengaja) | Teknis | OPEN | - |
| K-06 | Selisih +7.690 (gladi bersih) vs run resmi; tanggal gladi bersih (24 Nov) vs rotasi audit 26 Nov 00:17-00:21 | Teknis | OPEN (kemungkinan terjawab oleh K-01) | - |
| K-07 | Kalibrasi rule kompensasi T1110: `if_sid 5760` frequency 5/timeframe 30 **tidak punya margin** (iterasi 2 dan 7 hanya 4 alert 5760; lolos hanya lewat carryover 5 dtk). Pertimbangkan frequency 3-4/timeframe 30, uji batas (off-by-one) di logtest, dan uji varian serangan lebih lambat | Teknis + Reviewer | OPEN | - |
| K-08 | Keputusan `ignore=60` pada 100211 (per-episode vs per-iterasi) | Peneliti + Teknis | OPEN | - |
| K-09 | Isi cadangan `/var/log/audit` mencakup 26 Nov 17:17-17:21 (log aktif kini mulai 29 Nov 18:20; data 26 Nov ada di file rotasi) | Teknis | OPEN | - |
| K-10 | Revisi `penguncian_baseline.md`, jurnal, draf Bab IV (status per baris, redaksi, **10 keterbatasan**) | Pembimbing | OPEN | - |
| C-01 | Rantai bukti tautan 3 dan 4 (`wazuh-logtest`: kernel -> 4100 lvl 0; auditd -> 80700 lvl 0) | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3 |
| C-02 | `srcip` T1110 = 127.0.0.1; ambang 5551/5763; 5503 = 18x karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3; `data/alerts.json`; `data/hasil_default_resmi/classification_audit.csv` |
