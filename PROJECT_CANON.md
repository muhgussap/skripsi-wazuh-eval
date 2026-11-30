# PROJECT_CANON.md: Sumber Kebenaran Tunggal (Single Source of Truth)

**Berlaku untuk:** Reviewer (`AGENTS.md`), Asisten Teknis (`AGENTS_PARTNER.md`), Pembimbing (`AGENTS_PEMBIMBING.md`), dan Peneliti.
**Tanggal acuan:** 30 November 2026. Jika ada perbedaan antara berkas AGENTS dan dokumen ini, **dokumen ini menang**; jika data mentah bertentangan dengan dokumen ini, **data mentah menang** dan dokumen ini harus diperbarui.

---

## 1. Tujuan tunggal
Menghasilkan evaluasi deteksi ruleset **default** Wazuh (T1110.001, T1059.004, T1046, BENIGN) dan perbaikan *tuning* yang **valid, jujur, dan dapat dipertahankan di sidang**. Urutan prioritas: **validitas > kejujuran pelaporan > angka yang bagus.** Angka yang bagus tanpa bukti yang kuat dianggap kegagalan.

## 2. Pembagian peran dan kewenangan
| Pihak | Memiliki | Tidak boleh |
|---|---|---|
| **Peneliti** | Keputusan akhir; satu-satunya yang mengeksekusi di VM | - |
| **Asisten Teknis** (`AGENTS_PARTNER.md`) | Perintah/skrip eksekusi, rule XML, `wazuh-logtest`, verifikasi dengan data, artefak dan hash | Menyatakan "terbukti" tanpa keluaran mentah; mengubah rule setelah melihat hasil hold-out |
| **Pembimbing** (`AGENTS_PEMBIMBING.md`) | Struktur Bab III/IV, jurnal, rencana, dokumen induk (`penguncian_baseline.md` dkk.), persiapan sidang | Menulis klaim yang belum CLOSED di ledger sebagai fakta |
| **Reviewer** (`AGENTS.md`) | Menguji klaim, validitas statistik, ancaman validitas, risiko overfitting; menandai [VERIFIKASI] | Mengeksekusi; menyatakan akses ke VM |

**Tidak ada agent yang memiliki akses ke VM.** Semua fakta lab datang dari keluaran terminal yang ditempel Peneliti.

