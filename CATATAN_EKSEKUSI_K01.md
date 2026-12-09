# CATATAN_EKSEKUSI_K01.md — Deviasi protokol, verifikasi bukti, dan batas kesimpulan

**Tanggal:** 1 Desember 2026.
**Penulis:** Pembimbing (bukan `catatan/` — folder itu milik Reviewer; catatan metode ini disimpan di root karena menyangkut dokumen induk).
**Dasar:** `PRAREGISTRASI_K01.md` v3 (commit `26200a8`), `INSTRUKSI_EKSEKUSI_K01.md` (commit `ee51a22`).
**Status K-01 setelah dokumen ini:** pada saat penulisan (1 Des 2026, sebelum review) **`DUGAAN-KUAT`**; dokumen ini **bukan** usulan penutupan dan tidak mengubah `LEDGER.md`.

> **Pembaruan 1 Des 2026 (setelah review).** `catatan/review_2026-12-01_k01_data.md` menolak penutupan dengan redaksi lama dan mengusulkan penutupan bersyarat. K-01 kini **`CLOSED`** dengan **redaksi pengukuran** yang dipersempit ("nol record EXECVE pada 16:20:32–23:33:59 dan pada jendela run"); klaim **penyebab** dipindah ke **K-11 (`OPEN`)**. Lihat "Catatan penutupan K-01" di `LEDGER.md`.

---

## 0. Ringkasan satu paragraf

Bukti mentah K-01 lengkap dan **konsisten secara internal**. Predikat **P2, P3 `LULUS`**; **P4 tidak diukur** (lihat §4). Yang terbukti secara empiris adalah **"tidak ada record audit pada 16:20:32–23:34:00"**, bukan "kernel audit `enabled 0` sepanjang celah" — yang terakhir tetap **inferensi** dari kombinasi nol-record + status `enabled 0` yang teramati pada 23:34 (§3.3).

> **ERRATA 3 Des 2026 (pasca-data).** (a) **P1 `LULUS` dicabut** — P1 tidak menguji titik mati; lihat §3.1 dan `PRAREGISTRASI_K01.md` §11.2. (b) Kata "celah" untuk jendela 16:20:31–23:34 diganti **"jendela pengamatan"**; jendela itu subset dari jeda yang dimulai 05:58:33. (c) Klaim `enabled 0` sepanjang jeda **tidak terbukti** — lihat `PRAREGISTRASI_K01.md` §11.5 butir 3.

---

## 1. Deviasi protokol saat eksekusi (dilaporkan Peneliti, diverifikasi Pembimbing)

| # | Deviasi | Verifikasi Pembimbing | Dampak |
|---|---|---|---|
| D-1 | `verifikasi_k01_audit.sh` **tidak dijalankan** | Berkas bukti tidak memuat satu pun keluaran skrip itu; hanya blok `TAMBALAN` bagian 1–7 | Rendah. Skrip itu melaporkan `auditctl -s/-l` saat ini, tidak menambah bukti tentang 26 Nov |
| D-2 | Pesan **"BERKAS SUDAH ADA"** muncul; langkah dilanjutkan | `grep -c "===== 1. IDENTITAS"` = 1; `grep -c "SELESAI (tambalan)"` = 1 → **tidak ada duplikasi** isi | Tidak ada |
| D-3 | Diagnostik pertama gagal tersimpan (`E` kosong), diulang ke berkas terpisah | `K-01_diagnostik_2026-12-01.txt` ada (4.547 B), diawali keterangan pengulangan | Tidak ada; berkas asal tetap kosong, bukan tertimpa |
| D-4 | Typo `sudo env K01_LOG_DIR=sudo env …` | Tidak terlihat di keluaran; `LOG_DIR : /var/log/audit` dan `BACKUP_DIR : /home/targetuser/hasil_eksperimen` tercetak benar | Tidak ada |
| D-5 | `K-01_tambahan_*` dan `K-01_journal_boot-2_*` dibuat **pasca-data** | Keduanya bertanggal 1 Des 2026 15.59, setelah berkas utama 15.58 | **Wajib dilabeli** sebagai bukti pasca-data, bukan pra-registrasi (§5) |

