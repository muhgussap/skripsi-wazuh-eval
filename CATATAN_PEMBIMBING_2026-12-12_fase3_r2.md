# CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md

**Tanggal:** 12 Desember 2026; **diperbarui 13 Desember 2026**
**Objek:** `bukti/fase3_20261212_r2/**` (Fase 3 T1059.004, ruleset default, 14:24:40–15:05:05), percobaan ronde 1 yang gagal, dan tiga bukti pemantauan agen `a737ad4`.
**Penilaian validitas (verbatim):** `catatan/review_2026-12-12_fase3_r2.md` (Reviewer). Catatan ini **tidak menggantikan** catatan Reviewer; ini catatan Pembimbing, termasuk hitung ulang data mentah di host.

---

## 0. Verdict

1. Data r2 **sah sebagai pengukuran jumlah alert**: 490 EXECVE kerja, 0 alert level >= 5 di jendela fase, 0 TP strict-mitre T1059.004, **0 alert level >= 5 tak teratribusi** (21 alert level 3: 20 di jendela + 1 di buffer +8 dtk). Status: **TERKUNCI (pengukuran)**.
2. **K-02a (Opsi A) dinaikkan ke `CLOSED` (SELESAI/TERKUNCI, lingkup pengukuran) atas keputusan Peneliti 13 Des**, setelah tiga bukti pemantauan agen (`a737ad4`) menunjukkan **prasyarat** rantai operasional r2: `localfile` audit terpasang, `wazuh-logcollector` memantau `/var/log/audit/audit.log` sejak 12 Des 08:52:22 tanpa restart sampai 13 Des 06:45:43, dan 21 alert PAM agen 001 mengalir 14:24:41–15:05:13. **K-02b (Opsi B) tetap `OPEN`.**
3. Angka **60 vs 49 = `DUGAAN-KUAT`** (bagian 2.2/2.2b): angka cocok, tetapi sebab tiap proses tambahan belum dikunci; menunggu Reviewer.
4. Isi ketiga tar **sudah diperiksa di host**: hash cocok, tidak ada materi kunci. Ini menutup syarat tar/hash.
5. Baris 26 Nov **tetap** `TERCEMAR-TELEMETRI`; r2 adalah **baris baru**, bukan replikasi dan bukan hold-out.
6. **Batas klaim K-02a:** tiga berkas `ossec_log_agent_*` mengonfirmasi **prasyarat rantai operasional** (konfigurasi + proses pemantauan + kanal alert hidup), **bukan** bukti pengiriman per-baris dari `audit.log` ke manager, karena `archives.json`/`logall_json` nonaktif dan `ossec.log` tidak mencatat setiap baris yang dibaca. Bukti pendukung: kanal `audit.log`→manager terbukti hidup pada 12 Des **sebelum** restart agen 08:52:20 (4× `80711` level 10 + `80705`/`80730` level 3), **tidak** sesudahnya. Hash ruleset tercatat **post-hoc** (di berkas logtest), bukan gate pra-ronde. **Catatan tata kelola:** Reviewer meninjau 13 Des (`catatan/review_2026-12-13_k02a.md`) dan **mempertahankan `CLOSED`** untuk lingkup pengukuran dengan koreksi redaksi; syarat ii/iii tetap belum penuh. Penutupan tetap keputusan Peneliti.

---

## 1. Ringkasan Reviewer (bukan kutipan pengganti)

Baca utuh `catatan/review_2026-12-12_fase3_r2.md`. Pokok yang saya pakai:

