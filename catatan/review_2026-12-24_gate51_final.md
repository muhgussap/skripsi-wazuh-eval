# Review Gate 5.1 (bukti + definisi asli) dan Kesiapan Pembekuan — 24 Desember 2026

**Reviewer:** read-only, tanpa akses VM; tool shell ditolak (`Permission denied: shell`), sehingga penilaian ini berbasis **pembacaan berkas dan grep**.
**Acuan:** `PROJECT_CANON.md` §4.4, §6–§8; `LEDGER.md`; `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` §5 gate 1/3; `DRAF_RENCANA_UJI_GATE51_2026-12-24.md`; `DRAF_PROSEDUR_PEMBEKUAN_2026-12-24.md`; `catatan/review_2026-12-24_gate_v4_recheck.md`; `catatan/review_2026-12-24_gate_v4_final.md`.

**Verdict: BELUM LAYAK (TIDAK LAYAK pada status 24 Des 2026) untuk dilanjutkan ke pembekuan dokumen + parser.**
Alasannya bukan pada logika rule Arm T (blok `5760`/`5503`/E0b-1 terbaca sesuai), melainkan:
1. **Gate 1 belum tuntas**: kasus interaksi `5763`/`40112` **belum terbukti** — pada `KASUS_5a` yang dinamai `5763_40112`, tidak ada satu pun alert `5763` atau `40112` yang muncul (lihat **B-24-05**); ini melanjutkan `P-24-08` yang masih terbuka.
2. **Prasyarat sesi bersih/telemetri belum konsisten**: bukti yang dikutip pra-reg berasal dari sesi `verif` yang **memuat systemd watchdog timeout** (termasuk `systemd-journald`), kriteria literal `grep watchdog|lockup` tidak kosong, dan cap waktu target `06:55:45+08:00` tidak cocok dengan sesi manager `15:01+08` (lihat **P-24-10**, **P-24-11**).
3. **Definisi pra-reg §4.3** keliru menempatkan `5551`/`40112` sebagai cocok `T1110.001` pada mode `strict` (lihat **P-24-09**).
4. **Gate 3 belum dapat dinyatakan terpenuhi**: `STATUS_BEKU` masih `False`, sidecar final parser/pembanding/uji/diff/XML belum ada, dan hash/`62/62 PASS`/regresi belum dapat saya reproduksi (lihat **K-24-03**). Prosedur pembekuan `DRAF_PROSEDUR_PEMBEKUAN_2026-12-24.md` §0.1 mensyaratkan Reviewer menyatakan layak **sebelum** prosedur dijalankan; syarat itu belum terpenuhi.

Ini bukan penutupan item ledger dan bukan pernyataan `SAH`/`LULUS`; status semua item tetap pada `LEDGER.md`. Setelah B-24-05 dan P-24-09..11 diselesaikan/diklarifikasi serta sidecar gate 3 disiapkan, penilaian dapat diusulkan ulang.

---

## 1. BLOCKING