### 1.1 Dua cacat provenance yang harus dicatat jujur

1. **Baris 1 berkas bukti adalah galat shell**, bukan keluaran skrip:
   `bash: /home/targetuser/k01/tambalan_k01_audit.sh: No such file or directory`
   Path itu kemudian berhasil dijalankan. Artinya baris ini berasal dari percobaan sebelumnya yang ikut ter-append. **Isi sesudahnya adalah satu lintasan utuh** (satu cap waktu `2026-12-01T15:28:50+08:00`, tidak ada bagian berulang).
2. **Blok provenance §3 pada `INSTRUKSI_EKSEKUSI_K01.md` tidak ada di berkas bukti** — tidak ada `sha256sum` skrip, tidak ada `ls -la /var/log/audit` "SEBELUM". Yang tersisa hanya identitas parsial dari skrip (host/user/`LOG_DIR`/`BACKUP_DIR`, baris 32–34).
   Integritas berkas tetap terjaga lewat sidecar (`041bdb2f…e3385` cocok dengan yang dihitung ulang di repo). Identitas skrip dapat diverifikasi dari hash beku di repo, **bukan** dari isi bukti.

---

## 2. Verifikasi yang saya lakukan sendiri (bukan kutipan)

| Objek | Cara | Hasil |
|---|---|---|
| sha256 `K-01_2026-12-01.txt` | `sha256sum` di repo vs sidecar (yang memuat path VM) | **cocok** `041bdb2ff1df7559f8219754beb81793e755744f8b58eb7c54d25937381e3385` |
| sha256 `K-01_diagnostik_2026-12-01.txt` | idem | **cocok** `979718ee210f8e5ab8164844d5ba9797f7babd03ad2391736a41c98b31b38aff` |
| `K-01_tambahan_*`, `K-01_journal_boot-2_*` | — | **tidak punya sidecar `.sha256`** |
| Jumlah record total | jumlahkan 5 angka `record total=` | 11.148 + 39.174 + 39.631 + 38.995 + 36.017 = **164.965** = angka `baris terparse` ✔ |
| Jumlah per jendela | jumlahkan `pre`/`gap`/`post` | pre **81.267**, gap **1**, post **4.351**; jumlahnya = 85.619 = total `26Nov` ✔ |
| Kontinuitas rotasi | banding `first_epoch`/`last_epoch` antar berkas | `.4`(00:17:02→00:18:09) → `.3`(→00:21:27) → `.2`(→29 Nov 18:20:03) → `.1`(→1 Des 09:25:24) → `audit.log`(→15:28:50): **bersambung tanpa lubang** ✔ |
| Definisi `fe2` | baca `skrip/tambalan_k01_audit.sh:220` | `$2=="EXECVE" && $3>EP_GAP_B` → `fe2` memang **EXECVE**, bukan CONFIG_CHANGE ✔ |
| Aritmetika | hitung ulang | `1795707307 − 1795707240 = 67` ✔; `1795707240 = 23:34:00` ✔ |

---

## 3. Hasil terhadap predikat pra-registrasi

### 3.1 P1 — `LULUS`

> **ERRATA 3 Des 2026 (pasca-data): label `LULUS` DICABUT.** P1 memprediksi "record terakhir **sebelum** celah". Prediksi itu tidak menguji titik mati: AVC `20227` berada pada 16:20:31.802, yang menurut partisi skrip sendiri masuk **GAP** (kedua ujung inklusif), bukan PRE. Record batas yang sebenarnya adalah `CONFIG_CHANGE` `serial 20223` pada 05:58:33. **Baca: `TIDAK MENGUJI TITIK MATI`.** Teks asli di bawah tidak dihapus.