- 21 alert di jendela = 20 sesi `runuser` harness + 1 penutupan shell operator; **0 dari ART**. Status: TERKUNCI.
- "Recall 0/10" sah hanya dengan empat syarat redaksi (versi, cakupan, CI Wilson 0–27,8%, larangan kata "terbukti").
- Ronde 1 = **TIDAK DIUKUR** (hanya insiden; "analysisd macet" = gejala).
- Gate "19/19" overstated: `ruleset_manager` vakum, `ossec_conf` hanya keterbacaan, `agen_wazuh` hanya sisi target.
- r2 = baseline observasional + calon design-set; **bukan H0/H1**.
- Ketiadaan alert decoder `auditd` di jendela fase **bukan** bukti `audit.log` tidak dibaca (rule 80700 level 0 tidak ditulis ke `alerts.json`).

---

## 2. Pemeriksaan ulang Pembimbing (data mentah, di host)

Metode: ekstrak tar yang sudah dikomit ke direktori temp (bukan di VM), lalu hitung ulang dengan PowerShell mengikuti predikat `hitung_jendela` di `skrip/ronde_v3.sh:174-195` (`EXECVE` unik yang serial-nya juga muncul pada `SYSCALL` dengan `uid=1001`).

### 2.1 490 EXECVE kerja — TERKUNCI

Dari `audit_backup_fase3_20261212_r2.tar.gz` (5 berkas `audit.log*`):

| iterasi | jendela (epoch) | execve_kerja |
|---|---|---|
| 1–10 | lihat `jendela.tsv` | **49 masing-masing** |
| total | 1797056680–1797059105 | **490** |

Catatan metode: `SYSCALL` execve dengan `uid=1001` per iterasi = **52**; **3** di antaranya adalah execve `runuser` yang **gagal** (`success=no exit=-2`, ENOENT; serial 5553–5555, pid 6689/ppid 6688) dan ber-`uid=1001`, sehingga tidak menghasilkan record `EXECVE`; hasil predikat = **49**. Label lama “tanpa `EXECVE`” diganti “execve gagal” 13 Des. Ini konsisten dengan laporan `fase_ringkas.tsv` dan bukan data hilang.

### 2.1b Komposisi 49 EXECVE iterasi 1 — verifikasi 13 Des

Dihitung ulang dari jendela iterasi 1 (`1797056680–1797056696`, 12 Des 14:24:40–14:24:56):

| metrik | hasil |
|---|---|
| `SYSCALL` execve `uid=1001` | **52** |
| `EXECVE` yang serialnya juga `SYSCALL` `uid=1001` | **49** |
| execve `runuser` gagal (`success=no exit=-2`) | **3** (serial 5553-5555) |
| launcher `bash` + `pwsh` | **2** (serial 5556–5557; PID 3942 sama — `bash` lalu `exec` `pwsh`) |
| proses uji/cleanup lainnya | **47** |
| rincian `comm` 47 | `sh` 12, `hostname` 5, `id` 5, `cut` 4, `ip` 4, `sed` 4, `bash` 2, `whoami` 3, `base64` 2, `rm` 2, `chmod` 1, `mktemp` 1, `ping` 1, `uname` 1 |

**Catatan:** pembagian yang disebut “23 discovery + 2 launcher + 24 sub-tes & cleanup” **tidak dapat direproduksi** dari artefak yang dikomit: klasifikasi discovery vs sub-tes membutuhkan pemetaan serial-per-serial ke sumber atomics. Pengelompokan berbasis blok memberi 20 discovery + 27 payload/cleanup; berbasis `comm` memberi 25 discovery-like + 22 lainnya. Karena itu angka 23/24 berstatus `[VERIFIKASI]` sampai ada lampiran serial-level. Yang **TERKUNCI** hanya total 52/49/3 dan 2 launcher.

**Batas 60 vs 49:** komposisi 52/49 ini menjelaskan **49 core per iterasi**, bukan **11 proses tambahan** di jendela uji manifest (60). Selisih 60−49 tetap dijelaskan oleh 11 proses §2.2b; status tetap **DUGAAN-KUAT**.

### 2.2 60 vs 49 — **DUGAAN-KUAT** (angka cocok; sebab pasti PENDING)

Jendela uji manifest 13 dtk (`1797050347`–`1797050360`) dihitung ulang dengan predikat yang sama:

| metrik | hasil hitung ulang | dilaporkan |
|---|---|---|
| `EXECVE` unik | 68 | 68 |
| `SYSCALL` execdet | 71 | 71 |
| `SYSCALL` `uid=1001` | 63 | — |
| `execve_kerja` (irisan) | **60** | **60** |

Jadi 60 **bukan** ekspektasi per iterasi. Inti **49** proses yang sama muncul di semua 10 iterasi fase ("core"); jendela uji memuat **49 core + 11 tambahan = 60**. Tiga serial pembungkus tanpa `EXECVE` ada di kedua jendela (63−60 = 3; 52−49 = 3). Status: **DUGAAN-KUAT**, bukan TERKUNCI — sebab tiap proses tambahan belum dikunci; menunggu Reviewer menerima daftar §2.2b.

### 2.2b Daftar 11 proses `uid=1001` tambahan (jendela uji minus core)

| # | comm | exe | jumlah | serial (contoh) |
|---|---|---|---|---|
| 1 | `awk` | `/usr/bin/gawk` | 1 | 3505 |
| 2–5 | `date` | `/usr/bin/date` | 4 | 3507, 3508, 3563, 3564 |
| 6 | `timeout` | `/usr/bin/timeout` | 1 | 3509 (dari 4 SYSCALL; 3 tanpa `EXECVE`) |
| 7 | `sleep` | `/usr/bin/sleep` | 1 | 3562 |
| 8 | `head` | `/usr/bin/head` | 1 | 3566 |
| 9–10 | `sudo` | `/usr/bin/sudo` | 2 | 3565, 3574 |
| 11 | `sed` | `/usr/bin/sed` | 1 | 3537 (satu dari 5; 4 lainnya = core) |

Total = **11**. Semua ber-`tty=pts0`, `auid=1001`, dan berasal dari jendela uji di luar ronde; tidak ada di 10 iterasi fase. Daftar ini yang dikirim ke Reviewer untuk mengunci sebab.

### 2.3 959/1009 vs 944/994 — TERKUNCI (penjelasan Reviewer)

Selisih +15 pada **kedua** kolom; `execve_kerja` tetap 490. Penjelasan: `[FASE-SELESAI]` 3 dtk setelah `t1` iterasi 10 dan proses *bookkeeping* harness (root, bukan `uid=1001`). Saya tidak memetakan ke-15 serial itu; bila diperlukan, itu pekerjaan Teknis.

### 2.4 Integritas tar dan kunci — TERKUNCI (host)

- `sha256sum` dihitung ulang di host dan **cocok** dengan sidecar:
  - `f0f1f3d6…916ff` = `audit_backup_fase3_20261212_r2.tar.gz`
  - `5a4ecfac…6d9` = `v3_fase3_20261212_r2.tar.gz`
  - `8f4c56d9…20e6` = `alerts_fase3_20261212_r2.tar.gz`
- Tidak ada `BEGIN … PRIVATE KEY`, `ssh-ed25519 AAAA`, `Agent key`, atau isi `client.keys` di ketiga tar.
- Yang ada hanya **nama berkas/perintah** di `audit.log.1`: `ssh-keygen -t ed25519`, `cp .../id_ed25519_wazuh /root/.ssh/...`, `chmod 600`, `manage_agents -e 001`. Tidak ada keluaran kunci.
- Pola base64 panjang di `audit.log` adalah **argumen audit heksadesimal** (mis. `a2=7368…` = `sh -c ...`), bukan materi kunci.

### 2.5 Alert level >= 5 di luar jendela fase

`alerts.json` (120 baris) memuat 5 alert level >= 5: 4× `80711` (03:18:56) dan 1× `40704` (04:12:29). Semuanya **di luar** jendela fase 14:24:40–15:05:05. Jendela fase tetap 0 level >= 5.

