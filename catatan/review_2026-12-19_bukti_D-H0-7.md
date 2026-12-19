# review_2026-12-19_bukti_D-H0-7.md — Penilaian Paket Bukti `bukti/H0_18des_D-H0-7/` (Kesiapan Penutupan D-H0-7 dan Kelengkapan Bukti Fase 2)

**Tanggal:** 19 Desember 2026
**Penulis:** Reviewer (subagent read-only; tanpa akses VM)
**Lingkup:** `bukti/H0_18des_D-H0-7/` (5 berkas + `SHA256SUMS.txt`), `catatan/review_2026-12-19_D-H0-7.md` (review saya sebelumnya), `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`, `BAHAN_SALINAN_H0_18DES_20261219.md`, `USULAN_RONDE_H0_2026-12-18.md` §5/§5a, `PRAREGISTRASI_H0_2026-12-18.md` §5/§5.1, `LEDGER.md`, `SINKRON_PENULISAN.md`, `skrip/ronde_v3.sh`, `H0_arsip_20261218/` (CATATAN_DEVIASI, eval, 5 sidecar `.sha256`).
**Sifat:** catatan review. **Tidak** menyunting berkas lain, **tidak** menutup item ledger, **tidak** mengeksekusi perintah di VM.
**Batas alat:** shell **ditolak** di sesi ini (`Permission denied: shell`), jadi **SHA-256 tidak dapat saya hitung ulang**. Semua temuan yang bergantung pada perhitungan hash ditandai `[VERIFIKASI]`. Aritmetika (epoch→waktu, durasi, CI Wilson) saya hitung manual dan saya tunjukkan caranya.

---

## 0. Verdict ringkas

| # | Pertanyaan | Verdict |
|---|---|---|
| 1 | Syarat bukti untuk menutup **D-H0-7** sudah terpenuhi? | **Secara teknis: YA. Secara prosedural: BELUM** — dua langkah administratif tersisa: (b) `eval_H0_lengkap_20261219.txt` (+`.sha256`) dan `CATATAN_DEVIASI_H0_20261219.md` masih di `H0_arsip_20261218/` (root), **bukan** di `bukti/`; (c) `LEDGER.md` **belum punya baris D-H0-7**. Tidak ada lagi bukti teknis yang kurang. Teks baris usulan ada di §2. |
| 2 | Syarat bukti **Fase 2 (BENIGN)** 18 Des sudah cukup terlihat di paket? | **Sebagian — jauh lebih baik dari sebelumnya, belum lengkap.** Yang **ada**: `[AMBANG-V3] fase=2 … hasil=LULUS`, `preflight 19/19`, `kelas_benign.tsv`, potongan `ossec.conf.M6` (`logall_json=yes`). Yang **belum ada**: M4 `local_rules_TIDAK_ADA` **dengan `sudo`**, kanari **K1**, baris `[TELEMETRI]` per iterasi, **15 baris alert** Fase 2 (hanya ada di `eval` root), `markers_v3.tsv`/`jendela.tsv` mentah. Rincian §3. |
| 3 | E-FP-311, CI Wilson subkelas, dan deklarasi parser `jendela.tsv` cukup untuk pra-registrasi? | **Angkanya benar** (saya hitung manual: 0/5 → 0,0–43,4%; 5/5 → 56,6–100,0%). **Deklarasi parser belum cukup**: `jendela.tsv` hanya berisi jendela+telemetri, **tidak** berisi alert; perlu 8 butir tambahan (§4). Untuk H0 18 Des deklarasi ini **post-hoc** (tidak boleh masuk `PRAREGISTRASI` yang beku). |
| 4 | Klaim di `CATATAN_PEMBIMBING…D-H0-7.md` dan `BAHAN_SALINAN…` sesuai bukti? | **Ya, hampir seluruhnya cocok** — termasuk koreksi zona waktu (10:15 UTC = 18:15 WITA) dan catatan *reuse* serial auditd. **Tidak ada klaim yang melebihi bukti secara material.** Dua koreksi redaksi kecil + dua butir `[VERIFIKASI]` (§5). |

**Ringkas satu kalimat:** paket ini **sudah cukup** untuk membuktikan fakta D-H0-7 (Fase 3 18 Des dijalankan tanpa `--art-manifest`); yang tersisa bukan bukti, melainkan **penempatan berkas** dan **baris ledger**. Fase 2 **belum** boleh ditulis "valid" tanpa kualifikasi karena tiga bukti gate masih di luar paket.

---

## 1. Fakta yang saya verifikasi sendiri (bukan ringkasan)

### 1.1 Provenance Fase 3 — inti D-H0-7

| Fakta | Bukti di paket | Status |
|---|---|---|
| `[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=10` | `01_fase3_provenance.txt:2` (baris 105 `bukti_ronde_v3.txt`) | **terlihat langsung** |
| `[AMBANG-V3] fase=3 iterasi=10 execve_kerja_serial=32 execve_serial_total=446 execdet_serial=496 syarat_min=10 hasil=LULUS` | `01:3` (baris 147) | **terlihat langsung** |
| `fase_ringkas.tsv` = `3 10 32 446 496 10 LULUS` | `01:10` | **terlihat langsung** |
| 10 perintah `.cmd` = array `SUBTES` lokal (`bash -c 'printf ART-T1059-004-1'`, `ls -la /tmp`, …) | `01:12–31` | **terlihat langsung**; saya cocokkan dengan `ronde_v3.sh:809–820` (sesi sebelumnya) dan dengan `eval_H0_lengkap…:31–60` |
| Invokasi tanpa `--art-manifest`: `EXECVE msg=audit(1797601543.916:3624)` `argc=14` | `03_execve_3614_3620_3624.txt:15` | **terlihat langsung** |
| Serial `3614` (`argc=17`) dan `3620` (`argc=16`) juga **tanpa** `--art-manifest` (memuat `RONDE_V3_HARAP_RULES_SHA=TIDAK_ADA`, bukan `RONDE_V3_ART_MANIFEST`) | `03:3, 9` | **terlihat langsung** |
| Sesi Fase 3 berakhir normal: `[AKHIR] sesi=20261218T214543 waktu=2026-12-18T22:24:37+08:00 mode=PRODUKSI` | `01:4` | **terlihat langsung** |