Record terakhir sebelum celah: **`type=AVC msg=audit(1795681231.802:20227)`**, apparmor `profile_replace` `snap-confine`, `pid=21275`, `comm="apparmor_parser"` (`bukti/K-01_tambahan_2026-12-01.txt` baris 2). Tipe, epoch, dan serial **cocok persis** dengan prediksi P1.

Korroborasi independen: entri journald `Nov 26 16:20:31 target-server-01 audit[21275]: AVC apparmor="STATUS" …` (`bukti/K-01_journal_boot-2_2026-12-01.txt`). **Korroborasi ini sebagian, bukan identik:** baris journal hanya 201 byte dan terpotong di `pid=21`, sehingga **tidak** memuat `serial 20227` maupun `comm="apparmor_parser"`. Yang sepakat: tipe `AVC`, jam `16:20:31`, dan awal PID. Berkas itu juga dibuat **pasca-data** dan **tanpa sidecar `.sha256`**, jadi bobotnya lebih rendah daripada dua berkas utama.

### 3.2 P2 — `LULUS`

Satu-satunya record di `[16:20:31, 23:34:00]` adalah AVC di atas (`.802` detik). Karena itu jendela **`1795681232–1795707239` = 0 record**.

**Bukti bahwa nol ini bukan artefak "berkasnya tidak meng-cover jam itu":** `audit.log.2` memuat **pre=6.255 dan post=4.351** dalam satu berkas yang sama, dengan `gap=1`. Aliran log ada di kedua sisi celah di dalam berkas yang sama → berkasnya jelas meng-cover jam tersebut.

Catatan *post-hoc* (tidak mengubah kriteria, hanya menguatkan): record pertama sesudah celah ada di `23:35:07`, bukan `23:34:00`. Dengan kata lain **`[16:20:32, 23:35:06]` juga nol**. Jendela pra-registrasi hanya subset-nya.

### 3.3 P3 — `LULUS`, dan sekaligus menjawab syarat A-2

`fe2 = 1795707307` (26 Nov **23:35:07**), `delta = 67 dtk` ≤ 600 → **LULUS**.

Syarat A-2 ("tidak dapat dinilai bila ruleset tidak memuat rule `execve`") **tidak terpicu**: `fe2` disaring khusus `type=EXECVE`, sehingga **keberadaan record EXECVE itu sendiri membuktikan** ada rule `-S execve` yang aktif pada 23:35:07. Bukti pendukung: `auditctl -l` (1 Des) memuat `-S execve` untuk `exec_detection` dan `T1059_*`.

**P3 menguji pemulihan telemetri, bukan kinerja deteksi.** P3 `LULUS` **tidak** berarti T1059.004 terdeteksi pada run 26 Nov.

### 3.4 P4 — `TIDAK DIUKUR`

Tidak ada penghitungan `"Failed password"` di `auth.log` pada bukti mana pun. Ini akibat langsung keputusan **A-5** (blok ukur P1/P4 ditarik sebelum eksekusi). **Jangan** melaporkan P4 sebagai LULUS/GAGAL.

### 3.5 Yang **tidak** dibuktikan oleh data ini