### 2.6 Logtest r2 serial 5563 (12 Des, eksplorasi) — TERKUNCI (eksplorasi)

Bukti: `bukti/wazuh_logtest_r2_20261212.txt` (sha256 `59641e3d…3f92`), masukan `bukti/logtest_input_r2_5563_20261212.txt` (sha256 `58c7e269…2161`), commit `e93c9d9`.

- Masukan = 6 record (SYSCALL, EXECVE, CWD, 2× PATH, PROCTITLE) serial `5563`, disalin dari `audit.log` baris 1896–1901 pada `audit_backup_fase3_20261212_r2.tar.gz` (`f0f1f3d6…`).
- Keenam baris dikenali decoder `auditd`; **semuanya** berhenti di rule **80700 level 0** ("Audit: Messages grouped.") pada ruleset default `v4.14.11-rc2`; `local_rules.xml` **TIDAK ADA**.
- Decoder **tidak** mengekstrak isi perintah: EXECVE hanya menghasilkan `audit.execve.a0`, `a1`, `argc` (a2 heksadesimal tidak menjadi field); PROCTITLE hanya `audit.id`/`audit.type`. Field berguna ada di SYSCALL: `audit.key=exec_detection`, `audit.exe`, `audit.command`, `audit.auid`, `audit.syscall`.
- **Batas klaim:** ini eksplorasi satu serial, satu baris per log. **Bukan** bukti jalur agen→manager pada r2, dan **bukan** bukti bahwa rule default tidak punya rule untuk key lain. Status: **TERKUNCI (eksplorasi)**; rantai r2 tetap **PENDING**.
- Berkas ini sekaligus memuat `sha256sum /var/ossec/ruleset/rules/*.xml` (daftar hash ruleset default 12 Des). Itu **post-hoc**, bukan gate pra-ronde.

### 2.7 Koreksi kesalahan Pembimbing

Baris uji yang saya usulkan di balasan sebelumnya **diketik ulang dan salah**: `a2` diawali `73682D63` (= `sh-c`) dan seharusnya `7368202D63` (= `sh -c`). Peneliti menyalin ulang dari `audit.log` sehingga masukan yang diuji benar. Ini kesalahan redaksi saya; angka dan kesimpulan tidak berubah.

### 2.8 Tiga bukti pemantauan agen (`a737ad4`) — TERKUNCI (prasyarat rantai operasional)

Berkas dan hash (dihitung ulang di host, **cocok** dengan sidecar `.sha256`):

| berkas | sha256 | isi |
|---|---|---|
| `bukti/ossec_log_agent_20261212.txt` | `FB85230A…B672` | daftar `ossec.log*`; tidak ada baris `audit.log` di 14:22–15:05; hanya ERROR `agentd` 14:22:16–14:22:46 |
| `bukti/ossec_log_agent_20261212_b.txt` | `1A49F9E3…7679` | koneksi pulih 14:22:56; `localfile` audit di `ossec.conf` baris 205–208; **2** baris `audit.log` di seluruh `ossec.log` |
| `bukti/ossec_log_agent_20261212_c.txt` | `01DB5DD4…ABD8` | `wazuh-logcollector` menganalisis `/var/log/audit/audit.log` pada 12 Des 08:52:22 (pid 1005) dan 13 Des 06:45:43 (pid 979) — tidak ada restart di antaranya |

Fakta yang **terukur**:

1. **Konfigurasi:** agent `target-server-01` memuat `<log_format>audit</log_format>` + `<location>/var/log/audit/audit.log</location>`. Berkas `_b` menyatakan “hash tidak berubah”, tetapi **nilai hash tidak dicetak** di berkas itu → klaim “tidak berubah” berstatus `[VERIFIKASI]`, bukan angka.
2. **Pemantauan:** `wazuh-logcollector` mulai 12 Des **08:52:22** dan berikutnya tercatat 13 Des **06:45:43**; hanya dua baris `1950` di seluruh `ossec.log`. Jendela r2 (14:24:40–15:05:05) berada di antara keduanya → **tidak ada restart logcollector** selama r2.
3. **Kanal alert hidup:** 21 alert PAM agen 001 pada 14:24:41–15:05:13 = 10× `5501` (10 sesi `runuser`) + 10× `5502` (penutupan sesi yang sama) + 1× `5502` penutupan shell `sudo` operator (15:05:13); semuanya level 3, `location=journald`. **PAM ini berasal dari `journald`, bukan `audit.log`** — karena itu ia membuktikan kanal agen, **bukan** pembacaan `audit.log` per baris. Tujuh PAM lain + 3× `5402` pada 14:24:33 berada **sebelum** fase (setup) dan tidak dihitung.
4. **Gangguan yang tercatat:** `agentd` gagal konek 14:22:16–14:22:46 (manager restart); pulih 14:22:56, yaitu **sebelum** fase mulai 14:24:40. Tidak ada ERROR/WARN baca `audit.log` pada jendela fase.

**Batas klaim (wajib dikutip di Bab IV):** ini konfirmasi **prasyarat rantai operasional**, **bukan** bukti pengiriman per-baris. `archives.json`/`logall_json` nonaktif (Canon §3), sehingga tidak ada salinan event mentah di manager untuk mencocokkan setiap baris `audit.log`; `ossec.log` juga tidak mencatat tiap baris yang dibaca. Yang terbukti: berkas dipantau terus-menerus, agen aktif, dan alert dari agen mengalir pada jendela r2. Yang **tidak** terbukti: satu pun baris `audit.log` dibaca dan dikirim selama r2. Bukti pendukung (bukan per-baris): `audit.log`→manager hidup 03:18–05:02 pada 12 Des (`80711`/`80705`/`80730`), **sebelum** restart agen 08:52:20; sesudahnya nol.

---

## 3. Status syarat Opsi A (13 Des)

| # | Syarat | Status 13 Des |
|---|---|---|
| i | `wazuh-logtest` pada baris EXECVE **r2** | **TERLAKSANA 12 Des** sebagai eksplorasi (`e93c9d9`): 6 baris → `auditd` → 80700 level 0. Bukan jalur agen→manager |
| ii | hash ruleset default + `ossec.conf` dibekukan & dibandingkan | **SEBAGIAN**: daftar 168 hash ruleset tercatat 12 Des (di berkas logtest), tetapi **post-hoc**, bukan gate pra-ronde |
| iii | penjelasan 60 vs 49 | **DUGAAN-KUAT** (bagian 2.2/2.2b; 11 proses terdaftar); sebab pasti menunggu Reviewer |
| iv | verifikasi isi tar + `sha256sum -c` | **TERKUNCI** (bagian 2.4) |
| v | bukti agen memantau `audit.log` pada r2 | **TERKUNCI (prasyarat rantai operasional)** — `a737ad4`; lihat bagian 2.8. Bukan bukti per-baris |

Konsekuensi: **K-02a = `CLOSED`** atas keputusan Peneliti 13 Des (lingkup pengukuran Opsi A; batas klaim bagian 2.8 dan 0.6). **K-02b tetap `OPEN`**; Opsi B belum dijalankan. Reviewer meninjau 13 Des (`catatan/review_2026-12-13_k02a.md`) dan **mempertahankan `CLOSED`** dengan empat koreksi redaksi (prasyarat, kualifikasi tak-teratribusi, erratum “No entries”, catatan self-hash). **Deviasi tata kelola yang harus dicatat:** syarat ii (hash ruleset) baru **post-hoc** dan syarat iii (60 vs 49) baru **DUGAAN-KUAT**, jadi penutupan ini **bukan** pernyataan bahwa keempat syarat Reviewer sudah terpenuhi; ini keputusan Peneliti. Bila ada dokumen yang menulis “pengiriman `audit.log` terbukti” atau “celah ruleset terbukti oleh 0/10”, status **dibuka kembali** (Reviewer §8).