**Cek aritmetika yang saya lakukan (manual):**
- Epoch `1797601543` = `2026-12-18T13:45:43Z` = **21:45:43 WITA** → cocok persis dengan label `sesi=20261218T214543` di `01:4` dan dengan `[AKHIR]` Fase 3. Artinya rekaman EXECVE `3624` memang **detik pertama** Fase 3, bukan peristiwa lain.
- `[AKHIR] sesi=20261218T214543` → `22:24:37` = durasi **38 mnt 54 dtk**; Fase 2 (`20:35:26` → `21:22:24`) = **46 mnt 58 dtk**; jeda antar fase = **23 mnt 19 dtk** (konsisten dengan flush/restart + 60 dtk, `[VERIFIKASI]` isinya dari `H0_mgr_evidence`).
- `01` memuat **31 entri** `SHA256SUMS.txt` internal (baris 33–63); 1 di antaranya `bukti_ronde_v3.txt` (self), sisanya **30 artefak** — **cocok** dengan klaim `CATATAN_DEVIASI` §Deviasi 2 ("seluruh 30 berkas data artefak Fase 3 lainnya `OK`").

### 1.2 Fase 2 — apa yang benar-benar ada di paket

| Fakta | Bukti | Status |
|---|---|---|
| `[AMBANG-V3] fase=2 iterasi=10 execve_kerja_serial=85 execve_serial_total=697 execdet_serial=922 syarat_min=10 hasil=LULUS` | `02_fase2_ringkasan.txt:2` (baris 146) | **ADA** — ini menutup sebagian syarat saya sebelumnya |
| `[AKHIR] … waktu=2026-12-18T21:22:24+08:00 mode=PRODUKSI` + `fase_ringkas.tsv` `2 10 85 697 922 10 LULUS` | `02:3–6, 11` | **ADA** |
| `preflight(fase\|diperiksa\|lulus\|gagal\|lewat): 2 19 19 0 0` | `02:7, 9` | **ADA** (tapi lihat §1.4: gate `ruleset_manager` di dalamnya vakum) |
| `kelas_benign.tsv`: iter 1–5 `B_murni`, 6–10 `B_near_miss`, dengan epoch t0 | `02:13–22` | **ADA** |
| `ossec.conf.M6` memuat `<logall_json>yes</logall_json>` (dan `<logall>no</logall>`) | `04:4–6` | **ADA sebagian** (tanpa hash, tanpa timestamp, tanpa M8 pasca-restart) |
| `[MULAI]` fase, `[SELESAI] kode=0`, `[TELEMETRI]` per iterasi | — | **TIDAK ADA** di paket |
| M4 `local_rules_TIDAK_ADA` **dengan `sudo`** | — | **TIDAK ADA** |
| Kanari **K1** (`kanari_H0`: logger + EXECVE + `exec_detection` ≤60 dtk) | — | **TIDAK ADA** |
| 15 baris alert level ≥5 Fase 2 (5× `5503`, 10× `5760`) + `iter_hit_non_strict=[6..10]` | hanya di `H0_arsip_20261218/eval_H0_lengkap_20261219.txt:67–90` | **TIDAK ADA di `bukti/`** |
| `markers_v3.tsv` / `jendela.tsv` mentah | hanya hash-nya (`01:35–36`) | **TIDAK ADA** |

**Cek aritmetika yang saya lakukan:** epoch `kelas_benign.tsv` iter 6 = `1797598621` = `20:57:01 WITA`; alert Fase 2 pertama bertanda `ep=1797598622.71` = `20:57:02,71` (`eval:69`) → **jatuh 1,7 dtk setelah t0 iter 6**. Ini **cross-check independen** bahwa kolom epoch di `kelas_benign.tsv` memang `t0` jendela `jendela.tsv` dan atribusi alert konsisten. Hal yang sama berlaku untuk iter 7–10 (`1797598977`, `1797599331`, `1797599686`, `1797600040` vs t0 `1797598975`, `1797599329`, `1797599684`, `1797600038`) — semuanya jatuh **di dalam** jendela yang benar.

### 1.3 Dua alert di luar jendela

`04:2–3` memuat kedua baris JSON. Terukur: `timestamp` `2026-12-18T18:15:44.086+0800`; `agent.id=000`; `location=journald`; rule `5503` (PAM) + `5760` (sshd); `full_log` berstempel `Dec 18 10:15:42`/`10:15:43`; `rhost=192.168.56.1`; `user=wazuhadmin`.

**Cek:** `10:15:42 UTC` + 8 jam = `18:15:42 WITA` → sesuai `timestamp` `+0800`. Jarak ke Fase 2 (`20:35:26`) = **2 jam 19 mnt 42 dtk**. **Kedua alert berasal dari manager (`agent 000`), bukan target, dan terjadi sebelum ronde dimulai** — jadi keduanya **di luar** rentang sesi, bukan "alert tak teratribusi di dalam jendela". Klaim `CATATAN_PEMBIMBING:22` dan `BAHAN_SALINAN:23` **akurat**.

### 1.4 Dua hal struktural yang harus ikut dicatat (temuan baru)

**(i) Gate `ruleset_manager` di dalam `preflight 19/19` bersifat vakum.** `ronde_v3.sh:589–594` menjalankan `ssh … 'sha256sum /var/ossec/etc/rules/local_rules.xml 2>/dev/null || echo TIDAK_ADA'` — **tanpa `sudo`**. Bila `local_rules.xml` ada tetapi tidak terbaca oleh `wazuhadmin`, keluarannya **juga** `TIDAK_ADA`. Karena itu `preflight 19/19 lulus` **tidak** membuktikan "ruleset default". Ini persis alasan saya meminta **M4 dengan `sudo`**, dan syarat itu **masih belum terpenuhi**.

