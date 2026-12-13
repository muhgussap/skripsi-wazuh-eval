# CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md

**Tanggal:** 12 Desember 2026
**Objek:** `bukti/fase3_20261212_r2/**` (Fase 3 T1059.004, ruleset default, 14:24:40–15:05:05) dan percobaan ronde 1 yang gagal.
**Penilaian validitas (verbatim):** `catatan/review_2026-12-12_fase3_r2.md` (Reviewer). Catatan ini **tidak menggantikan** catatan Reviewer; ini catatan Pembimbing, termasuk hitung ulang data mentah di host.

---

## 0. Verdict

1. Data r2 **sah sebagai pengukuran jumlah alert**: 490 EXECVE kerja, 0 alert level >= 5 di jendela fase, 0 TP strict-mitre T1059.004, 0 alert tak teratribusi. Status: **TERKUNCI (pengukuran)**.
2. **K-02 dipecah (keputusan Peneliti, 13 Des) menjadi K-02a (Opsi A) dan K-02b (Opsi B); keduanya tetap `OPEN`.** Opsi B belum dijalankan; Opsi A belum menutup bukti agen membaca `audit.log` pada 14:22–15:05 dan hash ruleset pra-ronde.
3. Angka **60 vs 49 = `DUGAAN-KUAT`** (bagian 2.2/2.2b): angka cocok, tetapi sebab tiap proses tambahan belum dikunci; menunggu Reviewer. Ini **belum** menutup syarat iii.
4. Isi ketiga tar **sudah diperiksa di host**: hash cocok, tidak ada materi kunci. Ini menutup syarat tar/hash.
5. Baris 26 Nov **tetap** `TERCEMAR-TELEMETRI`; r2 adalah **baris baru**, bukan replikasi dan bukan hold-out.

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

Catatan metode: `SYSCALL` execve dengan `uid=1001` per iterasi = **52**; **3** di antaranya tidak memiliki record `EXECVE` pada jendela yang sama (proses pembungkus `runuser`), sehingga hasil predikat = **49**. Ini konsisten dengan laporan `fase_ringkas.tsv` dan bukan data hilang.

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

---

## 3. Status empat syarat Opsi A (usulan Reviewer)

| # | Syarat | Status 12 Des |
|---|---|---|
| i | `wazuh-logtest` pada baris EXECVE **r2** | **TERLAKSANA 12 Des** sebagai eksplorasi (`e93c9d9`): 6 baris → `auditd` → 80700 level 0. Bukan jalur agen→manager; rantai r2 tetap **PENDING** |
| ii | hash ruleset default + `ossec.conf` dibekukan & dibandingkan | **SEBAGIAN**: daftar hash ruleset tercatat 12 Des (di berkas logtest), tetapi **post-hoc** dan belum dibandingkan dengan nilai beku |
| iii | penjelasan 60 vs 49 | **DUGAAN-KUAT** (bagian 2.2/2.2b; 11 proses terdaftar); sebab pasti menunggu Reviewer |
| iv | verifikasi isi tar + `sha256sum -c` | **TERKUNCI** (bagian 2.4) |

Konsekuensi: **K-02a dan K-02b tetap `OPEN`** (keputusan Peneliti, 13 Des). Belum ada dasar untuk `CLOSED`.

---

## 4. Teks LEDGER yang sudah ditulis (13 Des; status tidak dinaikkan)

### 4.1 K-02a / K-02b — `OPEN`

> **K-02a (Opsi A):** Opsi A terlaksana 12 Des (Fase 3, ruleset default, 490 EXECVE kerja; 0 alert level >= 5; 0/10 strict-mitre; CI Wilson 95% 0–27,8%). Logtest serial 5563 → `auditd` → 80700 level 0 (eksplorasi; bukan jalur agen→manager). 60 vs 49 = `DUGAAN-KUAT` (11 proses terdaftar; sebab pasti menunggu Reviewer). Belum: bukti agen membaca `audit.log` 14:22–15:05; hash ruleset pra-ronde.
> **K-02b (Opsi B):** belum dijalankan; butuh rule hasil E0b dan ronde H0/H1 baru. r2 bukan H0.

### 4.2 K-11b — `OPEN` (tambahan 12 Des, sudah dikoreksi)

> **Tambahan 12 Des 2026:** 03:18:56 empat `ANOM_ABEND` (80711 level 10) termasuk `systemd-journald`, disertai `CONFIG_CHANGE op=set audit_enabled=0 old=1` (80705 level 3); sesudahnya `AVC` masih muncul 04:12–05:02. Polanya **sama** dengan 26 Nov, yang juga memuat `AVC` `20224`–`20227` saat `enabled 0`. Maka yang hilang adalah **keheningan EXECVE/SYSCALL**, bukan keheningan semua tipe record. **Penyebab dan kronologi tetap tidak diketahui**; dilarang menulis "penyebabnya `enabled 0`" sampai K-11 `CLOSED`.