| ID | Fakta | Bukti | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| B-24-05 | **Interaksi `5763`/`40112` pada Arm T tidak terbukti.** `KASUS_5a_interaksi_sshd_12baris_5763_40112` (12 baris `Failed password` 07:01:01–07:01:12 dari 127.0.0.1) hanya memunculkan `5760` level 4 pada tiap baris dan `100320` level 10 pada baris ke-5 dan ke-10; **tidak ada `5763` maupun `40112`**. `5763` (`frequency=8`, `timeframe=120`, `ignore=60`, `if_matched_sid=5760`) semestinya terpenuhi oleh 12 kegagalan dalam 12 dtk; `40112` butuh rangkaian gagal lalu **sukses** (`authentication_success`/5715), sedangkan input 5a tidak memuat baris `Accepted password`. Kasus `5551` memang terbukti pada 5b (`5551` level 10 pada baris ke-8), dan `5403` terbukti pada 5c. | `bukti/gate51_20261224_sesi2_tahap2.txt:1467-1834` (khususnya 1487-1503, 1637-1653, 1761-1771, 1798-1833; tidak ada string `5763`/`40112` di seluruh berkas), `:1835-2161` (5b; `5551` di 2081-2097), `:2163-2196` (5c; `5403`); `rules/asli_v4.14.11_0095-sshd_rules.xml:455-487`; `data/alerts.json:261,305` (`5763`); `data/alerts.json:194,222,258,282,300,318` (`5551`); `data/alerts.json:196,203,210,217,224,231,239` (`40112`); `DRAF_RENCANA_UJI_GATE51_2026-12-24.md:42`; `DRAF_DAFTAR_TUNGGU_VM_2026-12-23.md:17`; `catatan/review_2026-12-24_gate_v4_recheck.md:37` (P-24-08 masih terbuka). | Gate 1 pra-reg mensyaratkan bukti kesesuaian rule Arm T; verifikasi lokal yang dikutip pra-reg hanya menyebut `5551`/`5403` dan tidak menyatakan `5763`/`40112` sesuai, tetapi rencana/P-24-08 menjadikan interaksi keduanya syarat. Tanpa itu, risiko P-24-06 (apakah `5763`/`40112` tetap menyala setelah override E2 dan bagaimana pengaruhnya ke FP BENIGN/T) belum terjawab oleh bukti. Kasus yang diberi nama `5763_40112` tanpa kemunculan keduanya juga menyesatkan pembaca arsip. | Sebelum pembekuan: (a) ulangi uji interaksi pada `wazuh-logtest` — `5763`: 8–10 baris `Failed password` dalam <=120 dtk, catat apakah `5763` muncul bersamaan dengan `100320`; `40112`: baris `Failed password` lalu baris `Accepted password` (rule 5715) dari `srcip` sama dalam 240 dtk; (b) tarik blok definisi `40112` dari `0280-attack_rules.xml` v4.14.11 ke `rules/` + hash, atau nyatakan eksplisit bila di luar cakupan Gate 5.1; (c) perbaiki nama/label kasus 5a sesuai hasil; (d) bila `5763` tetap tidak menyala, jangan menduga sebab — laporkan sebagai temuan dan `[VERIFIKASI]` mekanismenya. | Teknis + Peneliti | OPEN (BLOCKING Gate 1) |

---

## 2. PENTING

