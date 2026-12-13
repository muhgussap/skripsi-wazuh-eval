# CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md

**Tanggal:** 12 Desember 2026
**Objek:** `bukti/fase3_20261212_r2/**` (Fase 3 T1059.004, ruleset default, 14:24:40–15:05:05) dan percobaan ronde 1 yang gagal.
**Penilaian validitas (verbatim):** `catatan/review_2026-12-12_fase3_r2.md` (Reviewer). Catatan ini **tidak menggantikan** catatan Reviewer; ini catatan Pembimbing, termasuk hitung ulang data mentah di host.

---

## 0. Verdict

1. Data r2 **sah sebagai pengukuran jumlah alert**: 490 EXECVE kerja, 0 alert level >= 5 di jendela fase, 0 TP strict-mitre T1059.004, 0 alert tak teratribusi. Status: **TERKUNCI (pengukuran)**.
2. **K-02 belum boleh ditutup.** Opsi B (H0 vs H1) belum dijalankan; dua syarat Opsi A juga belum: `wazuh-logtest` pada baris r2 dan hash ruleset default yang dibekukan. Status K-02: **tetap OPEN**.
3. Angka **60 vs 49 sudah dapat dijelaskan** dari data mentah (bagian 2.2). Ini menutup satu dari empat syarat yang diminta Reviewer.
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

### 2.2 60 vs 49 — TERKUNCI (bukan kontradiksi)

Jendela uji manifest 13 dtk (`1797050347`–`1797050360`) dihitung ulang dengan predikat yang sama:

| metrik | hasil hitung ulang | dilaporkan |
|---|---|---|
| `EXECVE` unik | 68 | 68 |
| `SYSCALL` execdet | 71 | 71 |
| `SYSCALL` `uid=1001` | 63 | — |
| `execve_kerja` (irisan) | **60** | **60** |

Jadi 60 **bukan** ekspektasi per iterasi. Selisih 60 vs 49 = **11 execve `uid=1001` tambahan** di jendela uji di luar ronde; `date`, `timeout`, `sudo`, `head`, `sleep` hanya muncul di jendela itu, tidak di iterasi fase yang dijalankan lewat pembungkus `runuser`. Tiga serial pembungkus tanpa `EXECVE` ada di kedua jendela (63−60 = 3; 52−49 = 3).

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
| iii | penjelasan 60 vs 49 | **TERKUNCI** (bagian 2.2) |
| iv | verifikasi isi tar + `sha256sum -c` | **TERKUNCI** (bagian 2.4) |

Konsekuensi: **K-02 tetap `OPEN`**. Belum ada dasar untuk `CLOSED` maupun `DUGAAN-KUAT` untuk keseluruhan K-02.

---

## 4. Usulan teks LEDGER (BELUM ditulis; untuk Supervisor & Peneliti)

### 4.1 K-02 — usulan: tetap `OPEN`

> **Status:** `OPEN`. **Bukti:** `bukti/fase3_20261212_r2/**`; `bukti/wazuh_logtest_r2_20261212.txt`; `bukti/logtest_input_r2_5563_20261212.txt`; `catatan/review_2026-12-12_fase3_r2.md`; `CATATAN_PEMBIMBING_2026-12-12_fase3_r2.md`. **Catatan 12 Des:** Opsi A terlaksana (Fase 3, ruleset default, 490 EXECVE kerja; 0 alert level >= 5; 0/10 strict-mitre; CI Wilson 95% 0–27,8%). Verifikasi: logtest serial 5563 → decoder `auditd` → rule 80700 level 0 (eksplorasi, bukan jalur agen→manager); 60 vs 49 terjelaskan; tar + hash terverifikasi. **Belum:** Opsi B (H0 vs H1), bukti jalur baca `audit.log` pada r2, dan ruleset hash pra-ronde yang dibandingkan. Rantai r2 tetap **PENDING**.

Catatan: pecah menjadi **K-02a** (Opsi A) dan **K-02b** (Opsi B) hanya bila Peneliti setuju; jangan menaikkan seluruh K-02 ke `DUGAAN-KUAT`.

### 4.2 K-11b — usulan: tetap `OPEN` (tambahan 12 Des)