`LEDGER.md` **sudah diperbarui 13 Des** (K-02a/K-02b dan K-11b); **status tidak dinaikkan** — keduanya tetap `OPEN`.

---

## 5. Koreksi dokumen (kerja K-10 berikutnya)

1. Bab IV: tambah baris **12 Des 2026** di kolom `Baseline` (bukan H0/H1); baris 26 Nov tetap `TERCEMAR-TELEMETRI`.
2. Jangan menggabungkan/menjumlahkan 26 Nov dan 12 Des; kadens (5 dtk vs 250 dtk) dan versi (`v4.14.10-rc2` vs `v4.14.11-rc2`) berbeda.
3. Redaksi hasil: "0 dari 10 iterasi memiliki alert level >= 5 strict-mitre T1059.004 (CI Wilson 95% 0–27,8%)"; bukan "0 alert" (ada 21 alert level 3) dan bukan "celah terbukti".
4. 21 alert = artefak harness/operator, **bukan** TP dan **bukan** aktivitas ART.
5. Angka 60 adalah hasil uji manifest 13 dtk di luar ronde, **bukan** ekspektasi per iterasi; angka fase = 490 (49×10). Selisih 60 vs 49 = **DUGAAN-KUAT** (11 proses di §2.2b), bukan TERKUNCI.
6. Catat deviasi lingkungan: restart manager ~14:22; outage 13:28–13:48; kernel 5.15.0-208 (baseline 203); versi 4.14.11-rc2; SSH key target→manager; `manage_agents -e 001`; `rm: missing operand` di `f3_iter*.out` (bukan "nol error").
7. Gate untuk ronde H0/H1: tambah `agent_control -l` sisi manager, hash ruleset gagal-tertutup, dan bukti `audit.log` dibaca (logtest + `ossec.log` agent) — sebagai **usulan**, skrip beku tidak diubah.
8. K-11b tetap `OPEN`: kejadian 03:18 (journald + `audit_enabled=0`, AVC masih muncul 04:12–05:02) **tidak** boleh ditulis sebagai penyebab. Koreksi redaksi: yang hilang = **keheningan EXECVE/SYSCALL**; pola 26 Nov **sama** (AVC `20224`–`20227` juga ada saat `enabled 0`), bukan berbeda.

---

## 6. Fakta sesi 12 Des 2026 (metode, bukan bukti)

1. `wazuh-manager` macet saat boot (RAID6); dilakukan **Power Off paksa** lalu boot normal; setelah itu agen 001 `Active`.
2. Laptop host restart otomatis (Windows Update); repo utuh (sebelum perubahan catatan ini, `git status` bersih).
3. Target VM tersendat sekitar **9 menit** pada 08:52; `auditctl -s` tetap `enabled 1`.
4. Password SSH/sudo salah beberapa kali karena keyboard: ke target (11 Des) dan ke manager (12 Des, sekali).

Butir 1–4 adalah konteks metode. **Tidak** mengubah status data r2 dan **tidak** dipakai sebagai bukti.

---

## 7. E0b di atas kertas (belum menulis rule)

**Keputusan Peneliti 13 Des:** E0b mulai dirancang **di atas kertas**; **tidak** menulis rule dan **tidak** logtest baru sebelum bukti butir 8 selesai.

Fitur yang **tersedia** di decoder `auditd` (dari logtest serial 5563):

| fitur | sumber | contoh | catatan |
|---|---|---|---|
| `audit.key` | SYSCALL | `exec_detection` | pembeda utama, tersedia |
| `audit.exe` | SYSCALL | `/usr/bin/dash`, `/opt/microsoft/powershell/7/pwsh` | path biner |
| `audit.command` | SYSCALL | `sh`, `pwsh` | `comm`, bukan isi perintah |
| `audit.auid` | SYSCALL | `1001` | targetuser |
| `audit.syscall` | SYSCALL | `59` | execve |

Fitur yang **tidak tersedia**: isi perintah (`a2` heksadesimal tidak menjadi field) dan isi `PROCTITLE` (hanya `audit.id`/`audit.type`). **Konsekuensi:** rule yang hanya memakai `audit.key=exec_detection` akan mengenai **semua** proses ber-key itu — termasuk 49 proses harness per iterasi (sh, hostname, id, sed, ip, cut, base64, rm, …). Pertanyaan desain yang harus dijawab sebelum menulis rule: apakah E0b perlu ekstraksi `a2`/decoder tambahan, atau korelasi dengan fitur lain. **Belum diputuskan.**

---

## 8. Perintah baca-saja untuk butir 4 (SIAP; BELUM DIJALANKAN — kirim ke Supervisor dulu)

Dijalankan di **target-server-01** (agent), setelah disetujui Supervisor. Membaca `ossec.log` agent dan berkas rotasinya; tidak menulis apa pun.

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

Yang dicari: baris `Monitoring ... /var/log/audit/audit.log` dan ketiadaan `ERROR`/`WARN` baca pada jendela itu. Keluaran disimpan ke `bukti/ossec_log_agent_20261212.txt` setelah disetujui.