| ID | Fakta | Bukti | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| P-24-09 | **Label teknik pada pra-reg §4.3 keliru untuk `5551`/`40112`.** Pra-reg baris 99 menyebut `T (cocok teknik level >=5): 100320/5551/40112 (Fase 1, sesuai tag T1110.001)`. Data dan definisi asli menunjukkan `5551` ber-`mitre.id` hanya `T1110` (`0085-pam_rules.xml:71-79`) dan `40112` ber-`mitre.id` `T1078,T1110` (`data/alerts.json:196`), **bukan `T1110.001`**. Pada `--mitre-mode strict --teknik T1110.001`, parser mensyaratkan `teknik in teknik_alert(r)` (`skrip/eval_ronde_v4.py:1291-1293`), sehingga `5551`/`40112` (dan `5763`) masuk `bising_lintas_teknik`, bukan TP. Sebaliknya di BENIGN keduanya tetap dihitung FP karena definisi FP hanya mensyaratkan level >=5. | `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md:88-89, 98-99`; `rules/asli_v4.14.11_0085-pam_rules.xml:71-79`; `data/alerts.json:194,196,261`; `skrip/eval_ronde_v4.py:1284-1299`; `skrip/eval_ronde_v4.py:614-645` (mitre.id). | Membaca pra-reg dapat menyebabkan penguji mengira `5551`/`40112` adalah kandidat TP `T1110.001` pada Arm T. Padahal pada Arm T, TP Fase 1 strict hanya dapat berasal dari `100320` (karena `5760`/`5503` diturunkan ke level 4); `5551`/`40112`/`5763` adalah banjir lintas-teknik. Kesalahan redaksi ini menyentuh interpretasi Bab IV dan klaim `FP=0`. | Perbaiki §4.3/§4.2: daftar cocok strict Fase 1 D = `5760`/`5503`; T = `100320`; `5551`/`40112`/`5763` dicatat sebagai `bising_lintas_teknik` (bukan TP) tetapi tetap dihitung FP bila menyala di jendela BENIGN. Tegaskan konsekuensi: pada T, recall Fase 1 hanya bergantung pada `100320`. | Pembimbing (dokumen) | OPEN |
| P-24-10 | **Bukti sesi bersih bercampur dan kriteria literal tidak terpenuhi.** (a) `verif_5760_5503_logtestF4_20261224.txt` (dikutip pra-reg gate 1 sebagai bukti) diambil pada sesi yang **memuat systemd watchdog timeout** 06:47:53 untuk `systemd-udevd`, `systemd-networkd`, `systemd-logind`, dan `systemd-journald`, termasuk `Failed with result 'watchdog'` (06:47:54); sesi dimulai 06:49:53 dengan uptime 53 menit. Ini bukan sesi bersih. (b) `tahap1` (sesi 2, 15:01, up 2 menit) memang tidak memuat systemd watchdog timeout, tetapi **journalctl -k** memuat 3 baris yang cocok `watchdog`: `NMI watchdog: Perf NMI watchdog permanently disabled` dan dua `clocksource: Long readout interval, skipping watchdog check` (14:59:45 dan 14:59:53). Kriteria rencana `journalctl -k | grep -iE 'watchdog|lockup'` **kosong** secara literal tidak terpenuhi; skrip/keluaran memakai kriteria lebih sempit (`0 lockup kernel` / `0 systemd watchdog timeout`). | `bukti/verif_5760_5503_logtestF4_20261224.txt:2-9`; `bukti/gate51_20261224_sesi2_tahap1.txt:2-4, 12-18`; `bukti/gate51_20261224_sesi2_tahap2.txt:2206-2210`; `DRAF_RENCANA_UJI_GATE51_2026-12-24.md:7-10`; `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md:5, 19, 123`; `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md:42` (guardrail §7.8). | Gate 1 menyebut `verif_...` sebagai bukti Gate 5.1; tetapi sesi itu tidak memenuhi prasyarat sesi bersih. Bila tidak diklarifikasi, penguji dapat menilai gate 1 memakai bukti dari sesi yang tercemar watchdog. Di sisi lain, sesi 2 (`tahap1`/`tahap2`) bersih dari systemd timeout dan mengulang kasus utama, sehingga bukti sesi 2 dapat dipakai; hanya saja klaim "kriteria watchdog kosong" harus diselaraskan. | (a) Catat `verif_...` sebagai bukti pendukung dari sesi **tidak bersih** (bukan bukti sesi bersih); jangan mengandalkan `verif` untuk prasyarat Gate 5.1. (b) Perbaiki kriteria rencana menjadi `lockup|Watchdog timeout` (atau `systemd watchdog`) dan catat `NMI watchdog permanently disabled`/`clocksource skipping watchdog check` sebagai pesan boot informasional bukan lockup; atau catat sebagai deviasi kriteria. (c) Untuk bukti path `4100` parent (`IPT-SCAN-IN` -> 4100 level 0) yang hanya tampak di `verif`, ulangi satu baris di sesi bersih atau jelaskan bahwa `wazuh-logtest` menampilkan rule akhir `100210`. | Pembimbing + Teknis | OPEN |
| P-24-11 | **Prasyarat jam/`audit_enabled` target belum terbukti dan cap waktunya tampak tidak sinkron.** `cek_awal_target_20261224_0655.txt` mencetak `2026-12-24T06:55:45+08:00`, sedangkan sesi manager 2 mencetak `15:01:47 +08` (dan `07:01:47 UTC`) serta 15:07:45 +08 pada `tahap2`. Secara literal selisihnya ~8 jam 6 menit, bukan <2 dtk seperti disyaratkan rencana (`date -u` target vs manager). Tidak ada pasangan keluaran `date -u` manager pada berkas target. Berkas hanya menunjukkan `auditctl -s` `enabled 1`, `lost 0` pada satu titik; tidak ada bukti eksplisit tidak ada kejadian `audit_enabled=0`. Baris 21 juga menunjukkan efek pengamat: `audit: EXECVE ... a0="grep" ... a3="watchdog|lockup"`. | `bukti/cek_awal_target_20261224_0655.txt:1-3, 5-17, 19-21`; `bukti/gate51_20261224_sesi2_tahap1.txt:2-8`; `bukti/gate51_20261224_sesi2_tahap2.txt:2-4`; `DRAF_RENCANA_UJI_GATE51_2026-12-24.md:8-10`; `PROJECT_CANON.md` §3/§7.7. | Rule logtest memakai waktu sintetis sehingga tidak langsung mengubah hasil 13 kasus, tetapi prasyarat sesi bersih dan kesamaan jam (<2 dtk) yang dijanjikan rencana belum terverifikasi. Bila jam/TZ target memang bergeser ~8 jam, penandaan waktu `alerts.json`/marker dan atribusi jendela pada Arm D berisiko. | Sebelum ronde/pembekuan: jalankan di target dan manager `timedatectl` + `date -u` berpasangan dan simpan keluarannya; pastikan zona waktu/UTC dan NTP target benar (jelaskan apakah `06:55:45+08:00` adalah UTC yang salah label atau jam yang bergeser). Simpan juga grep `audit_enabled=0`/`CONFIG_CHANGE` di jurnal/audit target untuk membuktikan tidak ada kejadian. Catat baris EXECVE pengamat sebagai konsekuensi diagnosis (bukan pelanggaran). | Peneliti + Teknis | OPEN |
| K-24-03 (gate 3) | **Gate 3 belum dapat dinyatakan terpenuhi.** `STATUS_BEKU = False` masih ada di `skrip/eval_ronde_v4.py:564`; sidecar final `skrip/eval_ronde_v4.py.sha256` belum ada (yang ada only sidecar draf `eval_ronde_v4_DRAF_2026-12-23.py.sha256`), demikian pula sidecar `bandingkan_D_T.py`, `uji_v4.py`, `eval_v3_ke_v4.diff`, `rules/armT_local_rules_DRAF_2026-12-23.xml`, `rules/asli_v4.14.11_*.xml`. Klaim `62/62 PASS`, `0 selisih baris`, dan seluruh SHA-256 kandidat (`8bd505dc...`, `10387fe3...`, `ae11ee78...`, `8a7a91d1...`, `5938839b...`) tetap `[VERIFIKASI]`. Sidecar untuk 4 berkas bukti Gate 5.1 sudah ada dan teksnya cocok dengan pra-reg (`4eedbeb1...`, `b5ed47ea...`, `24ef932c...`, `7ecbfd44...`), tetapi hash aktual tetap tidak dapat saya hitung. | `skrip/eval_ronde_v4.py:564`; `glob **/*.sha256` (tidak memuat eval_ronde_v4.py.sha256, bandingkan_D_T.py.sha256, uji_v4.py.sha256, diff/Arm T/asli sidecar); `skrip/eval_ronde_v4_DRAF_2026-12-23.py.sha256`; `bukti/gate51_20261224_sesi2_tahap1.txt.sha256:1`; `bukti/gate51_20261224_sesi2_tahap2.txt.sha256:1`; `bukti/cek_awal_target_20261224_0655.txt.sha256:1`; `bukti/verif_5760_5503_logtestF4_20261224.txt.sha256:1`; `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md:111-113, 125`; `DRAF_PROSEDUR_PEMBEKUAN_2026-12-24.md:6-8, 23-27`. | Gate 3 mensyaratkan parser/pembanding/uji ber-hash final dan tidak berubah, serta `STATUS_BEKU=True`; sekarang belum. `bandingkan_D_T.py` juga sengaja menolak JSON ber-`status_beku=False`, sehingga uji pembanding resmi belum dapat dijalankan pada kandidat. Pembekuan belum boleh diklaim. | Setelah B-24-05 dan P-24-09..11 selesai: ubah **hanya** `STATUS_BEKU=True` (dan `VERSI` bila disepakati), jalankan `uji_v4.py` serta regresi v3-vs-v4, buat sidecar LF tanpa BOM untuk parser/pembanding/uji/diff/XML, tempel `sha256sum` aktual di pra-reg, commit pembekuan + tag, arsipkan keluaran mentah di `bukti/pembekuan_ronde_final_20261224.txt`. | Teknis + Peneliti + Pembimbing | OPEN |