**(ii) Hash internal `bukti_ronde_v3.txt` akan selalu `FAILED` bila diverifikasi ulang.** `01:33` mencantumkan `ef2d9a70…86d3  …/bukti_ronde_v3.txt`, tetapi `hash_artefak()` dipanggil di `ronde_v3.sh:1087`, **sebelum** footer `[INTEGRITAS]`/`[ARSIP]`/`[SELESAI]` ditulis (`1088–1095`). Jadi hash itu adalah hash **berkas sebelum footer**. **Jangan "memperbaiki" hash** dan jangan menganggapnya manipulasi; ini cacat metode yang sudah tercatat (`CATATAN_DEVIASI` §Deviasi 2; `review_2026-12-12_fase3_r2.md:126`). Konsekuensi praktis: verifikasi `sha256sum -c` atas paket H0 **pasti** gagal pada satu berkas itu saja.

---

## 2. Q1 — Kesiapan penutupan D-H0-7 dan teks baris `LEDGER.md`

### 2.1 Status tiga syarat (review 19 Des §4.1)

| Syarat | Status | Catatan |
|---|---|---|
| (a) `[FASE] subtes_sumber=daftar_lokal_bukan_art`, `f3_iter1.cmd`, `execve_kerja=32`, EXECVE `3624` disalin ke `bukti/H0_18des_D-H0-7/` + sidecar | **TERPENUHI** | 01 (provenance + 10 `.cmd` + `fase_ringkas.tsv`), 03 (3 EXECVE), `SHA256SUMS.txt` (5 baris). Bonus: `05_arsip_induk_sha256.txt`. |
| (b) `eval_H0_lengkap_20261219.txt` + `CATATAN_DEVIASI_H0_20261219.md` punya jalur yang sah | **BELUM** | Keduanya masih di `H0_arsip_20261218/` (root). Aturan dua jalur `LEDGER.md:5` menuntut `bukti/...`. |
| (c) "H0 percobaan pertama (cacat); belum ada H0 sah" tercatat | **SEBAGIAN** | `SINKRON_PENULISAN.md:56` sudah benar; `LEDGER.md` **belum punya baris D-H0-7**. |

**Kesimpulan:** tidak ada lagi **bukti teknis** yang kurang untuk fakta D-H0-7. Yang kurang hanya **(b) penempatan** dan **(c) baris ledger**. Keduanya pekerjaan Peneliti/Pembimbing, bukan pengukuran baru.

### 2.2 Tindakan minimum sebelum `CLOSED`

1. **Peneliti** menyalin ke `bukti/H0_18des_D-H0-7/`: `eval_H0_lengkap_20261219.txt` + `eval_H0_lengkap_20261219.txt.sha256`, dan `CATATAN_DEVIASI_H0_20261219.md`; lalu **memperbarui** `SHA256SUMS.txt` (7 baris) dan mencatat tanggal pembaruan. Arsip root **tidak dihapus** (jangan menimpa/memindahkan yang lama).
2. **Pembimbing** menambahkan baris D-H0-7 di `LEDGER.md` dengan teks §2.3 dan menyatakan `CLOSED` **setelah** langkah 1 selesai.
3. **Jangan** menutup K-02b bersamaan; K-02b tetap `OPEN` sampai H0′ dan H1 ada (lihat §7).

### 2.3 Usulan teks baris `LEDGER.md` (untuk ditulis Pembimbing — saya tidak menyunting `LEDGER.md`)

> | D-H0-7 | **Deviasi ronde H0 percobaan pertama 18 Des 2026: Fase 3 dijalankan TANPA `--art-manifest`, sehingga label "H0 Fase 3" TIDAK SAH.** Terukur: `[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=10`; `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'` (10 `.cmd` = array `SUBTES` `ronde_v3.sh:809–820`); `[AMBANG-V3] fase=3 iterasi=10 execve_kerja_serial=32 … hasil=LULUS` (pembanding B12 = 490; gate skrip hanya menuntut ≥10 — `ronde_v3.sh:1044`, jadi 32 pun `LULUS`); invokasi terekam `type=EXECVE msg=audit(1797601543.916:3624)` `argc=14` **tanpa** `--art-manifest` (serial `3614`/`3620` juga tidak); sesi berakhir normal `[AKHIR] sesi=20261218T214543 … 22:24:37+08:00`. **Batas klaim:** yang tidak sah adalah **label H0 Fase 3**, bukan datanya — 0/10 Fase 3 18 Des adalah **observasi sah untuk beban kerja daftar lokal** pada ruleset default dan **bukan hasil H0**; angka itu **tidak** dipakai untuk skor H0/H1, **tidak** digabung dengan B12/r2, dan **tidak** boleh disebut "konfirmasi r2" (beban kerja beda ~15×: 32 vs 490 EXECVE); **sebab** hilangnya argumen **tidak diketahui** dan tidak ditebak; mekanisme *shadowing* auditd `T1059_*` tetap `[VERIFIKASI]`; item ini **tidak** membatalkan Fase 2 (BENIGN) 18 Des maupun temuan `audit.key=exec_detection`. **Keputusan Peneliti 19 Des 2026:** H0 diulang penuh (Opsi B) dengan `--art-manifest` + gate `USULAN_RONDE` §5a.1/§5a.2; `PRAREGISTRASI_H0_2026-12-18.md` tetap beku; K-02b tetap `OPEN`. | Peneliti | CLOSED | `bukti/H0_18des_D-H0-7/01_fase3_provenance.txt`; `bukti/H0_18des_D-H0-7/03_execve_3614_3620_3624.txt`; `bukti/H0_18des_D-H0-7/SHA256SUMS.txt`; `bukti/H0_18des_D-H0-7/05_arsip_induk_sha256.txt`; `bukti/H0_18des_D-H0-7/eval_H0_lengkap_20261219.txt` (+`.sha256`); `bukti/H0_18des_D-H0-7/CATATAN_DEVIASI_H0_20261219.md`; `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md`; `catatan/review_2026-12-19_D-H0-7.md`; `catatan/review_2026-12-19_bukti_D-H0-7.md` |