1. **`enabled 0` sepanjang celah** adalah **inferensi**, bukan pengamatan. Yang teramati: (a) nol record 16:20:32–23:34; (b) `enabled 0` pada 23:34 **sebelum** `augenrules --load` (screenshot, `BUKTI-KONTEMPORER`). Pengamatan (b) hanya berlaku pada satu titik waktu.
2. **Penyebab** tetap `OPEN`. Tidak ada `CONFIG_CHANGE`, `DAEMON_START/END`, atau jejak lain **di dalam** celah. Apakah `auditctl -e 0` menghasilkan record `CONFIG_CHANGE` adalah pertanyaan tersendiri yang **belum diverifikasi** — jangan dipakai untuk menyingkirkan H-C.
3. **H-A (reboot) tidak didukung:** `last -x` menunjukkan boot `25 Nov 23:41` → shutdown `27 Nov 00:21`, dan `journalctl --list-boots` boot `-2` mencakup `25 Nov 23:41–27 Nov 00:21`. **Tidak ada boot di dalam celah.** Status: melemahkan H-A, bukan menutupnya.
4. **H-F tidak didukung** (sesuai laporan Peneliti): `/etc/audit/audit.rules` bertanggal **26 Nov 23:35** memuat `-D` **sekali** di awal lalu **kedua** set rule (`exec_detection` dan `T1059_*`), dan `auditctl -l` menunjukkan keduanya termuat. Artinya `-D` di `mitre-attack.rules` **tidak** menghapus rule `audit.rules` pada pemuatan 23:35. Status: `[VERIFIKASI]` — hanya membuktikan pemuatan **23:35**, bukan 16:20.
5. **`-e 1` bukan penyebab** (sesuai laporan Peneliti): `99-enable.rules` bertanggal **26 Nov 23:35**, yaitu di **ujung** celah. Itu pemulihan, bukan sebab.

---

## 4. Cacat pada skrip beku yang WAJIB diketahui pembaca bukti

`skrip/tambalan_k01_audit.sh:233` mencetak:

```
execve_di_gap (semua berkas)      = 1
```

**Label ini salah.** Baris 233 menjumlahkan kolom `$3` dari `perfile.tsv`, yaitu **jumlah record di gap untuk semua tipe**, bukan EXECVE. Angka `1` itu **AVC** pada 16:20:31, bukan EXECVE.

Konsekuensi: siapa pun yang mengutip baris ini sebagai "ada 1 EXECVE di celah" akan **salah**. Angka yang benar untuk "record di gap" adalah 1 (sama dengan `[TOTAL] gap=1`). Skrip **tetap beku dan tidak diubah**; koreksi hidup di dokumen ini.

Cacat kedua (kecil): `waktu_selesai` pada `K-01_diagnostik_2026-12-01.txt` sama persis dengan `waktu_mulai` (`15:57:08`), sehingga tidak dapat dipakai untuk membatasi durasi eksekusi.

---

## 5. Batas kesimpulan (A-5) — kutip apa adanya di Bab IV

Keputusan Peneliti **A-5** menetapkan bahwa pra-registrasi dijalankan tanpa blok ukur P1/P4 dan tanpa implementasi tabel kebenaran A-2. Karena itu:

> Keluaran K-01 **hanya sah** untuk pertanyaan *"apakah ada record audit di jendela 16:20:31–23:34 dan di jendela run T1059.004?"* — **bukan** untuk menilai P1/P2/P4 sebagaimana dirumuskan.

P1–P3 di §3 di atas saya nilai **dari data mentah**, bukan dari keluaran pra-terdaftar. Nilai itu sah sebagai **pembacaan data**, tetapi **bukan** sebagai "prediksi pra-registrasi yang terkonfirmasi oleh prosedur pra-registrasi". Perbedaan ini harus disebut.

---

## 6. Yang belum berubah

- **Baris matriks T1059.004 tetap `TERCEMAR-TELEMETRI`.**
- **K-01 `CLOSED`** (1 Des 2026) hanya untuk klaim **pengukuran**; **K-11 `OPEN`** menampung mekanisme penyebab.
- **Pemulihan baseline tetap keputusan K-02 (opsi A/B)**, bukan konsekuensi otomatis dari K-01.
- Belum ada ART maupun scan yang dijalankan sejak 1 Des 2026.

---

## 7. Pembaruan pasca-data — 3 Desember 2026

Bagian ini **bukan** bagian dari catatan eksekusi 1 Des. Ditambahkan setelah pengamatan 3 Des; jangan dibaca sebagai pra-registrasi.

### 7.1 Titik mati terkoreksi