---

## 3. KECIL

| ID | Fakta | Bukti | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| K-24-08 | Contoh `100310`/`100311` pada rencana 5.4 menulis `uid=1000`, `auid=1000`; bukti `tahap2` memakai `uid=1001`, `auid=1001` (sesuai `targetuser`). Rule memakai negasi `uid != 0` dan `auid != 4294967295`, bukan nilai 1000, sehingga perilaku tidak berubah. | `DRAF_RENCANA_UJI_GATE51_2026-12-24.md:41`; `bukti/gate51_20261224_sesi2_tahap2.txt:868, 1275, 1325, 1375, 1425`; `rules/armT_local_rules_DRAF_2026-12-23.xml:58-67`. | Ketidaksesuaian contoh vs bukti dapat dipertanyakan penguji sebagai deviasi kecil; tidak mengubah validitas hasil. | Samakan contoh di rencana/dokumen menjadi `uid=1001`/`auid=1001` atau tulis bahwa nilai selain 0/tak-terdefinisi yang berlaku. | Pembimbing | OPEN (kecil) |
| K-24-09 | `cek_awal_target_20261224_0655.txt` menampilkan dua baris `active` tanpa nama layanan/perintah; tidak ada label perintah untuk tiap blok. Baris 21 adalah EXECVE pengamat `grep ... watchdog|lockup`. | `bukti/cek_awal_target_20261224_0655.txt:5-6, 21`. | Pembaca tidak dapat mengetahui layanan mana yang dicek; audit trail belum jelas. | Tambahkan nama layanan yang dicek dan perintah bernomor; catat EXECVE pengamat sebagai efek wajar Canon §7.7. | Teknis | OPEN (kecil) |
| K-24-10 | Rencana 5.3 mengharapkan logtest menampilkan `rule 4100 (level 0)` **dan** `100210 level 3` untuk baris kernel `IPT-SCAN-IN`. Pada `tahap2` kasus 3, keluaran baris pertama hanya menunjukkan `id: 100210` level 3 (rule akhir); bukti parent `4100` level 0 hanya ada pada `verif_...` yang sesinya tidak bersih (lihat P-24-10). | `DRAF_RENCANA_UJI_GATE51_2026-12-24.md:40`; `bukti/gate51_20261224_sesi2_tahap2.txt:324-360`; `bukti/verif_5760_5503_logtestF4_20261224.txt:39-62`. | Tidak mengubah perilaku rule, tetapi bukti jalur `4100` parent belum berasal dari sesi bersih; klaim "4100 dan 100210" belum ditampilkan sekaligus. | Catat bahwa `wazuh-logtest` menampilkan rule akhir (100210); bila perlu bukti `4100`, ulangi satu baris tanpa `local_rules.xml` atau di sesi bersih dan simpan keluarannya. | Teknis | OPEN (kecil) |