---

## 4. Teks LEDGER yang sudah ditulis (13 Des)

### 4.1 K-02a — `CLOSED`; K-02b — `OPEN`

> **K-02a (Opsi A):** Terlaksana 12 Des (Fase 3, ruleset default, 490 EXECVE kerja; 0 alert level >= 5; 0/10 strict-mitre; CI Wilson 95% 0–27,8%). Prasyarat rantai operasional terkonfirmasi 13 Des (`a737ad4`): `localfile` audit terpasang; `wazuh-logcollector` memantau `/var/log/audit/audit.log` 08:52:22–06:45:43 tanpa restart; 21 alert PAM agen 001 mengalir (20 di jendela + 1 buffer). Batas: **prasyarat** rantai operasional, **bukan** per-baris (`archives.json` nonaktif); hash ruleset post-hoc. Logtest serial 5563 → `auditd` → 80700 level 0 (eksplorasi). 60 vs 49 = `DUGAAN-KUAT` (11 proses terdaftar). Ditutup atas keputusan Peneliti; Reviewer meninjau 13 Des dan mempertahankan `CLOSED` dengan koreksi redaksi.
> **K-02b (Opsi B):** belum dijalankan; butuh rule hasil E0b dan ronde H0/H1 baru. r2 bukan H0.

### 4.2 K-11b — `OPEN` (tambahan 12 Des, sudah dikoreksi)

> **Tambahan 12 Des 2026:** 03:18:56 empat `ANOM_ABEND` (80711 level 10) termasuk `systemd-journald`, disertai `CONFIG_CHANGE op=set audit_enabled=0 old=1` (80705 level 3); sesudahnya `AVC` masih muncul 04:12–05:02. Polanya **sama** dengan 26 Nov, yang juga memuat `AVC` `20224`–`20227` saat `enabled 0`. Maka yang hilang adalah **keheningan EXECVE/SYSCALL**, bukan keheningan semua tipe record. **Penyebab dan kronologi tetap tidak diketahui**; dilarang menulis "penyebabnya `enabled 0`" sampai K-11 `CLOSED`.

`LEDGER.md` **sudah diperbarui 13 Des**: K-02a → `CLOSED` (keputusan Peneliti), K-02b tetap `OPEN`; K-11b tetap `OPEN` dan tidak berubah.

---

## 5. Koreksi dokumen (kerja K-10 berikutnya)

1. Bab IV: tambah baris **12 Des 2026** di kolom `Baseline` (bukan H0/H1); baris 26 Nov tetap `TERCEMAR-TELEMETRI`.
2. Jangan menggabungkan/menjumlahkan 26 Nov dan 12 Des; kadens (5 dtk vs 250 dtk) dan versi (`v4.14.10-rc2` vs `v4.14.11-rc2`) berbeda.
3. Redaksi hasil: "0 dari 10 iterasi memiliki alert level >= 5 strict-mitre T1059.004 (CI Wilson 95% 0–27,8%)"; bukan "0 alert" (ada 21 alert level 3) dan bukan "celah terbukti".
4. 21 alert PAM agen 001 (10× `5501` + 11× `5502`; 20 sesi `runuser` + 1 penutupan shell `sudo` operator; semua level 3) = artefak harness/operator, **bukan** TP dan **bukan** aktivitas ART. Tujuh PAM + 3× `5402` pada 14:24:33 berada di luar fase (setup).
5. Angka 60 adalah hasil uji manifest 13 dtk di luar ronde, **bukan** ekspektasi per iterasi; angka fase = 490 (49×10). Selisih 60 vs 49 = **DUGAAN-KUAT** (11 proses di §2.2b), bukan TERKUNCI.
6. Catat deviasi lingkungan: restart manager ~14:22; outage 13:28–13:48; kernel 5.15.0-208 (baseline 203); versi 4.14.11-rc2; SSH key target→manager; `manage_agents -e 001`; `rm: missing operand` di `f3_iter*.out` (bukan "nol error").
7. Gate untuk ronde H0/H1: tambah `agent_control -l` sisi manager, hash ruleset gagal-tertutup, dan bukti `audit.log` dibaca (logtest + `ossec.log` agent) — sebagai **usulan**, skrip beku tidak diubah. Bukti `a737ad4` menutup **sebagian** gate ini untuk r2 (konfigurasi + pemantauan + kanal alert), tetapi **bukan** gate per-baris; H0/H1 tetap memerlukan gate yang sama dengan pengukuran yang lebih ketat bila `logall_json` ingin diaktifkan (perubahan konfigurasi manager = keputusan terpisah).
8. K-11b tetap `OPEN`: kejadian 03:18 (journald + `audit_enabled=0`, AVC masih muncul 04:12–05:02) **tidak** boleh ditulis sebagai penyebab. Koreksi redaksi: yang hilang = **keheningan EXECVE/SYSCALL**; pola 26 Nov **sama** (AVC `20224`–`20227` juga ada saat `enabled 0`), bukan berbeda.