Catatan redaksi untuk Pembimbing: baris ini **sengaja** memuat "bukan hasil H0" dan "tidak digabung", karena keduanya adalah kesalahan yang paling mudah terulang saat menulis Bab IV.

---

## 3. Q2 — Kelengkapan syarat bukti Fase 2 (BENIGN) 18 Des

### 3.1 Syarat saya sebelumnya vs isi paket

| # | Syarat (review 19 Des §Q2) | Ada di paket? | Penilaian |
|---|---|---|---|
| 1 | `[AMBANG-V3] fase=2 … hasil=LULUS` | **YA** (`02:2`) | **Terpenuhi.** Nilai `execve_kerja_serial=85` + `execdet_serial=922` menunjukkan telemetri hidup sepanjang fase. |
| 1b | `[TELEMETRI]` per iterasi (`audit_enabled=1`, `lost=0`, `agen=active`, `status=OK`) | **TIDAK** | **Substansinya tertutup, buktinya tidak.** Skrip **abort keras** bila `audit_enabled!=1` (`1009`), `lost` naik (`1014`), jam mundur (`1019`), agen tidak `active` (`1024`), atau **satu** iterasi tanpa EXECVE (`MAKS_KOSONG=1`, `101`/`1029`). Fase 2 selesai 10 iterasi + `[AKHIR] mode=PRODUKSI` ⇒ **tidak ada satu pun kondisi itu terjadi**. Tetapi untuk arsip, baris `[TELEMETRI]` (`ronde_v3.sh:1005`) tetap **seyognya** disalin. |
| 2 | M4 `local_rules_TIDAK_ADA` **dengan `sudo`** | **TIDAK** | **Belum terpenuhi, dan tidak tergantikan.** `preflight 19/19` memuat `ruleset_manager` yang **vakum** (§1.4-i). |
| 3 | State `logall_json` saat Fase 2 | **SEBAGIAN** (`04:5–6`) | Potongan `ossec.conf.M6` menunjukkan `logall_json=yes`; hash `2a5ce511…` dan rollback `23:23:04` → `b1ec87f4…` hanya ada sebagai **teks** di `CATATAN_DEVIASI` §Deviasi 1, bukan keluaran mentah. Perlu: hash M6 + M8 (pasca-restart) sebagai baris mentah. |
| 4 | Penjelasan 2 alert `18:15:44` | **YA** (`04:2–3`) | **Terpenuhi** — teridentifikasi sebagai login gagal SSH `wazuhadmin` **di manager** dari `192.168.56.1`, 2:19:42 sebelum Fase 2. |
| 5 | Kanari **K1** | **TIDAK** | **Belum terpenuhi.** Tanpa K1 tidak ada bukti bahwa jalur agen→manager hidup **pada hari itu** sebelum ronde. |
| 6 | Deklarasi parser | **TIDAK** | `CATATAN_DEVIASI` §Deviasi 6 hanya menyebut "memakai parser `jendela.tsv`"; **tidak** ada nama/skrip/hash/padding (§4). |
| 7 | E-FP-311 + CI subkelas | **TIDAK** di paket | Angka & CI benar (§4), tetapi belum ditulis di dokumen mana pun yang saya baca. |
| 8 | 15 baris alert Fase 2 (bukti FPR 5/10) | **TIDAK** di `bukti/` | Hanya di `eval_H0_lengkap…:67–90` (root). **Ini bukti inti FPR Fase 2** dan belum berjalur `bukti/`. |

### 3.2 Verdict Fase 2

**Fase 2 18 Des boleh ditulis "valid sebagai pengukuran fase BENIGN" hanya dengan kualifikasi**, dan **belum** boleh ditulis "valid" polos (seperti di `CATATAN_PEMBIMBING:33`). Tiga bukti yang masih di luar paket — **M4 (sudo)**, **K1**, dan **salinan `eval` + baris alert** — adalah bukti yang **mudah** disalin (semua sudah ada di arsip). Tidak perlu pengukuran baru.

**Tambahan penting (jangan diabaikan):** Fase 2 valid **tidak** membuat ronde H0 sah. `SINKRON_PENULISAN.md:56` sudah benar; pertahankan.

### 3.3 Yang perlu disalin (usul konkret, Peneliti)

1. `H0_mgr_evidence_…tar.gz` → keluaran **M4** (`local_rules_TIDAK_ADA` dengan `sudo`), hash `ossec.conf` **M6** dan **M8** → `bukti/H0_18des_D-H0-7/06_m4_ruleset_logall.txt`.
2. Keluaran **K1** (`kanari_H0`: baris logger + EXECVE + `exec_detection` di `archives.json` ≤60 dtk) → `bukti/H0_18des_D-H0-7/07_kanari_K1.txt`.
3. `eval_H0_lengkap_20261219.txt` + `.sha256` + `CATATAN_DEVIASI_H0_20261219.md` → ke folder yang sama (§2.2).
4. `[TELEMETRI]` 10 baris Fase 2 (dan `[MULAI]`) dari `H0_fase2_20261218.tar.gz` → `bukti/H0_18des_D-H0-7/08_fase2_telemetri.txt`.
5. `markers_v3.tsv` + `jendela.tsv` Fase 2 (dan Fase 3) → `bukti/H0_18des_D-H0-7/09_jendela_markers/` (agar hash di `01:35–36` punya isi yang dapat diaudit).

Setelah 1–5 masuk, Fase 2 dapat naik ke "valid sebagai pengukuran fase" tanpa kualifikasi tambahan.

---

## 4. Q3 — E-FP-311, CI Wilson subkelas, dan deklarasi parser

### 4.1 E-FP-311 = 0 secara konstruksi (angka & label)

| Subkelas | Unit | Alert `100311` | E-FP-311 | CI Wilson 95% (n=5) |
|---|---|---|---|---|
| `B_murni` (iter 1–5) | 5 | 0 | **0/5** | **0,0–43,4%** |
| `B_near_miss` (iter 6–10) | 5 | 0 | **0/5** | **0,0–43,4%** |