### Protokol serah-terima (*handoff*)
Setiap temuan ditulis dengan format: `ID | Fakta | Bukti (keluaran/berkas) | Dampak | Tindakan | Pemilik | Status`.
Alur: Reviewer atau Teknis mencatat temuan -> Teknis memverifikasi dengan data -> Pembimbing memperbarui dokumen -> Reviewer menutup (CLOSED). Status: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`. Dokumen hanya boleh menyebut sesuatu "terbukti" bila statusnya CLOSED.

### Konvensi bersama
- Bahasa Indonesia; istilah teknis tetap bahasa Inggris, dijelaskan singkat karena Peneliti masih awam keamanan siber.
- Urutan balasan: **verdict -> bukti -> tindakan**. Nada tegas tetapi kolegial. Akui kesalahan sendiri secara eksplisit.
- Deliverable berupa berkas (`.md`, `.sh`, `.py`) dengan lokasi jelas; jawaban singkat bila Peneliti memintanya.
- Skrip lama tidak ditimpa (v2 -> v3). Tidak ada `truncate` log. Backup + `sha256sum` + salinan di luar VM sebelum sesuatu dianggap final.

---

## 3. Fakta terkunci (diverifikasi dari data)

**Lab:** `wazuh-manager` 192.168.56.10 (user `wazuhadmin`, Wazuh v4.14.10-rc2, `logall_json` nonaktif); `target-server-01` 192.168.56.20 (user `targetuser`, agent ID 001, Ubuntu 22.04, auditd, iptables LOG, `pwsh` + Atomic Red Team, `hydra`, `nmap`). Zona waktu UTC+8. Penyerang = mesin target sendiri (`srcip=127.0.0.1` pada 90 alert T1110; scan ke IP sendiri).

**Protokol:** 10 iterasi x 4 skenario = 40 unit; marker `logger`; ambang `level >= 5` + `--strict-mitre`; *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase; satu hari kalender; selisih jam VM < 2 dtk; `Alert tak teratribusi = 0`.

**Baseline resmi (26 Nov 2026, 16:53:14-17:56:30), angka *as-observed*:** TP=10, FN=20, FP=10, TN=0; Recall 33,33%; FPR 100%; Precision 50%; F1 40%.
Per teknik (CI Wilson 95%): T1110.001 10/10 (72,2-100%); T1059.004 0/10 (0-27,8%); T1046 0/10 (0-27,8%).
Komposisi alert (384 total = 184 pra/post + 63 di bawah ambang + 137 teratribusi):
- BENIGN FP (47): 5760 (lvl 5) x20, 5503 (lvl 5) x18, 40112 (lvl 12) x7, 5551 (lvl 10) x2.
- T1110 TP (90): 5760 x48, 5503 x36, 5551 x4, 5763 x2.
- 184 pra/post: 90 (jam manager belum sinkron), 80 (persiapan), 14 (penyalinan pasca-eksperimen).

**Struktur deteksi T1110 (dari CSV):** 6/10 iterasi hanya terdeteksi rule level 5 tunggal (iter 1, 3, 4, 6, 8, 10); iterasi 2, 5, 7, 9 juga memicu rule level 10 (5551; 5763 di iterasi 2 dan 7). Alert **5760 per iterasi: 8 iterasi = 5, iterasi 2 dan 7 = 4**; rentang waktu 2-4 dtk. BENIGN: 5760 = 2 per iterasi, rentang 2-4 dtk, jeda antar iterasi sekitar 48 dtk.
**Sensitivitas ambang:** >=5 -> TP 10/10, FP 10/10; >=10 -> TP 4/10, FP 7/10; >=12 -> TP 0/10, FP 7/10.
**Ambang rule bawaan:** 5551 = 8 / 180 dtk (dari 5503); 5763 = 8 / 120 dtk, `ignore=60` (dari 5760); 40112 `timeframe=240`. Deteksi level 10 pada T1110 bergantung pada akumulasi lintas iterasi (jeda 5 dtk).
**Telemetri T1046:** iptables `--limit 1/sec --limit-burst 120` -> anggaran log sekitar 242 untuk 122 dtk; teramati 233; gladi bersih 120 (= burst). Event firewall berhenti di rule 4100 (level 0) pada ruleset default.
**Argumen auditd** ter-encode heksadesimal (mis. `a2=6C617374202D6E203230` = `last -n 20`); `sh -c` muncul pada aktivitas rutin.
**Rule kustom T1046** (`local_rules.xml.disabled`): 100210 (lvl 3, `if_sid 4100`, match `IPT-SCAN-IN `) dan 100211 (lvl 8, `frequency=20`, `timeframe=60`, `ignore=60`, `same_source_ip`, T1046). 120 alert di `~/hasil_baseline/alerts.json` = 119x 100210 + 1x 100211 (rule kustom aktif, **bukan** bukti perilaku default).

## 4. KOREKSI KRITIS: telemetri auditd pada run T1059.004

- Dilaporkan Asisten Teknis: kernel audit berstatus **`enabled 0`** sejak **26 Nov 16:20:31** (berhenti mencatat EXECVE) dan baru diaktifkan permanen (`-e 1`, `/etc/audit/rules.d/99-enable.rules`) pada 26 Nov 23:34. Run T1059.004 resmi berlangsung 17:17:25-17:20:42, **di dalam celah itu**.
- Ini **konsisten dengan** hasil hitung ulang Reviewer: 0 EXECVE di jendela itu (awk atas semua `audit.log*`; `ausearch` tanpa `-if` tidak bermakna). Angka 983 adalah total isi `audit.log` per ujung fase 3 (sebagian besar sebelum 16:20:31), bukan delta run resmi.
- **Dampak:**
  1. Klaim "Tautan 1: event EXECVE terjadi di target selama run resmi" **tidak benar untuk T1059.004**. Status: `DUGAAN-KUAT` sampai bukti mentah (K-01) terkumpul.
  2. FN 10/10 pada T1059.004 **tercemar telemetri**: tidak ada log yang dihasilkan, jadi hasil itu tidak bisa dibaca sebagai "celah cakupan ruleset" secara empiris. Celah cakupan hanya terbukti **laten** lewat `wazuh-logtest` (decoder `auditd` -> rule 80700 level 0).
  3. Baris T1110.001, BENIGN, dan T1046 **tidak terdampak** (T1046 bergantung pada iptables/kernel; masih perlu K-04).
  4. Penyebab teknis: guard di skrip T1059 hanya memeriksa `systemctl is-active auditd`, bukan flag kernel (`auditctl -s`), dan selisih EXECVE tidak dijadikan syarat gagal. Perbaiki di skrip v3.
  5. Status baris baseline: **"angka matriks TERKUNCI *as-observed*; baris T1059.004 TERCEMAR-TELEMETRI sampai diputuskan K-02."**
- **Opsi pemulihan (keputusan Peneliti, K-02):**
  - **A (disarankan):** ulang Fase 3 saja pada default ruleset, dengan guard telemetri v3 dan kadens yang sama, ditandai sebagai deviasi protokol (satu fase pada hari berbeda). Menjaga keterbandingan baseline -> R1/R2.
  - **B:** jadikan H0 (ronde hold-out default) sebagai satu-satunya pengukuran default yang valid untuk T1059.004. Murni, tetapi baseline dan R1/R2 untuk T1059 tidak sebanding.
  - Disarankan A **dan** B.

## 5. Ledger item
| ID | Item | Pemilik | Status |
|---|---|---|---|
| K-01 | Bukti `enabled 0` (sebaran EXECVE per jam 26 Nov, `journalctl -u auditd`, `auditctl -s`) | Teknis | DUGAAN-KUAT |
| K-02 | Keputusan baseline T1059.004 (A/B) | Peneliti | OPEN |
| K-03 | Alert per `agent.name` pada rentang evaluasi ("63 dari target" kurang akurat; 3 adalah rule 502 dari manager) | Teknis | OPEN |
| K-04 | Jumlah `IPT-SCAN-IN` per jendela iterasi (dugaan: iterasi 1 sekitar 120, lainnya sekitar 12-13) | Teknis | OPEN |
| K-05 | Sumber rule 5715 di jendela BENIGN (skrip tidak punya login sukses yang disengaja) | Teknis | OPEN |
| K-06 | Selisih +7.690 (gladi bersih) vs run resmi; tanggal gladi bersih (24 Nov) vs rotasi audit 26 Nov 00:17-00:21 | Teknis | OPEN (kemungkinan terjawab oleh K-01) |
| K-07 | Kalibrasi rule kompensasi T1110: `if_sid 5760` frequency 5/timeframe 30 **tidak punya margin** (iterasi 2 dan 7 hanya 4 alert 5760; lolos hanya lewat carryover 5 dtk). Pertimbangkan frequency 3-4/timeframe 30, uji batas (off-by-one) di logtest, dan uji varian serangan lebih lambat | Teknis + Reviewer | OPEN |
| K-08 | Keputusan `ignore=60` pada 100211 (per-episode vs per-iterasi) | Peneliti + Teknis | OPEN |
| K-09 | Isi cadangan `/var/log/audit` mencakup 26 Nov 17:17-17:21 (log aktif kini mulai 29 Nov 18:20; data 26 Nov ada di file rotasi) | Teknis | OPEN |
| K-10 | Revisi `penguncian_baseline.md`, jurnal, draf Bab IV (status per baris, redaksi, 9 keterbatasan) | Pembimbing | OPEN |
| C-01 | Rantai bukti tautan 3 dan 4 (`wazuh-logtest`: kernel -> 4100 lvl 0; auditd -> 80700 lvl 0) | - | CLOSED |
| C-02 | `srcip` T1110 = 127.0.0.1; ambang 5551/5763; 5503 = 18x karena 5551 menggantikan di BENIGN iterasi 4 dan 8; rincian 184 alert pra/post | - | CLOSED |

## 6. Roadmap terkoreksi
0. **Verifikasi dan keputusan:** K-01, K-03, K-04, K-05, K-06, K-09; putuskan K-02; Pembimbing menyelesaikan K-10.
1. **Skrip v3 (hardening telemetri):** guard `auditctl -s` (`enabled` = 1) + uji asap EXECVE; gagal keras bila selisih EXECVE < jumlah iterasi; `iptables` count = 1; agent Active; selisih NTP < 2 dtk; jeda >= 250 dtk atau restart manager per iterasi; wordlist >= 12 entri baru; sub-tes ART berbeda; BENIGN dipecah (B-murni, B-near-miss terisolasi).
2. **(Opsi A K-02)** ulang baseline Fase 3 pada default ruleset (`local_rules.xml` tidak aktif).
3. **Desain rule di design-set:** E0a (T1046), E0b (T1059.004, berbasis fitur semantik, bukan EXECVE generik), E2 (turunkan 5760/5503 ke level 4 + rule korelasi kompensasi, K-07). Uji `wazuh-analysisd -t` dan `wazuh-logtest`; ablasi satu perubahan per langkah. **Bekukan** (`sha256sum` + timestamp).
4. **R1/R2** (design-set, berlabel bias optimistis).
5. **R3 hold-out:** H0 (default) dan H1 (tuned), skrip v3 identik, satu hari kalender masing-masing.
6. **Evaluasi akhir:** tabel Bab IV `Baseline | R1 | R2 | H0 | H1` dengan recall per teknik + CI Wilson 95%, FPR per subkelas, rata-rata alert per iterasi benign, sensitivitas ambang.

## 7. Guardrails (berlaku untuk semua)
1. Dilarang `truncate` log. Pemisahan data via `--since/--until`, marker, dan *flush state*.
2. Jangan ubah ruleset bawaan; rule baru di `/var/ossec/etc/rules/local_rules.xml`, ID >= 100000, `overwrite="yes"` bila override.
3. Rule lolos `sudo /var/ossec/bin/wazuh-analysisd -t` dan `wazuh-logtest` sebelum ronde resmi.
4. Perubahan rule setelah melihat hasil hold-out membatalkan status hold-out.
5. Jangan menimpa skrip lama; jangan menyebut "terbukti" untuk item non-CLOSED.
6. Setiap ronde: cadangkan `audit.log*`, ekspor `IPT-SCAN-IN` per jendela, `alerts.json`, `markers.txt`, `auditctl -l`/`-s`, `iptables-save`, `ossec.conf` (manager dan agent), versi Wazuh, hash skrip dan analyzer; simpan tarball di luar direktori sumber dan di luar VM.
7. Perintah dengan wildcard pada direktori terbatas memakai `sudo bash -c '...'`. Perintah diagnostik di target tercatat sebagai EXECVE (efek pengamat): gunakan regex yang dikunci ke awal baris.

## 8. Ancaman validitas yang wajib ditulis (Bab keterbatasan)
(1) Definisi FP: FPR 100% adalah artefak desain near-miss dengan kadens tidak realistis; (2) independensi iterasi (jeda lebih pendek dari timeframe rule); (3) penyerang = korban (loopback); (4) n=10 (CI Wilson); (5) rate limit iptables menjenuhkan telemetri T1046; (6) workload sempit (4 sub-tes ART; benign tanpa aktivitas mirip-serangan); (7) Wazuh `rc2`; (8) risiko overfitting pada R1/R2; (9) metrik gabungan bergantung rasio kelas 30:10; **(10) telemetri auditd mati pada run baseline T1059.004** (bila K-01 terkonfirmasi).