---

## 6. Fakta sesi 12 Des 2026 (metode, bukan bukti)

1. `wazuh-manager` macet saat boot (RAID6); dilakukan **Power Off paksa** lalu boot normal; setelah itu agen 001 `Active`.
2. Laptop host restart otomatis (Windows Update); repo utuh (sebelum perubahan catatan ini, `git status` bersih).
3. Target VM tersendat sekitar **9 menit** pada 08:52; `auditctl -s` tetap `enabled 1`.
4. Password SSH/sudo salah beberapa kali karena keyboard: ke target (11 Des) dan ke manager (12 Des, sekali).

Butir 1–4 adalah konteks metode. **Tidak** mengubah status data r2 dan **tidak** dipakai sebagai bukti.

---

## 7. E0b — pembekuan dicabut 13 Des; perancangan dibuka

**Keputusan Peneliti 13 Des:** pembekuan E0b **dicabut**. Perancangan aturan tuning E0b (dan analisis/pengujian offline di host serta dokumentasi rancangan) **resmi dibuka** memakai sampel SYSCALL/EXECVE dari `audit_backup_fase3_20261212_r2.tar.gz`. Batas sesi ini: **tidak** menulis rule final, **tidak** ART, **tidak** scan, **tidak** ronde, **tidak** menyentuh VM. `wazuh-logtest` yang sebenarnya hanya berjalan di manager (VM); untuk sesi ini tidak dilakukan.

Fitur yang **tersedia** di decoder `auditd` (dari logtest serial 5563):

| fitur | sumber | contoh | catatan |
|---|---|---|---|
| `audit.key` | SYSCALL | `exec_detection` | pembeda utama, tersedia |
| `audit.exe` | SYSCALL | `/usr/bin/dash`, `/opt/microsoft/powershell/7/pwsh` | path biner |
| `audit.command` | SYSCALL | `sh`, `pwsh` | `comm`, bukan isi perintah |
| `audit.auid` | SYSCALL | `1001` | targetuser |
| `audit.syscall` | SYSCALL | `59` | execve |

Fitur yang **tidak tersedia**: isi perintah (`a2` heksadesimal tidak menjadi field) dan isi `PROCTITLE` (hanya `audit.id`/`audit.type`). **Konsekuensi:** rule yang hanya memakai `audit.key=exec_detection` akan mengenai **semua** proses ber-key itu — termasuk 49 proses harness per iterasi (sh, hostname, id, sed, ip, cut, base64, rm, …). Pertanyaan desain yang harus dijawab sebelum menulis rule: apakah E0b perlu ekstraksi `a2`/decoder tambahan, atau korelasi dengan fitur lain. **Belum diputuskan.**