| Klaim 1 Des | Koreksi 3 Des |
|---|---|
| Jeda dimulai 16:20:31 (AVC `20227`) | `CONFIG_CHANGE op=set audit_enabled=0 old=1` tercatat **05:58:33.124**, `serial 20223`; jendela 16:20:32–23:33:59 adalah **subset** dari jeda yang lebih panjang |
| Penyebab tidak diketahui | **Bertepatan** dengan `systemd-journald` SIGABRT oleh watchdog lalu restart; uji terkontrol 3 Des mereproduksi `1 → 0` (**n bersih = 1**) |
| Durasi ±7 j | Jeda berakhir **antara 23:34:00 dan 23:35:07** (bukan transisi flag); durasi ditulis sebagai rentang, bukan angka tunggal |

Status: **`BUKTI-MENTAH`** untuk fakta di atas (ada di `bukti/`), **`[VERIFIKASI]`** untuk mekanisme internal journald.

### 7.2 Yang **tidak** berubah

Klaim K-01 di `LEDGER.md` tetap benar apa adanya, karena jendelanya **subset** dari jeda yang lebih panjang: nol record pada `1795681232–1795707239`, nol EXECVE pada run T1059.004.

> **ERRATA 3 Des 2026 (pasca-data).** Kalimat "celah sebenarnya" tidak dipakai lagi. Yang terbukti: `audit_enabled=0` diset **05:58:33** (`serial 20223`), nol record `16:20:32–23:33:59`, record kembali **23:35:07** setelah aktivasi manual 23:34. **Kesinambungan flag 0 tidak terbukti.** **Koreksi 9 Des (bukti `K-01_k11b_2026-12-03.txt`):** empat record sesudah `enabled=0` — `20224`–`20227` — **semuanya `AVC` AppArmor**, dan waktunya **tidak** semuanya 16:20:31: `20224` 05:58:34.360, `20225` 06:18:00.481, `20226` 09:50:04.496, `20227` 16:20:31.802. Jadi jendela itu **bukan kekosongan total**; yang berhenti adalah **EXECVE/syscall**, bukan AVC. Kalimat "tidak ada log yang dihasilkan" harus dibaca "tidak ada record yang tercatat". Transisi `0→1` tetap tidak terekam (**F-2 `OPEN`**). Lihat `PRAREGISTRASI_K01.md` §11.4/§11.5.

### 7.3 Pemeriksaan fase lain (diminta Peneliti)

Keempat fase baseline berada di dalam jeda. Dari **384 alert** baseline, **hanya 1** berasal dari decoder `auditd`: `rule 80730` ("Auditd: SELinux permission check"), **level 3**, **di bawah ambang 5**. Waktunya **bukan** 05:25:27 — itu cap manager yang belum sinkron; `full_log` memuat `msg=audit(1795681231.802:20227)` = **16:20:31.802**, yaitu **di dalam** jeda. Tidak ada rule `807xx` lain.

**Yang boleh disimpulkan — dan batasnya:** dari 384 alert baseline, **hanya 1** berasal dari decoder `auditd` (`rule 80730`, level 3, kejadian **16:20:31.802**; cap manager 05:25:27 karena jam belum sinkron; di bawah ambang 5); tidak ada rule `807xx` lain. **Ini BUKAN bukti "tidak ada dampak".** Rule auditd pada ruleset default berhenti di **level 0**, sehingga ketiadaan alert memang **diharapkan** dan tidak informatif. Dampak yang nyata adalah **hilangnya telemetri mentah** untuk peristiwa yang hanya terekam lewat auditd — yaitu **T1059.004**.

T1110.001 dan BENIGN tidak punya satu pun alert ber-`location` `/var/log/auth.log`; alert-nya ber-`"location":"journald"` (256 baris). Itu justru **bukti positif journald hidup** selama fase — yang mati adalah audit kernel. T1046: tidak ada alert ber-`location` `/var/log/kern.log` dan jalur input `IPT-SCAN-IN` belum dipastikan (**K-04 `OPEN`**), jadi T1046 **tidak boleh** disebut "tidak terdampak". Untuk ketiganya, klaim yang sah hanyalah: **tidak ada alert-nya yang berasal dari decoder `auditd`**.