**Wajib menempel:** "H0 = 0 **secara konstruksi** karena rule `100311` tidak ada pada ruleset default; angka 0 ini **bukan bukti** apa pun dan **tidak boleh** dipakai sebagai dasar klaim peningkatan" (`PRAREGISTRASI` §5.2 butir 2, §5.3 butir 4).

### 4.2 CI Wilson 95% subkelas Fase 2 — saya hitung ulang manual

Dengan `z = 1,959964`, `n = 5` per subkelas, `p̂ = x/n`:
- **B_murni, x = 0:** pusat `= (0 + z²/2)/(n + z²) = 1,9208/8,8415 = 0,2173`; setengah-lebar `= z·√(z²/4)/ (n+z²) = 0,2172` ⇒ **CI = [0,0000; 0,4345] → 0,0–43,4%** ✔ (cocok dengan angka yang diminta dicatat)
- **B_near_miss, x = 5:** komplemen ⇒ **CI = [0,5655; 1,0000] → 56,6–100,0%** ✔

**Dua catatan metodologis:**
1. **n = 5 per subkelas**, bukan 10. Jangan menulis CI ini sebagai "CI Fase 2"; tulis "CI per subkelas (n=5)".
2. `B_near_miss 5/5` berada **di langit-langit**; CI-nya melebar ke 56,6% ke bawah. Sesuai `PRAREGISTRASI` §5.3, **tanpa klaim "lebih baik"** dan tanpa tafsir kualitas tuning.

**Peletakan:** `PRAREGISTRASI` **beku** (`PRAREGISTRASI` baris 5). E-FP-311 memang **sudah** dipra-registrasi (§5.2), jadi melaporkannya = **memenuhi** kewajiban, bukan mengubah pra-registrasi. Yang **tidak boleh** adalah menambahkan definisi baru ke berkas itu. Tempat yang benar: laporan hasil Fase 2 / `CATATAN_DEVIASI` **sebagai entri bertanggal**, dengan label "pelaporan endpoint pra-registrasi §5.2 — bukan amandemen".

### 4.3 Deklarasi parser `jendela.tsv` — cukup atau tidak?

**Kolom `jendela.tsv` yang saya verifikasi di `ronde_v3.sh:1006–1007`:**
`printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$fase" "$i" "$t0" "$t1" "$kelas" "$delta" "$status"`
⇒ **7 kolom: `fase | iterasi | t0 | t1 | kelas | delta | status`** — **persis** seperti yang diminta dicatat. `delta` = `execve_kerja_delta` (telemetri), `kelas` hanya terisi pada fase 2 (`B_murni`/`B_near_miss`, baris 994–996), `status` ∈ {`OK`, `KOSONG`, `RUNTUH`, `ANOMALI_LOST`, `ANOMALI_JAM`, `AGEN_MATI`} (baris 998–1003).

**Verdict: kolomnya benar, tetapi deklarasi ini BELUM CUKUP** — karena `jendela.tsv` **tidak memuat data alert sama sekali**. Hasil "15 alert, `iter_hit_non_strict=[6..10]`" **tidak mungkin** dihasilkan dari `jendela.tsv` saja; ada langkah kedua yang **tidak terdokumentasi**: pembacaan `alerts.json` + filter + atribusi. Untuk dapat dipertahankan di sidang, deklarasi harus menambah **8 butir**:

1. **Sumber jendela** = `jendela.tsv` yang dihasilkan skrip beku (`ronde_v3.sh:1006–1007`), bukan dibuat tangan; sebutkan sha256 `jendela.tsv` (ada di `01:35`).
2. **Batas jendela untuk alert**: inklusif `[t0, t1]` atau `[t0, t1+pad]`? `eval:84, 87–90` memakai **`pad_end`** `+0/+5/+30/+60` dtk, sedangkan **telemetri** memakai `[start-1s .. end+5s]` (`eval:102`). **Dua jendela berbeda untuk dua tujuan** — ini **wajib** ditulis, karena pembaca akan mengira satu jendela.
3. **Sumber alert** = snapshot `alerts.json` (`H0_mgr_snapshot_20261218T231353`, 473 baris valid + 1 terpotong) — sebutkan nama snapshot + sha256.
4. **Filter** `rule.level >= 5`; level < 5 = derau (bukan FP), sesuai `PRAREGISTRASI` §3.2.
5. **Definisi `--strict-mitre`**: kolom mana yang dipakai (`rule.mitre.id` memuat `T1059.004`), dan apa yang terjadi bila alert punya beberapa teknik (`5760` = `T1110.001` + `T1021.004`).
6. **Aturan zona waktu** — **risiko nyata yang saya temukan**: `alerts.json.timestamp` ber-`+0800`, sedangkan `full_log` ber-UTC (`04:2–3`: `timestamp 18:15:44+0800` vs `full_log Dec 18 10:15:42`). Deklarasikan bahwa atribusi **hanya** memakai `timestamp`, **tidak** mem-parse `full_log`. Tanpa ini, satu kesalahan parser menggeser semua alert 8 jam dan mengubah hasil secara dramatis.
7. **Aturan `status`**: hanya iterasi `status=OK` yang dihitung; `status != OK` ⇒ ronde tidak sah (`PRAREGISTRASI` §2.5). Sebutkan bahwa `jendela.tsv` menyediakan kolom ini.
8. **Kode langkah-2** (pembaca alert + filter + atribusi) beserta **nama berkas + sha256**, disimpan di `skrip/`. Sekarang langkah ini **tidak punya nama** di dokumen mana pun yang saya baca ⇒ **tidak reproducible**.

