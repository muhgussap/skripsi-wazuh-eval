# LEDGER.md: Ledger Item Penelitian

Diperbarui **Pembimbing** setelah Teknis memverifikasi dengan keluaran mentah dan Reviewer **mengusulkan penutupan** di `catatan/review_*.md`. Status: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`. Tanggal acuan awal: 30 November 2026.

**Aturan penutupan:** status `CLOSED` hanya sah jika kolom `Bukti` berisi **(a)** jalur `bukti/...` dengan keluaran mentah dan **(b)** jalur `catatan/review_...` yang menyarankan penutupan. Pengecualian historis: C-01 dan C-02 sudah `CLOSED` sebelum aturan ini berlaku; bukti aslinya tercatat di `PROJECT_CANON.md` Bagian 3. Aturan dua jalur berlaku untuk penutupan berikutnya.

| ID | Item | Pemilik | Status | Bukti |
|---|---|---|---|---|
| K-01 | **Klaim yang diajukan (belum final):** nol record EXECVE pada `16:20:32–23:33:59` dan pada jendela run T1059.004 `17:17:25–17:20:42` (26 Nov 2026) — turunan dari nol record audit **tipe apa pun** di jendela yang sama; EXECVE pertama sesudah celah `23:35:07`. **Batas A-5 (wajib dikutip di Bab IV):** keluaran pra-registrasi hanya sah untuk pertanyaan "ada/tidaknya record", **bukan** untuk menilai P1/P2/P4 dan **bukan** untuk menetapkan penyebab; **P4 = `TIDAK DIUKUR`**. **Tidak** membuktikan `enabled 0` sepanjang celah — itu K-11. **Status `CLOSED` (1 Des) dicabut 3 Des 2026** — lihat "Riwayat status K-01" | Teknis | DUGAAN-KUAT | `bukti/K-01_2026-12-01.txt`; `bukti/K-01_tambahan_2026-12-01.txt`; `bukti/K-01_diagnostik_2026-12-01.txt`; `bukti/K-01_journal_boot-2_2026-12-01.txt`; `bukti/K-01_pengamatan2b_2026-12-03.txt`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `bukti/K-01_uji_restart_journald_2026-12-03.txt`; `catatan/review_2026-12-01_k01_data.md` |
| K-02 | Keputusan baseline T1059.004 (A/B) — **diputuskan A+B (1 Des 2026):** ulang Fase 3 pada ruleset default dengan protokol v3 (deviasi protokol, baris 26 Nov tetap `TIDAK TERUKUR/TERCEMAR`), lalu H0 vs H1. **Eksekusi DITUNDA (3 Des 2026)** sampai (a) mitigasi journald ditetapkan dan identik untuk semua ronde, (b) `auditctl -s` dipulihkan ke `enabled 1` pasca uji 3 Des, (c) manifest ART Fase 3 dibekukan. Skrip v3.1 sudah ada (`8061705f…690e7`), belum dijalankan di VM | Peneliti | OPEN | `PROJECT_CANON.md` §4.4; `skrip/ronde_v3.sh`; `skrip/uji_ronde_v3.sh` (35/35); `CATATAN_EKSEKUSI_K01.md` §7 |
| K-03 | Alert per `agent.name` pada rentang evaluasi ("63 dari target" kurang akurat; 3 adalah rule 502 dari manager) | Teknis | OPEN | - |
| K-04 | Jumlah `IPT-SCAN-IN` per jendela iterasi (dugaan: iterasi 1 sekitar 120, lainnya sekitar 12-13) | Teknis | OPEN | - |
| K-05 | Sumber rule 5715 di jendela BENIGN (skrip tidak punya login sukses yang disengaja) | Teknis | OPEN | - |
| K-06 | Selisih +7.690 (gladi bersih) vs run resmi; tanggal gladi bersih (24 Nov) vs rotasi audit 26 Nov 00:17-00:21 | Teknis | OPEN (kemungkinan terjawab oleh K-01) | - |
| K-07 | Kalibrasi rule kompensasi T1110: `if_sid 5760` frequency 5/timeframe 30 **tidak punya margin** (iterasi 2 dan 7 hanya 4 alert 5760; lolos hanya lewat carryover 5 dtk). Pertimbangkan frequency 3-4/timeframe 30, uji batas (off-by-one) di logtest, dan uji varian serangan lebih lambat | Teknis + Reviewer | OPEN | - |
| K-08 | Keputusan `ignore=60` pada 100211 (per-episode vs per-iterasi) | Peneliti + Teknis | OPEN | - |
| K-09 | Isi cadangan `/var/log/audit` mencakup 26 Nov 17:17-17:21 (log aktif kini mulai 29 Nov 18:20; data 26 Nov ada di file rotasi) | Teknis | OPEN | - |
| K-10 | Revisi `penguncian_baseline.md`, jurnal, draf Bab IV (status per baris, redaksi, **10 keterbatasan**) | Pembimbing | OPEN | - |
| K-11 | **Mekanisme penyebab celah auditd 26 Nov.** *Pembaruan 3 Des 2026 (bukti mentah, belum dinilai Reviewer):* titik mati **05:58:33.124** (`CONFIG_CHANGE op=set audit_enabled=0 old=1`, `serial 20223`) bertepatan dengan **`systemd-journald` SIGABRT oleh watchdog** lalu restart; uji terkontrol 3 Des mereproduksi `1→0` (`serial 2497`); tiga kejadian bertanda tangan sama. **Belum `CLOSED`**: alasan internal journald dan mekanisme kernel belum dijelaskan; H-A (reboot) tetap **tidak didukung**. Dilarang ditulis sebagai penyebab di dokumen mana pun sampai `CLOSED` | Teknis | OPEN | `bukti/K-01_pengamatan2b_2026-12-03.txt:59,130`; `bukti/K-01_journal_26nov_0558_2026-12-03.txt`; `bukti/K-01_uji_restart_journald_2026-12-03.txt`; `PRAREGISTRASI_K01.md` §11 |
| C-01 | Rantai bukti tautan 3 dan 4 (`wazuh-logtest`: kernel -> 4100 lvl 0; auditd -> 80700 lvl 0) | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3 |
| C-02 | `srcip` T1110 = 127.0.0.1; ambang 5551/5763; 5503 = 18x karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post | - | CLOSED | Historis: `PROJECT_CANON.md` Bagian 3; `data/alerts.json`; `data/hasil_default_resmi/classification_audit.csv` |

---

## Riwayat status K-01

### 3 Desember 2026 — status `CLOSED` **dicabut**, kembali `DUGAAN-KUAT`

Dicabut atas keputusan Peneliti, **bukan** karena bukti gugur. Alasannya: data 3 Des 2026 mengubah **dasar interpretasi** klaim — titik mati 26 Nov ternyata `05:58:33` (`serial 20223`), bukan `16:20:31`; lihat `PRAREGISTRASI_K01.md` §11. Klaim perlu dinilai ulang oleh Reviewer sebelum status final.

**Catatan kejujuran (jangan dihapus):** usulan penutupan **ada** — `catatan/review_2026-12-01_k01_data.md` §6 "Usulan penutupan bersyarat", dan Peneliti saat itu memerintahkan status `CLOSED` setelah syarat 1–5 dipenuhi (commit `755e3c9`). Entri ini tidak menghapus jejak itu; ia mencatat bahwa keputusan 1 Des ditinjau ulang pada 3 Des.

**Yang tetap berlaku:** angka K-01 **tidak gugur** — klaim "nol record pada `1795681232–1795707239`" adalah **subset** dari celah sebenarnya. Yang belum final adalah **status item**, bukan angkanya.

**Yang berubah:** klaim bahwa jendela itu adalah "celah" **tidak lagi dipakai**; celah sebenarnya `05:58:33 → 23:35:07`.

### 1 Desember 2026 — `CLOSED` (kemudian dicabut pada 3 Des)

Ditutup atas **usulan** `catatan/review_2026-12-01_k01_data.md` §6, setelah Reviewer **menolak** penutupan dengan redaksi lama. Dua jalur baris 5 terpenuhi: (i) empat berkas `bukti/K-01_*_2026-12-01.txt` berisi keluaran mentah; (ii) catatan Reviewer yang menyarankan penutupan bersyarat.

**Yang ditutup:** klaim **pengukuran** — tidak ada `type=EXECVE` (dan tidak ada record audit tipe apa pun) pada `1795681232–1795707239` (= 16:20:32–23:33:59), sehingga jendela run T1059.004 17:17:25–17:20:42 juga nol EXECVE.

**Yang TIDAK ditutup dan tidak boleh diklaim:**

1. `enabled 0` sepanjang celah — **tidak ada** `auditctl -s` bertanggal 26 Nov di bukti mana pun. Hanya teramati `enabled 0` pada satu titik (23:34, screenshot `BUKTI-KONTEMPORER`). Status: `[VERIFIKASI]` → **K-11**.
2. Penyebab (H-A…H-F, *clock step*) → **K-11**.
3. P1/P2/P4 sebagai predikat pra-registrasi → **`TIDAK DIUKUR` / di luar cakupan A-5**.
4. Durasi absolut "7 jam" — rentan *clock step*; hanya durasi **ber-epoch** yang didukung.

**Konsekuensi yang sah:** FN 10/10 pada T1059.004 **tidak dapat dibaca** sebagai celah cakupan ruleset yang **teramati**; celah cakupan tetap **laten** (`wazuh-logtest` → 80700 level 0, C-01). Baris matriks T1059.004 tetap `TERCEMAR-TELEMETRI`; pemulihan baseline adalah keputusan **K-02**.