> **Tambahan 12 Des 2026:** 03:18:56 empat `ANOM_ABEND` (rule 80711 level 10) termasuk `systemd-journald`, disertai `CONFIG_CHANGE op=set audit_enabled=0 old=1` (rule 80705 level 3). Setelah itu record `AVC` **masih muncul** 04:12–05:02 (`location=/var/log/audit/audit.log`). Maka `enabled 0` saja **tidak** menjelaskan keheningan total; perilaku berbeda dari 26 Nov (satu AVC 16:20:31 lalu nol record sampai 23:33). **Penyebab dan kronologi tetap tidak diketahui**; dilarang menulis "penyebabnya `enabled 0`" sampai K-11 `CLOSED`. Status: `OPEN`.

Saya **belum** mengubah `LEDGER.md` pada 13 Des.

---

## 5. Koreksi dokumen (kerja K-10 berikutnya)

1. Bab IV: tambah baris **12 Des 2026** di kolom `Baseline` (bukan H0/H1); baris 26 Nov tetap `TERCEMAR-TELEMETRI`.
2. Jangan menggabungkan/menjumlahkan 26 Nov dan 12 Des; kadens (5 dtk vs 250 dtk) dan versi (`v4.14.10-rc2` vs `v4.14.11-rc2`) berbeda.
3. Redaksi hasil: "0 dari 10 iterasi memiliki alert level >= 5 strict-mitre T1059.004 (CI Wilson 95% 0–27,8%)"; bukan "0 alert" (ada 21 alert level 3) dan bukan "celah terbukti".
4. 21 alert = artefak harness/operator, **bukan** TP dan **bukan** aktivitas ART.
5. Angka 60 adalah hasil uji manifest 13 dtk di luar ronde, **bukan** ekspektasi per iterasi; angka fase = 490 (49×10).
6. Catat deviasi lingkungan: restart manager ~14:22; outage 13:28–13:48; kernel 5.15.0-208 (baseline 203); versi 4.14.11-rc2; SSH key target→manager; `manage_agents -e 001`; `rm: missing operand` di `f3_iter*.out` (bukan "nol error").
7. Gate untuk ronde H0/H1: tambah `agent_control -l` sisi manager, hash ruleset gagal-tertutup, dan bukti `audit.log` dibaca (logtest + `ossec.log` agent) — sebagai **usulan**, skrip beku tidak diubah.
8. K-11b tetap `OPEN`: kejadian 03:18 (journald + `audit_enabled=0`, AVC masih muncul 04:12–05:02) **tidak** boleh ditulis sebagai penyebab.

---

## 6. Fakta sesi 12 Des 2026 (metode, bukan bukti)

1. `wazuh-manager` macet saat boot (RAID6); dilakukan **Power Off paksa** lalu boot normal; setelah itu agen 001 `Active`.
2. Laptop host restart otomatis (Windows Update); repo utuh (sebelum perubahan catatan ini, `git status` bersih).
3. Target VM tersendat sekitar **9 menit** pada 08:52; `auditctl -s` tetap `enabled 1`.
4. Password SSH/sudo salah beberapa kali karena keyboard: ke target (11 Des) dan ke manager (12 Des, sekali).

Butir 1–4 adalah konteks metode. **Tidak** mengubah status data r2 dan **tidak** dipakai sebagai bukti.

---

## 7. Satu pertanyaan untuk Peneliti

**Apakah r2 (design-set) mulai dipakai merancang rule E0b sekarang, atau menunggu keputusan K-02?**

**Rekomendasi Pembimbing: tunggu keputusan K-02.** Alasan: (a) K-02 masih `OPEN` dan Supervisor belum membaca; (b) r2 masih berstatus *calon* design-set — jalur “agent membaca `audit.log` pada 14:24–15:05” belum terbukti, sehingga FN 0/10 belum boleh dijadikan dasar tunggal; (c) menunggu tidak menghilangkan apa pun: r2 tetap tidak boleh menjadi H0, dan H0/H1 tetap ronde baru. Bila Peneliti ingin maju sebelum keputusan, batasi pada **daftar fitur E0b di atas kertas** (dari field SYSCALL yang terlihat: `audit.key`, `audit.exe`, `audit.command`, `audit.auid`, `audit.syscall`) — **tanpa** menulis rule, tanpa logtest baru, tanpa ronde.