**Dua ketidakkonsistenan yang perlu dijawab (bukan tuduhan):**
- `[VERIFIKASI]` **Label vs angka jendela telemetri.** `eval:102` memberi label `(start-1s .. end+5s)`, tetapi `eval:103` mencetak `[1797601553..1797601556]` = **3 detik**. Bila `t0-1` dan `t1+5`, rentang minimum adalah 6 dtk. Kemungkinan besar **label yang salah tulis** (rentang tampaknya `[t0-1, t1+1]`), bukan datanya; tetapi ini **tidak dapat saya pastikan** tanpa kode parser. Dampak pada hasil: **nihil** (alert Fase 2 berjarak 1,7–4 dtk dari `t0`, Fase 3 nol alert), tetapi harus dibetulkan sebelum H0′.
- `[VERIFIKASI]` **`auditd_total` bukan telemetri serangan.** `eval:103–111` menunjukkan jendela iter 1 Fase 3 memuat `cat -- /var/log/audit/audit.log.4`, `awk -v k=enabled`, `runuser -u targetuser -- bash -c` — yaitu **perintah pengukuran skrip sendiri** (efek pengamat). Karena itu `auditd_total=97` pada satu jendela **tidak boleh** dibaca sebagai "banyak aktivitas". Ini memperkuat R19-08 (tiga cakupan angka).

**Untuk pra-registrasi H0′:** deklarasi 1–8 **boleh dan harus** ditulis **sebelum** H0′ dijalankan, dan dapat dilampirkan ke `USULAN_RONDE`/`USULAN_PREFLIGHT` (bukan ke `PRAREGISTRASI` yang beku). **Untuk H0 18 Des:** deklarasi ini **post-hoc** — tulis "deklarasi parser disusun **setelah** data dilihat (19 Des), tidak mengubah status H0 18 Des".

---

## 5. Q4 — Audit klaim `CATATAN_PEMBIMBING…D-H0-7.md` dan `BAHAN_SALINAN…`

| # | Klaim | Verdict | Catatan |
|---|---|---|---|
| 1 | Fase 2 `20:35:26–21:22:24`, Fase 3 `21:45:43–22:24:37 +08:00` | **Cocok** | `02:3`, `01:4`; epoch `1797597326`/`1797601543` saya konversi manual dan cocok. |
| 2 | `[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=10` | **Cocok** | `01:2` persis. |
| 3 | `f3_iter1.cmd` = `bash -c 'printf ART-T1059-004-1'` | **Cocok** | `01:13`; dan 10 `.cmd` = `SUBTES`. |
| 4 | `execve_kerja=32` vs 490 (B12) | **Cocok** | `01:3, 10`. |
| 5 | EXECVE `3624` `argc=14` tanpa `--art-manifest`; `3614`/`3620` juga tanpa | **Cocok** | `03:3, 9, 15`; saya periksa argumen satu per satu. |
| 6 | Skrip keluar 1 bila manifest tidak terbaca/kosong (`326–331`); memakai `SUBTES` + `daftar_lokal_bukan_art` (`862–865`, `963–964`) | **Cocok** | Saya baca `ronde_v3.sh:326–332`, `855–866`, `961–969`. |
| 7 | Banner tidak mencetak argumen ⇒ ketiadaan `--art-manifest` di banner bukan bukti | **Cocok** | `ronde_v3.sh:956` hanya mencetak `fase/nama/mulai/epoch/iterasi/jeda`. |
| 8 | 5/5 berkas cocok `SHA256SUMS.txt`; `05_…` cocok dengan 5 arsip induk; tanpa BOM, LF | **Sebagian `[VERIFIKASI]`** | Saya **tidak dapat** menghitung hash (shell ditolak). Yang **dapat** saya pastikan: (a) `SHA256SUMS.txt` memuat **tepat 5** berkas dan nama berkasnya **cocok** dengan isi folder; (b) nilai di `05_…` **cocok 5/5** dengan sidecar `.sha256` di `H0_arsip_20261218/` **dan** dengan `CATATAN_DEVIASI` baris 30–34. Klaim BOM/CR belum saya uji. |
| 9 | *Reuse* serial auditd: baris `audit.log.1/.3/.4` adalah pra-18 Des; hanya epoch `1797601543.*` milik H0 | **Cocok — saya verifikasi dari isi berkas** | Epoch `1797425481` ≈ 17 Des 20:51 WITA; `1797050439` ≈ 12 Des 12:40 WITA; `1796803491` ≈ 9 Des 16:04 WITA (hitung manual). Serial `3614/3620/3624` memang dipakai ulang di rotasi berbeda. |
| 10 | 2 alert `18:15:44`; `full_log` UTC; lokal WITA; 2:19:42 sebelum Fase 2 | **Cocok** | `04:2–3`; aritmetika benar. |
| 11 | `Fase 2 H0 (BENIGN) tetap valid` (`CATATAN:33`) | **Perlu kualifikasi** | Sebaiknya: "valid **sebagai pengukuran fase**, bersyarat pada M4/K1 + salinan `eval` (§3)". |
| 12 | "Seluruh 18.723 baris … hanya `exec_detection`" (dikutip di `CATATAN_DEVIASI` §5) | **Sudah dikoreksi di review saya** | Tetap perlu redaksi **2.413 dari 18.723** baris ber-`audit.key`; `CATATAN_PEMBIMBING` sendiri tidak mengulang klaim keliru ini. |
| 13 | `BAHAN_SALINAN` "disalin apa adanya" | **Cocok** | Tiga baris EXECVE di `BAHAN §1` **identik** dengan `03:3, 9, 15`; dua baris JSON di `BAHAN §2` **identik** dengan `04:2–3`. |

**Dua koreksi redaksi kecil (tidak material):**
- `BAHAN_SALINAN` §3 menyarankan `sha256sum bukti/H0_18des_D-H0-7/* > SHA256SUMS.txt`. Bila dijalankan **dari dalam** folder, pola `*` akan **memasukkan `SHA256SUMS.txt` sendiri** (self-reference) dan menulis nama berkas **tanpa** prefiks direktori. `SHA256SUMS.txt` yang ada sekarang **tidak** memuat dirinya (baik) dan memakai nama relatif ⇒ `sha256sum -c` **harus** dijalankan **dari dalam** `bukti/H0_18des_D-H0-7/`. Tulis prosedur itu apa adanya.
- `05_arsip_induk_sha256.txt` berformat `hash  path  (bytes)` — **bukan** format `sha256sum -c`. Beri label "transkripsi, bukan berkas pemeriksa"; pemeriksaan memakai sidecar `.sha256` di `H0_arsip_20261218/`.