---

## 4. Verifikasi 13 kasus `wazuh-logtest` (sesi 2, 24 Des 15:07 +08)

Semua `logtest_exit=0`; session 2 manager selesai dengan `restore_analysisd_exit=0` dan hash `local_rules.xml` kembali `97f5ad18...` (teks di berkas; tidak dapat saya hitung ulang). `analysisd_t_exit=0`.

| Kasus | Isi yang terbaca | Hasil logtest yang terbaca | Penilaian |
|---|---|---|---|
| 1a | 1 baris `sshd: Failed password ... 127.0.0.1` | `5760` level 4 | sesuai |
| 1b | 1 baris PAM `authentication failure; logname=` (`sudo`) | `5503` level 4 | sesuai |
| 1c | 1 baris PAM `authentication failure; logname=` (`sshd`) | `5503` level 4 | sesuai |
| 2 | 6 baris `5530`/`5760`? Berkas: 6 baris `Failed password` per detik | baris 1-4 `5760` level 4; baris 5 `100320` level 10; baris 6 `5760` | batas `100320` freq 5 sesuai |
| 3 | 21 baris kernel `IPT-SCAN-IN IN=...` | baris 1-19 `100210` level 3; baris 20 `100211` level 8; baris 21 `100210` | batas `100211` freq 20 sesuai (lihat K-24-10 untuk parent 4100) |
| 4a | 9 baris SYSCALL `success=yes ... exe=/usr/bin/bash` `uid=1001` `auid=1001` | baris 1-7 `100310` level 3; baris 8 `100311` level 8; baris 9 `100310` | batas `100311` freq 8 sesuai |
| 4b | 1 baris sama tetapi `uid=0` | `80700` level 0 | negatif sesuai |
| 4c | 1 baris sama tetapi `auid=4294967295` | `80700` level 0 | negatif sesuai |
| 4d | 1 baris sama tetapi `exe=/usr/bin/cat` | `80700` level 0 | negatif sesuai |
| 4e | 1 baris sama tetapi `success=no` | `80700` level 0 | negatif sesuai |
| 5a | 12 baris `Failed password` 07:01:01–12 | hanya `5760` level 4 dan `100320` level 10 (baris 5, 10); **`5763` dan `40112` tidak muncul** | **tidak sesuai nama kasus -> B-24-05** |
| 5b | 10 baris PAM `authentication failure; logname=` | baris 1-7 `5503` level 4; baris 8 `5551` level 10; baris 9-10 `5503` | `5551` aktif sesuai |
| 5c | 1 baris sudo `targetuser : TTY=pts/0 ...` | `5403` level 4 (`First time user executed sudo.`) | default tetap berjalan; label `5402` tidak muncul |