### 7.4 Akibat operasional

1. Ronde v3 **ditunda** sampai mitigasi journald ditetapkan dan **identik untuk semua ronde**.
2. Uji terkontrol 3 Des mematikan audit lagi → `auditctl -s` wajib diperiksa dan dipulihkan sebelum ronde.
3. Mitigasi tidak boleh diterapkan hanya pada ronde tuned; kalau diterapkan, ia menjadi bagian protokol dan harus dicatat sebagai deviasi untuk **semua** ronde.

### 7.5 Catatan metode 1–3 Desember 2026 (deviasi & kejadian, bukan temuan)

Dicatat karena mempengaruhi **cara** data diperoleh, bukan **isi** data. Semua tetap **pasca-data**.

| Kejadian | Dampak pada bukti | Penanganan |
|---|---|---|
| VM **di-pause** sebelum 3 Des 15:23 | Jam/uptime dan aliran log tidak kontinu; kejadian 3 Des **bukan** replika kondisi 26 Nov | Dicatat sebagai fakta metode; tidak dipakai untuk menyimpulkan 26 Nov |
| Diagnostik 1 Des **gagal tersimpan** (variabel `E` kosong) lalu diulang | Keluaran pertama tidak ada; hanya versi ulang yang masuk `bukti/` | Tidak diklaim sebagai percobaan tunggal; versi ulang yang dipakai |
| `verifikasi_k01_audit.sh` **tidak dijalankan** | Tidak ada keluaran skrip verifikasi otomatis | Diganti pemeriksaan manual; dicatat, bukan disembunyikan |
| Blok pengamatan 3 Des **terputus** (koneksi SSH), diulang sebagai `pengamatan2b` dari backup | Satu blok hilang; `pengamatan2b` yang tersimpan | Nama berkas `pengamatan2b` menandai bahwa ini **ulangan** |
| `auditctl -e 1` dikembalikan **manual** setelah uji 3 Des | `auditctl -s` = `enabled 1` adalah **tindakan**, bukan keadaan bawaan | Dicatat sebagai perubahan state sebelum ronde |
| Bukti 3 Des: hash Host = hash VM untuk `pengamatan2b`, `journal_26nov_0558`, `uji_restart_journald`, `K-01_2026-12-01`, `diagnostik` | Integritas berkas terverifikasi | `K-01_hash_backup_2026-12-03.txt` hanya hash Host (tidak ada pembanding VM) |
| **Record 05:58:33 sudah ada sejak 29 Nov** — berkas `858272…` identik antara `audit.log.2` (1 Des) dan `audit.log.3` (3 Des) | Ini **bukan** temuan baru; bukti lama yang tidak disaring | Skrip 1 Des **tidak pernah** `grep CONFIG_CHANGE`/`audit_enabled`; v3 wajib memuat histogram per jam + grep `audit_enabled` |
| **Baris mentah `type=EXECVE msg=audit(1795707307…)` tidak pernah ada** di `bukti/` | Angka 23:35:07 hanya berasal dari keluaran skrip beku | Dicatat sebagai ketergantungan pada skrip; tidak diubah angkanya |
| **Screenshot 23:34 tidak memetakan perintah → keluaran** (`head -n 5` → 4 blok 9 baris; `"No rules"` tak terjelaskan) | Perintah yang menyalakan flag **tidak dapat dipastikan** | Screenshot hanya dipakai untuk **status** flag, bukan mekanisme |
| **Dua angka jendela run:** `markers.txt` 17:20:39 vs skrip 17:20:42 (hardcode, +3 dtk) | Risiko pertanyaan penguji | Keduanya nol; sebutkan sumber bila memakai 17:20:42 |
| **Laju "pre" tidak seragam:** 75.012 dari 81.267 record berasal dari 00:17–00:21 (±4,5 menit) | Laju yang sah untuk argumen = **6.255/±16 jam**, bukan 81.267 | Dicatat di **K-06**, bukan dipakai sebagai laju |
