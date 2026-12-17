# PROJECT_CANON.md: Sumber Kebenaran Tunggal (Single Source of Truth)

**Berlaku untuk:** Reviewer (`AGENTS_REVIEWER.md`), Asisten Teknis (`AGENTS_PARTNER.md`), Pembimbing (`AGENTS_PEMBIMBING.md`), dan Peneliti.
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
| **Reviewer** (`AGENTS_REVIEWER.md`) | Menguji klaim, validitas statistik, ancaman validitas, risiko overfitting; menandai [VERIFIKASI] | Mengeksekusi; menyatakan akses ke VM |

**Tidak ada agent yang memiliki akses ke VM.** Semua fakta lab datang dari keluaran terminal yang ditempel Peneliti.

### Protokol serah-terima (*handoff*)
Setiap temuan ditulis dengan format: `ID | Fakta | Bukti (keluaran/berkas) | Dampak | Tindakan | Pemilik | Status`.
Alur: Reviewer atau Teknis mencatat temuan -> Teknis memverifikasi dengan data -> Pembimbing memperbarui dokumen -> Reviewer **mengusulkan penutupan** di `catatan/review_*.md` -> **Pembimbing** menulis `CLOSED` di `LEDGER.md`. Status: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`. Dokumen hanya boleh menyebut sesuatu "terbukti" bila statusnya CLOSED.

### Konvensi bersama
- Bahasa Indonesia; istilah teknis tetap bahasa Inggris, dijelaskan singkat karena Peneliti masih awam keamanan siber.
- Urutan balasan: **verdict -> bukti -> tindakan**. Nada tegas tetapi kolegial. Akui kesalahan sendiri secara eksplisit.
- Deliverable berupa berkas (`.md`, `.sh`, `.py`) dengan lokasi jelas; jawaban singkat bila Peneliti memintanya.
- Skrip lama tidak ditimpa (v2 -> v3). Tidak ada `truncate` log. Backup + `sha256sum` + salinan di luar VM sebelum sesuatu dianggap final.

---

## 3. Fakta terkunci (diverifikasi dari data)

**Lab:** `wazuh-manager` 192.168.56.10 (user `wazuhadmin`, Wazuh v4.14.10-rc2, `logall_json` nonaktif; **pembaruan bertanggal 17 Des 2026** (label "14 Des" pada entri sebelumnya keliru): versi manager yang terukur adalah **`v4.14.11` (`rc2`)** menurut `bukti/cek_manager_etc_20261212.txt` — angka lama `v4.14.10-rc2` **dipertahankan** sebagai catatan, tidak ditimpa; **`logall_json` nonaktif** berlaku untuk **baseline 26 Nov**; untuk H0+H1 diaktifkan sesuai amandemen §4.4 bertanggal 17 Des 2026); `target-server-01` 192.168.56.20 (user `targetuser`, agent ID 001, Ubuntu 22.04, auditd, iptables LOG, `pwsh` + Atomic Red Team, `hydra`, `nmap`). Zona waktu UTC+8. Penyerang = mesin target sendiri (`srcip=127.0.0.1` pada 90 alert T1110; scan ke IP sendiri).

**Protokol:** 10 iterasi x 4 skenario = 40 unit; marker `logger`; ambang `level >= 5` + `--strict-mitre`; *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase; satu hari kalender; selisih jam VM < 2 dtk; `Alert tak teratribusi = 0`.

**Baseline resmi (26 Nov 2026, 16:53:14-17:56:30), angka *as-observed*:** TP=10, FN=20, FP=10, TN=0; Recall 33,33%; FPR 100%; Precision 50%; F1 40%.
Per teknik (CI Wilson 95%): T1110.001 10/10 (72,2-100%); T1059.004 0/10 (0-27,8%) — **TERCEMAR-TELEMETRI**, lihat Bagian 4; T1046 0/10 (0-27,8%).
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

**Status bagian ini:** **K-01 `CLOSED` (1 Des 2026)** — hanya untuk klaim **PENGUKURAN**. Mekanisme penyebab = **K-11 (`OPEN`)**. Jangan menulis keduanya seolah satu item.

### 4.1 Yang terukur (K-01, `CLOSED`)

- **Nol record audit tipe apa pun** pada epoch `1795681232`–`1795707239` (= 26 Nov **16:20:32–23:33:59**). Tepat satu record di jendela inklusif `[16:20:31, 23:34:00]`, yaitu `type=AVC msg=audit(1795681231.802:20227)`.
- Run T1059.004 resmi **17:17:25–17:20:42** berada di dalam jendela itu → **nol `type=EXECVE`**.
- EXECVE pertama sesudah celah: **23:35:07** (delta 67 dtk; P3 `LULUS`).
- Total 26 Nov pada berkas yang tersisa: **85.619 record** (dari **164.965** record di 5 berkas; rotasi bersambung tanpa lubang).
- Bukti: `bukti/K-01_2026-12-01.txt`, `_tambahan_`, `_diagnostik_`, `_journal_boot-2_`; `catatan/review_2026-12-01_k01_data.md`.

### 4.2 Yang TIDAK terukur dan dilarang diklaim

1. **`enabled 0` sepanjang celah tidak terbukti.** Tidak ada `auditctl -s` bertanggal 26 Nov di bukti mana pun. Yang teramati hanya `enabled 0` pada **satu titik** (23:34, screenshot `BUKTI-KONTEMPORER` = artefak manusia). Status `[VERIFIKASI]` → **K-11**.
2. **Penyebab** (H-A reboot, H-B restart auditd, H-C `auditctl -e 0`, H-D ruleset tanpa `execve`, H-E `audit=0`, H-F `-D`, *clock step*, **H-G restart `systemd-journald`**) **tidak diketahui** → **K-11b**. H-A **tidak didukung**: `last -x` dan `journalctl --list-boots` menunjukkan boot 25 Nov 23:41 → shutdown 27 Nov 00:21 tanpa boot di dalam celah. **H-G — pasca-data 3 Des:** `CONFIG_CHANGE op=set audit_enabled=0 old=1` pada 05:58:33 **bertepatan dengan** restart journald; yang terukur hanyalah perilaku itu (**K-11a**), **bukan** sebab yang terbukti.
3. **P4 `TIDAK DIUKUR`** (konsekuensi keputusan A-5). Jangan tulis LULUS/GAGAL.
4. **Durasi absolut "7 jam"** rentan *clock step*; hanya durasi **ber-epoch** yang didukung.
5. Kalimat **"penyebabnya `enabled 0`"** dilarang di dokumen mana pun sampai **K-11** `CLOSED`.

### 4.3 Dampak

1. Klaim "Tautan 1: event EXECVE terjadi di target selama run resmi" **tidak benar untuk T1059.004** — kini **terbukti**, bukan dugaan.
2. FN 10/10 pada T1059.004 **tercemar telemetri**: tidak ada log yang dihasilkan, jadi hasil itu tidak bisa dibaca sebagai "celah cakupan ruleset" secara **teramati**. Celah cakupan hanya terbukti **laten** lewat `wazuh-logtest` (decoder `auditd` → rule 80700 level 0, C-01).
3. Tidak ada alert mana pun yang berasal dari decoder `auditd` selain `rule 80730` (level 3, kejadian 16:20:31.802, **diabaikan** — di bawah ambang 5). Klaim **"tidak terdampak" tidak dipakai** untuk T1110.001, BENIGN, maupun **T1046** (T1046: **K-04 `OPEN`**; jalur input `IPT-SCAN-IN` belum dipastikan).
4. Angka **983 tidak dipakai**: itu bukan delta run resmi; total 26 Nov yang terukur adalah **85.619**.
5. Status baris baseline: **"angka matriks TERKUNCI *as-observed*; baris T1059.004 TERCEMAR-TELEMETRI."**
6. Cacat **prosedural** (bukan penyebab celah): guard skrip T1059 lama hanya memeriksa `systemctl is-active auditd`, bukan flag kernel (`auditctl -s`), dan selisih EXECVE tidak dijadikan syarat gagal. Diperbaiki di skrip **v3**.

### 4.4 Keputusan pemulihan K-02 — **DIPUTUSKAN Peneliti 1 Des 2026: A + B**

- **A:** ulang **Fase 3 saja** pada ruleset default dengan **protokol v3**, ditandai **deviasi protokol** (satu fase, hari berbeda). Baris 26 Nov tetap `TIDAK TERUKUR / TERCEMAR-TELEMETRI`.
- **B:** evaluasi independen pada ronde hold-out **H0 (default) vs H1 (tuned)**.
- **Syarat mengikat:** tidak ada tuning (E0a/E0b/E2) sebelum A selesai; **skrip v3 dengan pre-flight gagal-keras wajib ada lebih dulu**; K-11 tetap terpisah dan `OPEN`.
- **Keterbandingan:** pasangan yang dibandingkan adalah default vs tuned yang diukur dengan **skrip dan kadens identik**; yang dikorbankan adalah keseragaman tanggal, dan itu dicatat sebagai keterbatasan.

#### Amandemen bertanggal 17 Des 2026 (disetujui Supervisor; tidak menimpa angka/ketentuan lama)

1. **Cakupan H1:** "H1 dapat dibatasi pada fase yang disentuh rule yang diuji; perbandingan H0 vs H1 dilakukan pada subset unit yang sama dan sel lainnya ditandai `TIDAK DIUKUR`." **Syarat tertulis:** (a) pembatasan fase ditulis **sebelum** ronde; (b) T1110.001 dan T1046 **tidak dijalankan** pada H1; (c) **tidak ada** perubahan rule setelah hasil H1 dilihat.
2. **`logall_json` selama H0+H1:** `logall_json` **diaktifkan selama H0 dan H1** (identik di keduanya, tanpa toggling di tengah), dengan syarat **`df -h` manager dicek lebih dulu** dan **hash `ossec.conf` sebelum/sesudah dicatat sebagai pembanding baru**. Angka `logall_json` **nonaktif** pada §3 tetap berlaku untuk **baseline 26 Nov**; perbedaan perlakuan baseline vs H0/H1 dicatat sebagai keterbatasan.

## 5. Ledger item
Dipindahkan ke **`LEDGER.md`** (sering berubah; dibaca sesuai kebutuhan). Aturan status tidak berubah: `OPEN` -> `DUGAAN-KUAT` -> `CLOSED`, dan naik status hanya dengan keluaran mentah.

## 6. Roadmap terkoreksi
0. **Verifikasi dan keputusan:** K-01, K-03, K-04, K-05, K-06, K-09; Pembimbing menyelesaikan K-10. **K-01 `CLOSED` 1 Des 2026; K-02 diputuskan A+B; K-11 dibuka (`OPEN`).**
1. **Skrip v3 (hardening telemetri):** guard `auditctl -s` (`enabled` = 1) + uji asap EXECVE; gagal keras bila selisih EXECVE < jumlah iterasi; `iptables` count = 1; agent Active; selisih NTP < 2 dtk; jeda >= 250 dtk atau restart manager per iterasi; wordlist >= 12 entri baru; sub-tes ART berbeda; BENIGN dipecah (B-murni, B-near-miss terisolasi).
2. **(Opsi A K-02 — DIPUTUSKAN 1 Des 2026)** ulang baseline Fase 3 pada default ruleset (`local_rules.xml` tidak aktif) dengan protokol v3; dicatat sebagai **deviasi protokol** (satu fase, hari berbeda).
3. **Desain rule di design-set:** E0a (T1046), E0b (T1059.004, berbasis fitur semantik, bukan EXECVE generik), E2 (turunkan 5760/5503 ke level 4 + rule korelasi kompensasi, K-07). Uji `wazuh-analysisd -t` dan `wazuh-logtest`; ablasi satu perubahan per langkah. **Bekukan** (`sha256sum` + timestamp).
4. **R1/R2** (design-set, berlabel bias optimistis).
5. **R3 hold-out:** H0 (default) dan H1 (tuned), skrip v3 identik, satu hari kalender masing-masing. **(Amandemen bertanggal 17 Des 2026: H1 dapat dibatasi pada fase yang disentuh rule yang diuji; perbandingan H0 vs H1 pada subset unit yang sama dan sel lainnya `TIDAK DIUKUR` — lihat §4.4.)**
6. **Evaluasi akhir:** tabel Bab IV `Baseline | R1 | R2 | H0 | H1` dengan recall per teknik + CI Wilson 95%, FPR per subkelas, rata-rata alert per iterasi benign, sensitivitas ambang. **(Untuk H1 yang dibatasi: hanya teknik pada fase yang dijalankan; sel lain `TIDAK DIUKUR` — lihat §4.4.)**

## 7. Guardrails (berlaku untuk semua)
1. Dilarang `truncate` log. Pemisahan data via `--since/--until`, marker, dan *flush state*.
2. Jangan ubah ruleset bawaan; rule baru di `/var/ossec/etc/rules/local_rules.xml`, ID >= 100000, `overwrite="yes"` bila override.
3. Rule lolos `sudo /var/ossec/bin/wazuh-analysisd -t` dan `wazuh-logtest` sebelum ronde resmi.
4. Perubahan rule setelah melihat hasil hold-out membatalkan status hold-out.
5. Jangan menimpa skrip lama; jangan menyebut "terbukti" untuk item non-CLOSED.
6. Setiap ronde: cadangkan `audit.log*`, ekspor `IPT-SCAN-IN` per jendela, `alerts.json`, `markers.txt`, `auditctl -l`/`-s`, `iptables-save`, `ossec.conf` (manager dan agent), versi Wazuh, hash skrip dan analyzer; simpan tarball di luar direktori sumber dan di luar VM.
7. Perintah dengan wildcard pada direktori terbatas memakai `sudo bash -c '...'`. Perintah diagnostik di target tercatat sebagai EXECVE (efek pengamat): gunakan regex yang dikunci ke awal baris.
8. **Dilarang selama ronde (berlaku mulai 2026-12-11):** (a) `apt`/`snap` upgrade atau perubahan paket; (b) `restart`/`reload` **`systemd-journald`** maupun **`auditd`**; (c) **reboot**, shutdown, atau pause/suspend VM. Alasannya terukur: restart journald **bertepatan dengan** `audit_enabled=0` (K-11a = perilaku terukur, **bukan** sebab), dan `apt upgrade` 9 Des **bertepatan dengan** kejadian yang sama (`serial 25384`, 05:48:50), sedangkan reboot 9→11 Des mengubah lingkungan. Bila terpaksa terjadi, ronde **dibatalkan** dan dicatat sebagai deviasi, bukan dilanjutkan. Larangan ini **belum** ditegakkan di pre-flight `skrip/ronde_v3.sh` — harus ditambahkan sebelum ronde pertama.

## 8. Ancaman validitas yang wajib ditulis (Bab keterbatasan)
(1) Definisi FP: FPR 100% adalah artefak desain near-miss dengan kadens tidak realistis; (2) independensi iterasi (jeda lebih pendek dari timeframe rule); (3) penyerang = korban (loopback); (4) n=10 (CI Wilson); (5) rate limit iptables menjenuhkan telemetri T1046; (6) workload sempit (4 sub-tes ART; benign tanpa aktivitas mirip-serangan); (7) Wazuh `rc2`; (8) risiko overfitting pada R1/R2; (9) metrik gabungan bergantung rasio kelas 30:10; **(10) tidak ada record audit sama sekali pada jendela run baseline T1059.004** (K-01 `CLOSED`, 1 Des 2026) — FN 10/10 di baris itu tidak dapat dibaca sebagai celah cakupan ruleset yang teramati; mekanisme penyebabnya belum teruji (**K-11 `OPEN`**).

## 9. Struktur folder dan hak tulis (dijaga oleh config + prompt + git; shell dan python3 bukan sandbox)
| Lokasi | Isi | Penulis |
|---|---|---|
| `data/` | Data mentah (`alerts.json`, `classification_audit.csv`, `markers.txt`, `summary.txt`, dll.) | Peneliti saja (agent hanya membaca) |
| `bukti/` | Keluaran terminal yang ditempel Peneliti (mis. `K-01_*.txt`) | Peneliti saja |
| `skrip/` | Skrip `.sh`/`.py` (versi baru, jangan menimpa) | Asisten Teknis |
| `rules/` | Rule XML (draf dan beku) | Asisten Teknis |
| `catatan/` | Catatan Reviewer `review_<tanggal>_<topik>.md` | Reviewer saja |
| `*.md` di root (dokumen, `LEDGER.md`) | Dokumen penelitian | Pembimbing |
| `PROJECT_CANON.md`, `AGENTS*.md` | Aturan dan peran | Perubahan memerlukan konfirmasi Peneliti |