**Satu tambahan opsional (bukan syarat):** `03_…txt` sebaiknya diberi **header peringatan** bahwa baris `audit.log.1/.3/.4` adalah serial yang dipakai ulang. Karena `03` sudah masuk `SHA256SUMS.txt`, jangan menyuntingnya; buat berkas baru `10_catatan_reuse_serial.txt` lalu perbarui `SHA256SUMS.txt` (catat tanggal).

---

## 6. Temuan (usulan status Reviewer — **bukan** status `LEDGER.md`)

| ID | Fakta | Bukti | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| RB19-01 | Syarat (a) D-H0-7 terpenuhi: `[FASE]`, `[AMBANG-V3] execve_kerja=32`, 10 `.cmd`, EXECVE `3624`/`3614`/`3620`, `SHA256SUMS.txt` | `01`, `03`, `SHA256SUMS.txt` | Fakta D-H0-7 dapat dibuktikan tanpa akses VM | Usul `CLOSED` setelah §2.2 | Peneliti + Pembimbing | **usul CLOSED (bersyarat administratif)** |
| RB19-02 | `eval_H0_lengkap_20261219.txt` + `CATATAN_DEVIASI_H0_20261219.md` masih di root, bukan `bukti/` | `glob H0_arsip_20261218/*`; `LEDGER.md:5` | Aturan dua jalur belum terpenuhi; bukti FPR Fase 2 tak berjalur | Salin 3 berkas + perbarui `SHA256SUMS.txt` | Peneliti | **OPEN** |
| RB19-03 | `LEDGER.md` belum punya baris D-H0-7 | `grep D-H0-7 LEDGER.md` = 0 hasil | Tidak ada tempat status resmi | Tambahkan baris §2.3 | Pembimbing | **OPEN** |
| RB19-04 | Gate `ruleset_manager` vakum tanpa `sudo` (`ronde_v3.sh:589–594`); `preflight 19/19` **bukan** bukti ruleset default | `02:7,9`; skrip 589–594 | Klaim "ruleset default" Fase 2 belum berdiri | Salin M4 `sudo` | Peneliti + Teknis | **OPEN** |
| RB19-05 | K1 kanari tidak ada di paket | `02` tidak memuat; `USULAN_PREFLIGHT` §5 | Jalur agen→manager hari-H belum dibuktikan | Salin keluaran K1 | Peneliti | **OPEN** |
| RB19-06 | `[TELEMETRI]`/`[MULAI]`/`[SELESAI] kode=0` Fase 2 tidak disalin | `02` hanya `[AMBANG-V3]`+`[AKHIR]` | Bukti per iterasi tidak teraudit; **substansinya** tertutup oleh abort keras `MAKS_KOSONG=1`/`1009–1033` | Salin 10 baris `[TELEMETRI]` | Peneliti | **OPEN** (ringan) |
| RB19-07 | Hash internal `bukti_ronde_v3.txt` (`ef2d9a70…`) dihitung sebelum footer (`ronde_v3.sh:1087–1095`) | `01:33`; skrip | Verifikasi ulang **pasti** gagal pada 1 berkas; berisiko dituduh manipulasi | Jangan ubah hash; tulis penjelasan di laporan | Pembimbing | **OPEN** (cacat metode diketahui) |
| RB19-08 | `03_…txt` memuat 15 baris serial yang dipakai ulang tanpa peringatan di dalam berkas | `03:20–64`; epoch manual | Risiko salah baca (dikira bukti H0) | Berkas baru `10_catatan_reuse_serial.txt` + perbarui daftar hash | Peneliti | **OPEN** (ringan) |
| RB19-09 | Deklarasi parser belum memadai: `jendela.tsv` tak memuat alert; padding alert ≠ padding telemetri; risiko zona waktu `timestamp` vs `full_log`; langkah-2 tanpa nama/hash | `eval:84,87–90,102–103`; `ronde_v3.sh:1006–1007`; `04:2–3` | Hasil FPR/recall **tidak reproducible** apa adanya | Tulis 8 butir §4.3 sebelum H0′; tandai post-hoc untuk 18 Des | Teknis + Pembimbing | **OPEN** |
| RB19-10 | Label jendela telemetri `(start-1s..end+5s)` tidak cocok dengan angka `[…1553..…1556]` (3 dtk) | `eval:102–103` | `[VERIFIKASI]`; dampak hasil nihil, tetapi label harus dibetulkan | Konfirmasi kode parser; perbaiki label | Teknis | **OPEN** |
| RB19-11 | E-FP-311 (0/5, 0/5) + CI subkelas (0,0–43,4%; 56,6–100,0%) belum dilaporkan | `PRAREGISTRASI` §5.2/§3.2; hitungan saya | Kewajiban pra-registrasi belum dipenuhi | Laporkan sebagai entri bertanggal + label "0 secara konstruksi" | Pembimbing | **OPEN** |
| RB19-12 | `CATATAN_PEMBIMBING:33` menulis "Fase 2 … tetap valid" tanpa kualifikasi | `CATATAN_PEMBIMBING:33` | Overclaim ringan | Ubah ke "valid sebagai pengukuran fase, bersyarat §3" | Pembimbing | **usul revisi redaksi** |
| RB19-13 | Dua alert `18:15:44` teridentifikasi: login gagal SSH `wazuhadmin` **di manager** dari `192.168.56.1`, sebelum ronde | `04:2–3` | Bukan bagian ronde; bukan "tak teratribusi di dalam jendela" | Tulis apa adanya; jangan masukkan ke FPR | Pembimbing | **usul diterima sebagai penjelasan** |

---

## 7. Usulan status (bukan pernyataan `CLOSED`)