Catatan: `100320` menyala dua kali (baris 5 dan 10) meskipun `ignore="60"` — konsisten dengan K-12 (`wazuh-logtest` tidak menghormati `ignore`); ini bukan kegagalan rule dan `ignore` tidak diklaim dari sesi ini.

## 5. Definisi asli dan kecocokan blok Arm T

| Item | Temuan baca |
|---|---|
| `5760` asli | `rules/asli_v4.14.11_0095-sshd_rules.xml:455-464`: `level=5`, `if_sid 5700,5716`, `match Failed password/Failed keyboard/authentication error`, mitre `T1110.001` + `T1021.004`, group `authentication_failed,...` |
| `5763` asli | `rules/asli_v4.14.11_0095-sshd_rules.xml:479-487`: `level=10 frequency=8 timeframe=120 ignore=60`, `if_matched_sid 5760`, `same_source_ip`, mitre `T1110` |
| `5503` asli | `rules/asli_v4.14.11_0085-pam_rules.xml:33-41`: `level=5`, `if_sid 5500`, `match authentication failure; logname=`, mitre `T1110.001` |
| `5551` asli | `rules/asli_v4.14.11_0085-pam_rules.xml:71-79`: `level=10 frequency=8 timeframe=180`, `if_matched_sid 5503`, `same_source_ip`, mitre `T1110` |
| Blok Arm T | `rules/armT_local_rules_DRAF_2026-12-23.xml:25-44` menyalin `5760`/`5503` identik selain `level="4" overwrite="yes"`; `100320` freq 5/timeframe 60 `if_matched_sid 5760` `same_source_ip`, mitre `T1110.001`; E0b-1 `100310`/`100311` identik dengan `rules/e0b1_local_rules.xml:3-23`; 7 ID unik; grep bentrok sesi 2 hanya menemukan `100310`/`100311` di `local_rules.xml` sendiri |
| `40112` | Definisi asli tidak ada di repo (berkas `0280-attack_rules.xml` tidak disalin); data baseline menunjukkan `level=12`, mitre `T1078,T1110`, bukan `T1110.001` |

