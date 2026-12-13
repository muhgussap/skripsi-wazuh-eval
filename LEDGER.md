# LEDGER.md: Ledger Item Penelitian

Diperbarui **Pembimbing** setelah Teknis memverifikasi dengan keluaran mentah dan Reviewer **mengusulkan penutupan** di `catatan/review_*.md`. Status: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`. Tanggal acuan awal: 30 November 2026.

**Aturan penutupan:** status `CLOSED` hanya sah jika kolom `Bukti` berisi **(a)** jalur `bukti/...` dengan keluaran mentah dan **(b)** jalur `catatan/review_...` yang menyarankan penutupan. Pengecualian historis: C-01 dan C-02 sudah `CLOSED` sebelum aturan ini berlaku; bukti aslinya tercatat di `PROJECT_CANON.md` Bagian 3. Aturan dua jalur berlaku untuk penutupan berikutnya.

| ID | Item | Pemilik | Status | Bukti |
|---|---|---|---|---|
| K-01 | **Nol record audit tipe apa pun** pada `1795681232–1795707239` (16:20:32–23:33:59). Jendela ini **subset** dari jeda yang dimulai `CONFIG_CHANGE op=set audit_enabled=0 old=1` pada **05:58:33** (`serial 20223`); record kembali teramati **23:35:07** (jendela run T1059.004 `17:17:25–17:20:39`; skrip verifikasi memakai batas `17:20:42` = +3 dtk — keduanya nol). **Batas A-5 (wajib dikutip di Bab IV):** keluaran pra-registrasi hanya sah untuk pertanyaan "ada/tidaknya record", **bukan** untuk menilai P1/P2/P4 dan **bukan** untuk menetapkan penyebab; **P4 = `TIDAK DIUKUR`**; **P1 = `TIDAK MENGUJI TITIK MATI`** (dicabut 3 Des). **Tidak** membuktikan `enabled 0` sepanjang jeda: record `20224–20226` (tipe belum dicetak) dan AVC `20227` pada 16:20:31 belum dijelaskan, dan tidak ada record transisi `0→1` — itu **K-11b** | Teknis | CLOSED | `bukti/K-01_2026-12-01.txt`; `bukti/K-01_tambahan_2026-12-01.txt`; `bukti/K-01_diagnostik_2026-12-01.txt`; `bukti/K-01_journal_boot-2_2026-12-01.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `bukti/K-01_uji_restart_journald_2026-12-03.txt`; `catatan/review_2026-12-01_k01_data.md`; `catatan/review_2026-12-03_k01_k11.md` §5.1 |
| K-02a | **Opsi A — ulang Fase 3 T1059.004 pada ruleset default dengan protokol v3** (deviasi: satu fase, hari berbeda; baris 26 Nov tetap `TIDAK TERUKUR/TERCEMAR`). Terlaksana 12 Des 2026: 490 EXECVE kerja (49×10), 0 alert level ≥ 5, 0/10 strict-mitre, 0 tak teratribusi; CI Wilson 95% 0–27,8%. Logtest serial 5563 → decoder `auditd` → rule 80700 level 0 (**eksplorasi satu serial; bukan jalur agen→manager**). Selisih 60 vs 49 = **DUGAAN-KUAT** (daftar 11 proses di `CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md` §2.2b); penyebab pasti menunggu Reviewer. **Rantai operasional terkonfirmasi 13 Des (`a737ad4`):** `localfile` audit terpasang di `ossec.conf` agen (baris 205–208); `wazuh-logcollector` memantau `/var/log/audit/audit.log` sejak 08:52:22 tanpa restart sampai 13 Des 06:45:43 (2 baris `1950`); 21 alert PAM agen 001 (10× `5501` + 11× `5502`, level 3) mengalir 14:24:41–15:05:13; PAM berasal dari `journald`, bukan `audit.log`. **Batas:** konfirmasi rantai operasional, **bukan** bukti pengiriman per-baris (`archives.json`/`logall_json` nonaktif); hash ruleset tercatat **post-hoc**; syarat ii/iii Reviewer belum penuh. **Ditutup atas keputusan Peneliti 13 Des 2026; Reviewer belum meninjau `a737ad4` — usul penutupan formal menyusul.** | Peneliti | CLOSED | `bukti/fase3_20261212_r2/**`; `bukti/wazuh_logtest_r2_20261212.txt`; `bukti/logtest_input_r2_5563_20261212.txt`; `bukti/ossec_log_agent_20261212.txt` (sha256 `FB85230A…B672`); `bukti/ossec_log_agent_20261212_b.txt` (`1A49F9E3…7679`); `bukti/ossec_log_agent_20261212_c.txt` (`01DB5DD4…ABD8`) + sidecar `.sha256`; commit `a737ad4`; `catatan/review_2026-12-12_fase3_r2.md`; `CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md` |
| K-02b | **Opsi B — hold-out H0 (default) vs H1 (tuned).** Belum dijalankan; butuh rule hasil E0b dan ronde baru dengan skrip/kadens/lingkungan identik. Data r2 **bukan** H0 | Peneliti | OPEN | `PROJECT_CANON.md` §4.4/§6; `catatan/review_2026-12-12_fase3_r2.md` Q8 |
| K-03 | Alert per `agent.name` pada rentang evaluasi ("63 dari target" kurang akurat; 3 adalah rule 502 dari manager) | Teknis | OPEN | - |
| K-04 | Jumlah `IPT-SCAN-IN` per jendela iterasi (dugaan: iterasi 1 sekitar 120, lainnya sekitar 12-13) | Teknis | OPEN | - |
| K-05 | Sumber rule 5715 di jendela BENIGN (skrip tidak punya login sukses yang disengaja) | Teknis | OPEN | - |
| K-06 | Selisih +7.690 (gladi bersih) vs run resmi; tanggal gladi bersih (24 Nov) vs rotasi audit 26 Nov 00:17-00:21. **Tambahan 3 Des:** 75.012 dari 81.267 record "pre" berasal dari 00:17–00:21 (±4,5 menit); laju yang sah untuk argumen = **6.255/±16 jam**, bukan 81.267 | Teknis | OPEN (kemungkinan terjawab oleh K-01) | - |
| K-07 | Kalibrasi rule kompensasi T1110: `if_sid 5760` frequency 5/timeframe 30 **tidak punya margin** (iterasi 2 dan 7 hanya 4 alert 5760; lolos hanya lewat carryover 5 dtk). Pertimbangkan frequency 3-4/timeframe 30, uji batas (off-by-one) di logtest, dan uji varian serangan lebih lambat | Teknis + Reviewer | OPEN | - |
| K-08 | Keputusan `ignore=60` pada 100211 (per-episode vs per-iterasi) | Peneliti + Teknis | OPEN | - |
| K-09 | Isi cadangan `/var/log/audit` mencakup 26 Nov 17:17-17:21 (log aktif kini mulai 29 Nov 18:20; data 26 Nov ada di file rotasi) | Teknis | OPEN | - |
| K-10 | Revisi `penguncian_baseline.md`, jurnal, draf Bab IV (status per baris, redaksi, **10 keterbatasan**) | Pembimbing | OPEN | - |
| K-11 | **Dipecah 3 Des 2026** menjadi **K-11a** (perilaku terukur, `CLOSED`) dan **K-11b** (penyebab/kronologi, `OPEN`), atas usul `catatan/review_2026-12-03_k01_k11.md` §5.2. Mekanisme penyebab celah 26 Nov tetap **tidak diketahui**. H-A (reboot) **tidak didukung** | Teknis | OPEN | `catatan/review_2026-12-03_k01_k11.md` §5.2 |
| K-11a | **Perilaku terukur:** `restart systemd-journald` pada VM ini menetapkan `audit_enabled=0` — uji bersih 3 Des 19:23 (`serial 2497`), n **bersih = 1**; prediksi *self-attested* (ditulis di berkas yang sama dengan hasilnya). Dua kejadian lain bertanda tangan sama terjadi saat *freeze*, bukan replikasi independen. **Tidak** menyatakan sebab | Teknis | CLOSED | `bukti/K-01_uji_restart_journald_2026-12-03.txt`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt:59,63,130`; `catatan/review_2026-12-03_k01_k11.md` §5.2 |
| K-11b | **Penyebab & kronologi celah 26 Nov.** *Pembaruan 9 Des 2026 (dinilai Reviewer, `catatan/review_2026-12-09_k11b.md`):* **F-3 "apa" terjawab** — `20224`–`20227` semuanya `AVC` AppArmor `snap-confine`, tanpa `CONFIG_CHANGE`, pada empat waktu berbeda (05:58:34 / 06:18:00 / 09:50:04 / 16:20:31); **F-2 tetap terbuka** — grep `audit_enabled` seluruh berkas celah hanya 2 baris, tak satu pun `old=0` (yang `old=1` itu 29 Nov 15:19:13, bagian startup auditd). **Tambahan 12 Des 2026:** 03:18:56 empat `ANOM_ABEND` (80711 level 10, termasuk `systemd-journald`) disertai `CONFIG_CHANGE op=set audit_enabled=0 old=1` (80705 level 3); sesudahnya `AVC` masih muncul 04:12–05:02. Polanya **sama** dengan 26 Nov, yang juga memuat `AVC` `20224`–`20227` saat `enabled 0`. Maka yang hilang adalah **keheningan EXECVE/SYSCALL**, bukan keheningan semua tipe record. **Belum dijawab:** mengapa AVC lolos saat `enabled 0`; mengapa tidak ada record `0→1`. **Dilarang** ditulis sebagai penyebab di dokumen mana pun sampai `CLOSED` | Teknis | OPEN | `bukti/K-01_k11b_2026-12-03.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt:130-146`; `bukti/K-01_kontemporer_26nov_2334.png`; `catatan/review_2026-12-03_k01_k11.md` F-2/F-3; `catatan/review_2026-12-09_k11b.md`; `catatan/review_2026-12-12_fase3_r2.md` §9.1; `CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md` §4.2 |
| C-01 | Rantai bukti tautan 3 dan 4 (`wazuh-logtest`: kernel -> 4100 lvl 0; auditd -> 80700 lvl 0) | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3 |
| C-02 | `srcip` T1110 = 127.0.0.1; ambang 5551/5763; 5503 = 18x karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3; `data/alerts.json`; `data/hasil_default_resmi/classification_audit.csv` |

---

## Riwayat status K-01

### 3 Desember 2026 (sesudah review) — `CLOSED` kembali, untuk **klaim pengukuran** saja

Ditutup atas **usulan** `catatan/review_2026-12-03_k01_k11.md` §5.1 (usul `CLOSED` bersyarat, tujuh butir redaksi). Ketujuh syarat dikerjakan **sebelum** status ditulis: (1) kolom Item ditulis ulang sebagai klaim ukur dengan jendela sebagai subset; (2) kata "celah" untuk 16:20:31–23:34 diganti "jendela pengamatan" di dokumen yang saya pegang; (3) ERRATA P1 di `CATATAN_EKSEKUSI_K01.md` §0/§3.1; (4) P4 tetap `TIDAK DIUKUR`; (5) dua angka jendela run dijelaskan (`markers.txt` 17:20:39; skrip 17:20:42 = +3 dtk); (6) tidak ada klaim sebab di baris ini; (7) catatan Reviewer masuk kolom Bukti.

**Yang ditutup:** hanya **pengukuran** — nol record pada `1795681232–1795707239`, dan jendela run T1059.004 sebagai subset-nya. **Yang tidak ditutup:** kesinambungan `enabled 0` dan seluruh kronologi 26 Nov → **K-11b**.

### 3 Desember 2026 (sebelum review) — status `CLOSED` **dicabut**, kembali `DUGAAN-KUAT`

Dicabut atas keputusan Peneliti, **bukan** karena bukti gugur. Alasannya: data 3 Des 2026 mengubah **dasar interpretasi** klaim — titik mati 26 Nov ternyata `05:58:33` (`serial 20223`), bukan `16:20:31`; lihat `PRAREGISTRASI_K01.md` §11. Klaim perlu dinilai ulang oleh Reviewer sebelum status final. → **Sudah dinilai:** `catatan/review_2026-12-03_k01_k11.md`; hasilnya di entri di atas.

**Catatan kejujuran (jangan dihapus):** usulan penutupan **ada** — `catatan/review_2026-12-01_k01_data.md` §6 "Usulan penutupan bersyarat", dan Peneliti saat itu memerintahkan status `CLOSED` setelah syarat 1–5 dipenuhi (commit `755e3c9`). Entri ini tidak menghapus jejak itu; ia mencatat bahwa keputusan 1 Des ditinjau ulang pada 3 Des.

**Yang tetap berlaku:** angka K-01 **tidak gugur** — klaim "nol record pada `1795681232–1795707239`" adalah **subset** dari celah sebenarnya. Yang belum final adalah **status item**, bukan angkanya.

**Yang berubah:** klaim bahwa jendela itu adalah "celah" **tidak lagi dipakai**; celah sebenarnya `05:58:33 → 23:35:07`. → **Koreksi 9 Des 2026:** kalimat "celah … 05:58:33 → 23:35:07" menyiratkan kekosongan total; **salah**. Di dalamnya ada 4 `AVC` AppArmor (`20224`–`20227`, pada 05:58:34 / 06:18:00 / 09:50:04 / 16:20:31). Yang berhenti adalah **EXECVE/syscall**. Lihat `LEDGER.md` K-11b dan `catatan/review_2026-12-09_k11b.md`.

### 1 Desember 2026 — `CLOSED` (kemudian dicabut pada 3 Des)

Ditutup atas **usulan** `catatan/review_2026-12-01_k01_data.md` §6, setelah Reviewer **menolak** penutupan dengan redaksi lama. Dua jalur baris 5 terpenuhi: (i) empat berkas `bukti/K-01_*_2026-12-01.txt` berisi keluaran mentah; (ii) catatan Reviewer yang menyarankan penutupan bersyarat.

**Yang ditutup:** klaim **pengukuran** — tidak ada `type=EXECVE` (dan tidak ada record audit tipe apa pun) pada `1795681232–1795707239` (= 16:20:32–23:33:59), sehingga jendela run T1059.004 17:17:25–17:20:42 juga nol EXECVE.

**Yang TIDAK ditutup dan tidak boleh diklaim:**

1. `enabled 0` sepanjang celah — **tidak ada** `auditctl -s` bertanggal 26 Nov di bukti mana pun. Hanya teramati `enabled 0` pada satu titik (23:34, screenshot `BUKTI-KONTEMPORER`). Status: `[VERIFIKASI]` → **K-11**.
2. Penyebab (H-A…H-F, *clock step*) → **K-11**.
3. P1/P2/P4 sebagai predikat pra-registrasi → **`TIDAK DIUKUR` / di luar cakupan A-5**.
4. Durasi absolut "7 jam" — rentan *clock step*; hanya durasi **ber-epoch** yang didukung.

**Konsekuensi yang sah:** FN 10/10 pada T1059.004 **tidak dapat dibaca** sebagai celah cakupan ruleset yang **teramati**; celah cakupan tetap **laten** (`wazuh-logtest` → 80700 level 0, C-01). Baris matriks T1059.004 tetap `TERCEMAR-TELEMETRI`; pemulihan baseline adalah keputusan **K-02**.