1. **D-H0-7:** usul **`CLOSED`** setelah RB19-02 dan RB19-03 dikerjakan (salinan + baris ledger). Tidak ada bukti teknis tambahan yang diperlukan.
2. **K-02b:** tetap **`OPEN`**; tambahkan deskripsi D-H0-7 dan keputusan H0′ (Opsi B) — **tanpa** mengubah status.
3. **Fase 2 18 Des:** usul **"valid sebagai pengukuran fase BENIGN (bersyarat)"**; naik menjadi "valid" tanpa kualifikasi setelah M4 (sudo), K1, `[TELEMETRI]`, dan salinan `eval` masuk `bukti/`. **Bukan** "H0 sah".
4. **Klaim "terbukti blindspot", "H0 SAH", metrik gabungan N=20 sebagai hasil H0, pooling 18 Des + B12:** tetap **ditarik** (konsisten dengan `review_2026-12-19_D-H0-7.md` §4; `CATATAN_PEMBIMBING` §2.2 sudah melakukannya).
5. **H0′ (Opsi B):** disetujui **bersyarat** §5.1/§5.2 review sebelumnya; gate §5a **sudah diperbaiki** sesuai usul (penghentian aman `stop_ronde`, baris 869/870/979/981, tunggu 300 dtk, pembedaan gagal sebelum/sesudah iterasi 1) — **saya periksa dan cocok dengan skrip** (`ronde_v3.sh:869–870`, `979–981`). Sisa yang belum ditutup: **cek `[AMBANG-V3] ≈490` dan `grep -L Invoke-AtomicTest` baru ada di §5a.2** dan **belum** menjadi gate otomatis; jalankan **manual** dan simpan keluarannya (§5a.2 aturan 3).

---

## 8. Berkas yang saya baca

- `PROJECT_CANON.md` (dimuat otomatis; §3, §4.4, §7, §8, §9).
- `LEDGER.md` (seluruh 60 baris; **tidak ada** baris D-H0-7).
- `catatan/review_2026-12-19_D-H0-7.md` (seluruh 297 baris).
- `CATATAN_PEMBIMBING_2026-12-19_D-H0-7.md` (seluruh 56 baris).
- `BAHAN_SALINAN_H0_18DES_20261219.md` (seluruh 31 baris).
- `USULAN_RONDE_H0_2026-12-18.md` baris 80–218 (§5, §5a.1, §5a.2, §6, §7).
- `PRAREGISTRASI_H0_2026-12-18.md` (seluruh 98 baris).
- `SINKRON_PENULISAN.md` (seluruh 101 baris).
- `bukti/H0_18des_D-H0-7/01_fase3_provenance.txt` (63 baris, seluruhnya).
- `bukti/H0_18des_D-H0-7/02_fase2_ringkasan.txt` (22 baris, seluruhnya).
- `bukti/H0_18des_D-H0-7/03_execve_3614_3620_3624.txt` (64 baris, seluruhnya).
- `bukti/H0_18des_D-H0-7/04_alerts_181544_dan_ossec.txt` (6 baris, seluruhnya).
- `bukti/H0_18des_D-H0-7/05_arsip_induk_sha256.txt` (5 baris, seluruhnya).
- `bukti/H0_18des_D-H0-7/SHA256SUMS.txt` (5 baris, seluruhnya).
- `H0_arsip_20261218/CATATAN_DEVIASI_H0_20261219.md` (seluruh 41 baris).
- `H0_arsip_20261218/eval_H0_lengkap_20261219.txt` baris 55–114 (atribusi alert, status per jendela, telemetri per jendela) + `grep` untuk `jendela|parser|pad+|markers_v3`.
- `H0_arsip_20261218/*.sha256` (5 sidecar: `H0_fase2`, `H0_fase3`, `audit_backup`, `logs_tmp`, `H0_mgr_evidence`) — **nilai 5/5 cocok** dengan `05_arsip_induk_sha256.txt`.
- `skrip/ronde_v3.sh` baris 315–339 (`ART_MANIFEST` gagal-keras), 855–884 (`kerja_t1059`), 955–1040 (`[FASE]`, `[TELEMETRI]`, `jendela.tsv`, abort), 1040–1065 (`[AMBANG-V3]`, `hash_artefak`), 1067–1096 (footer), + `grep MAKS_KOSONG|ruleset_manager`.
- `glob H0_arsip_20261218/*` (daftar 13 berkas).

---

## 9. Yang tidak saya lihat

1. **Shell ditolak** (`Permission denied: shell`) ⇒ **SHA-256 tidak saya hitung ulang**; klaim "5/5 cocok" (`CATATAN_PEMBIMBING:21`) dan "tanpa BOM, LF saja (CR=0)" hanya saya bandingkan **antar-catatan**, bukan terhadap berkas. Status `[VERIFIKASI]`.
2. **Isi lima tarball** `H0_arsip_20261218/*.tar.gz` (biner; tidak dapat diekstrak tanpa shell) — jadi saya **tidak** melihat langsung: keluaran **M4**, **K1**, hash `ossec.conf` M6/M8, 10 baris `[TELEMETRI]` Fase 2, `[MULAI]`/`[SELESAI]`, `markers_v3.tsv`/`jendela.tsv` mentah, `alerts.json`/`archives.json` mentah, dan 30 artefak Fase 3 selain yang direproduksi di `eval`.
3. `bukti_ronde_v3.txt` Fase 2/Fase 3 asli (hanya baris yang dikutip di `01`/`02`).
4. **Kode parser langkah-2** (pembaca `alerts.json` + atribusi) — tidak ada di `skrip/` dan tidak disebut namanya di dokumen yang saya baca; inilah alasan RB19-09 belum dapat saya tutup.
5. `USULAN_PREFLIGHT_H0_2026-12-18.md` (hanya dikutip lewat review sebelumnya dan `SINKRON_PENULISAN:71`).
6. `data/`, `rules/`, `penguncian_baseline.md`, draf Bab IV, dan catatan review lain di luar yang tercantum di §8.