**Kesimpulan Gate 1 (sementara):** definisi asli dan blok override sesuai; `analysisd -t` exit 0; 11/13 kasus terbaca sesuai; kasus interaksi `5763`/`40112` belum terbukti dan menjadi **B-24-05**. Karena itu gate 1 belum dapat diusulkan `CLOSED`.

## 6. Yang positif dan konsisten

- Hash restore `local_rules.xml` sesi 2 (`97f5ad18...`) cocok dengan cadangan dan berkas semula; `ossec.conf` `2a5ce511...` tidak berubah; berkas uji sempat `local_rules.xml` 3471 byte dengan `src_sha256=5938839b...` sesuai kandidat Arm T yang diklaim pra-reg.
- `wazuh-analysisd -t` exit 0; pemulihan `restore_analysisd_exit=0`; ID kustom tidak berbentrok dengan ruleset bawaan menurut grep sesi 2.
- Sidecar 4 berkas bukti Gate 5.1 ada dan teksnya sama dengan hash yang dikutip pra-reg; pra-reg sudah menandai `[VERIFIKASI]` dan tidak mengklaim `CLOSED`/`SAH`/`LULUS`.
- `wazuh-logtest` sesi 2 memuat `ignore TIDAK DIKLAIM - K-12 OPEN`; praktik ini benar dan tidak boleh diubah menjadi klaim lulus `ignore`.
- Kasus negatif 4b–4e seluruhnya `80700` level 0; `5551` dan `5403` terbukti; batas `100320` (ev#5), `100211` (ev#20), `100311` (ev#8) terbukti.

## 7. Urutan tindakan sebelum mengajukan ulang

1. **Teknis/Peneliti:** selesaikan **B-24-05** (uji ulang interaksi `5763`/`40112`, tambahkan definisi `40112` atau nyatakan di luar cakupan); perbaiki label kasus 5a. Simpan keluaran mentah dan hash.
2. **Pembimbing:** perbaiki **P-24-09** (§4.3 tag `T1110.001` vs `T1110`); perbaiki redaksi kriteria sesi bersih (**P-24-10**) dan catat `verif` bukan sesi bersih; lengkapi contoh `uid=1001` (**K-24-08**); perjelas bukti `4100` (**K-24-10**).
3. **Peneliti/Teknis:** jalankan bukti jam berpasangan target-manager, `timedatectl`, `date -u`, dan grep `audit_enabled=0` target (**P-24-11**); bereskan cap waktu `06:55:45+08:00`.
4. **Teknis/Peneliti:** setelah temuan di atas selesai, baru jalankan `DRAF_PROSEDUR_PEMBEKUAN_2026-12-24.md`: flip `STATUS_BEKU=True`, `uji_v4.py`, regresi v3-vs-v4, sidecar LF tanpa BOM, tempel `sha256sum` aktual di pra-reg, commit + arsip bukti (**K-24-03 gate 3**).
5. **Reviewer:** menilai ulang bukti tambahan dan mengusulkan kelayakan di catatan lanjutan; status `CLOSED` tetap ditetapkan Pembimbing di `LEDGER.md`.

---

## Berkas yang saya baca

- `PROJECT_CANON.md` dan `AGENTS_REVIEWER.md` (dimuat sistem sebagai acuan; tidak dibaca ulang baris-per-baris).
- `bukti/gate51_20261224_sesi2_tahap1.txt` (31 baris; dibaca penuh).
- `bukti/gate51_20261224_sesi2_tahap2.txt` (2210 baris; dibaca bagian 1-140, 1267-1466, 1467-1586, 1620-1834, 1835-1954, 1990-2099, 2100-2210; ditambah grep seluruh berkas untuk `KASUS`, `id:`, `level:`, `5763|40112|5551|5403|5402`).
- `bukti/gate51_20261224_sesi2_tahap1.txt.sha256`, `..._tahap2.txt.sha256`, `...cek_awal_target_20261224_0655.txt.sha256`, `...verif_5760_5503_logtestF4_20261224.txt.sha256` (masing-masing 1 baris).
- `bukti/cek_awal_target_20261224_0655.txt` (21 baris; dibaca penuh).
- `bukti/verif_5760_5503_logtestF4_20261224.txt` (62 baris; dibaca penuh).
- `rules/armT_local_rules_DRAF_2026-12-23.xml` (77 baris; dibaca penuh).
- `rules/asli_v4.14.11_0095-sshd_rules.xml` (bagian 450-489; grep `id="5700"|"5715"|"5716"|"5760"|"5763"`).
- `rules/asli_v4.14.11_0085-pam_rules.xml` (bagian 28-82; grep `id="5500"|"5503"|"5551"`).
- `rules/e0b1_local_rules.xml` (23 baris; dibaca penuh).
- `DRAF_PRAREG_RONDE_FINAL_2026-12-24.md` (141 baris; dibaca penuh).
- `DRAF_RENCANA_UJI_GATE51_2026-12-24.md` (52 baris; dibaca penuh).
- `DRAF_PROSEDUR_PEMBEKUAN_2026-12-24.md` (52 baris; dibaca penuh).
- `catatan/review_2026-12-24_gate_v4_recheck.md` (93 baris; dibaca penuh).
- `catatan/review_2026-12-24_gate_v4_final.md` (97 baris; dibaca penuh).
- `LEDGER.md` (61 baris; dibaca penuh).
- `skrip/eval_ronde_v4.py` (potongan 540-609, 640-699, 745-789, 1268-1327; grep `TEKNIK|T1110.001|mitre_mode|--teknik`).
- `data/alerts.json` (potongan melalui grep: baris 194, 196, 222, 258, 261, 282, 300, 305, 318 untuk `5551`/`5763`/`40112`; tidak dihitung ulang seluruh berkas).
- Daftar direktori `rules/`, `skrip/`, dan hasil glob `**/*.sha256`.

## Yang tidak saya lihat

- VM, perintah di dalamnya, dan seluruh keluaran terminal baru di luar berkas di atas.
- Eksekusi shell yang dapat menghitung SHA-256, jumlah baris, `py_compile`, `uji_v4.py`, `bandingkan_D_T.py`, `wazuh-analysisd -t`, `wazuh-logtest`, atau parser atas data mentah — tool shell ditolak (`Permission denied: shell`); karena itu semua klaim hash, `62/62 PASS`, "0 selisih baris", dan kesamaan byte kandidat belum saya verifikasi ulang.
- Sidecar final `skrip/eval_ronde_v4.py.sha256`, `bandingkan_D_T.py.sha256`, `uji_v4.py.sha256`, sidecar diff, `rules/armT_local_rules_DRAF_2026-12-23.xml.sha256`, dan sidecar berkas asli Wazuh (`asli_v4.14.11_*`).
- Definisi asli `40112`/`0280-attack_rules.xml` dan baris `Accepted password`/rule 5715 pada uji interaksi (tidak ada di berkas bukti yang saya baca).
- Pasangan keluaran `date -u`/`timedatectl` manager-target dan hasil pencarian `audit_enabled=0` pada target di luar `auditctl -s` satu titik.
- Isi penuh `data/alerts.json`, `data/hasil_default_resmi/`, `archives_H1_20261223.json`, `audit.log*`, dan data mentah lain di luar potongan grep yang saya baca.