**Pertanyaan terbuka untuk Peneliti (13 Des):** E0b dibangun dengan **field SYSCALL bawaan** (`audit.key`, `audit.exe`, `audit.command`, `audit.auid`) atau **ditambah decoder kustom** untuk mengekstrak argumen EXECVE (`a2` hex)?

**Rekomendasi Pembimbing: field bawaan dulu.** Alasan: (a) tidak perlu mengubah decoder → risiko lebih kecil dan lebih mudah dipertahankan; (b) field tersedia sudah terverifikasi lewat logtest; (c) decoder kustom hanya mengekspos `a2` sebagai **hex**, bukan teks — Wazuh tidak melakukan konversi hex→ASCII di decoder, sehingga rule tetap harus mencocokkan pola hex, yang berisiko **overfitting** ke perintah ART tertentu. Konsekuensi yang harus diterima: kombinasi fitur bawaan mungkin **tidak** memisahkan 49 proses harness dari payload ART; bila design-set menunjukkan itu, hasil negatif tersebut **sah** dan menjadi dasar pra-registrasi untuk E0b-2 (decoder kustom) — bukan alasan menulis decoder sekarang.

### 7.1 E0b-1 (13 Des) — rancangan diterima, belum menjadi hasil

Commit `ead9288` memuat `skrip/kandidat_e0b_local_rules.xml` (sha256 `97f5ad18…c560`) dan `bukti/desain_e0b_20261213.txt` (`7fc63a41…f8e6`). Supervisor menerimanya **sebagai rancangan**.

- Angka **“10/10 deteksi 100311”** = **kecocokan design-set** (ambang `frequency=8`/`timeframe=20` dikalibrasi pada r2 yang sama), **bukan recall, bukan hasil**. Jangan menulis “deteksi 100%” atau “terbukti”.
- Margin tipis: latar belakang maksimum **6 kejadian / 20 dtk** vs ambang **8** (75%) — **risiko FP**; diukur per subkelas di H1.
- Rule **belum dipasang** di manager; Langkah B menunggu pemeriksaan Supervisor (`CATATAN_PEMBIMBING_2026-12-13_langkahB_paket.md`).
- Rincian: `CATATAN_PEMBIMBING_2026-12-13_e0b1_rancangan.md`.

---

## 8. Perintah baca-saja butir 4 — TERLAKSANA 13 Des (`a737ad4`)

Perintah di bawah dijalankan di **target-server-01** dan menghasilkan tiga berkas yang dianalisis di bagian 2.8: `ossec_log_agent_20261212.txt`, `_b.txt`, `_c.txt` (masing-masing + sidecar `.sha256`). Semua perintah **read-only** (`ls`, `grep`, `zgrep`, `sha256sum`); tidak ada perubahan konfigurasi atau layanan.

```bash
sudo bash -c '
echo "=== berkas ossec.log ==="
ls -l /var/ossec/logs/ossec.log* 2>&1
echo "=== audit.log / Monitoring / ERROR pada 2026-12-12 14:22-15:05 ==="
for f in /var/ossec/logs/ossec.log*; do
  case "$f" in
    *.gz) zgrep -HnE "audit\.log|Monitoring|ERROR|WARN" "$f" 2>/dev/null ;;
    *)    grep -HnE "audit\.log|Monitoring|ERROR|WARN" "$f" 2>/dev/null ;;
  esac
done | grep -E "2026/12/12 (14:2[2-9]|14:[3-5][0-9]|15:0[0-5])"
'
```

Hasil: tidak ada baris `Monitoring` literal (versi Wazuh ini memakai `1950 Analyzing file:`), dua baris `1950` ditemukan (08:52:22 dan 06:45:43), dan tidak ada ERROR/WARN baca `audit.log` di jendela fase; ERROR yang ada hanya koneksi `agentd` saat manager restart 14:22. Keluaran tersimpan di `bukti/ossec_log_agent_20261212{,_b,_c}.txt` (commit `a737ad4`).
