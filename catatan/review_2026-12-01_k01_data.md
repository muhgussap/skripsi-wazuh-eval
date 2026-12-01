# review_2026-12-01_k01_data.md — Penilaian Reviewer atas data mentah K-01

**Reviewer:** agen Reviewer (read-only; tidak ada akses VM).
**Tanggal:** 1 Desember 2026.
**Item:** `LEDGER.md` baris 9 (K-01), dinilai terhadap aturan baris 5.
**Sifat:** saya membaca sendiri berkas di `bukti/` dan skrip di `skrip/`, menghitung ulang angka, serta mengecek hash. Saya **tidak** memakai ringkasan pihak lain sebagai pengganti data.

---

## 1. Verdict

**(a) Apakah data memenuhi syarat penutupan K-01 menurut `LEDGER.md` baris 5?**

**Syarat formal: YA. Syarat substansi untuk redaksi K-01 saat ini: TIDAK.**

- Baris 5 mensyaratkan dua jalur: (i) `bukti/...` berisi keluaran mentah, (ii) `catatan/review_...` yang menyarankan penutupan. Jalur (i) ada dan hash dua berkas utama cocok dengan sidecar hasil hitung ulang saya; jalur (ii) adalah catatan ini.
- **Tetapi** teks K-01 sekarang adalah *"Bukti `enabled 0` (sebaran EXECVE per jam 26 Nov, `journalctl -u auditd`, `auditctl -s`)"*. Data **tidak** memuat: `auditctl -s` bertanggal 26 Nov, sebaran EXECVE per jam, ataupun `journalctl -u auditd` yang lengkap. Yang teramati adalah **ketiadaan record**, bukan status kernel sepanjang celah. Menutup K-01 dengan redaksi itu akan mengubah inferensi menjadi fakta.

**Verdict operasional:** **TOLAK penutupan K-01 sebagaimana dirumuskan sekarang.** **USULKAN penutupan bersyarat** untuk klaim **pengukuran** yang lebih sempit (lihat Bagian 6), dengan klaim penyebab dipisah ke item baru berstatus `OPEN`.

**(b) Klaim mana yang didukung dan mana yang tidak?** Lihat Bagian 3 dan 4.

**(c) Usulan penutupan/penolakan:** ditulis di Bagian 6 untuk dieksekusi **Pembimbing**, bukan oleh saya.

---

## 2. Bukti — apa yang saya hitung ulang sendiri

| Pemeriksaan | Cara saya hitung | Hasil |
|---|---|---|
| Integritas berkas utama | `Get-FileHash` vs sidecar | `K-01_2026-12-01.txt` = `041bdb2f…e3385` ✔; `K-01_diagnostik_2026-12-01.txt` = `979718ee…38aff` ✔; PNG kontemporer = `a47e610e…47fb` ✔ |
| Total record | 11.148 + 39.174 + 39.631 + 38.995 + 36.017 | **164.965** = `baris terparse` di berkas ✔ |
| Jendela 26 Nov | pre 81.267 + gap 1 + post 4.351 | **85.619** = 0+0+10.607+38.995+36.017 ✔ |
| Epoch batas | konversi UTC+08 | 16:20:31=`1795681231`; 16:20:32=`1795681232`; 23:33:59=`1795707239`; 23:34:00=`1795707240`; 23:35:07=`1795707307` ✔ |
| P3 | `1795707307 − 1795707240` | **67 detik** ≤ 600 ✔ (`tambalan:220-228` memang menyaring `$2=="EXECVE" && $3>c`) |
| Kontinuitas rotasi | first/last tiap berkas | `.4` last `1795623489` = `.3` first; `.3` last `1795623687` = `.2` first; `.2` last `1795947603` = `.1` first; `.1` last `1796088324` = `audit.log` first ✔ |
| Cakupan celah | `audit.log.2` first `1795623687` < `1795681231` dan last `1795947603` > `1795707240` | satu berkas merentang kedua batas; `gap=1` bukan artefak "berkas tidak meng-cover" ✔ |
| Label `execve_di_gap` | baca `skrip/tambalan_k01_audit.sh:233` | skrip menjumlahkan kolom `$3` = **gap (semua tipe)**, bukan EXECVE. Angka `1` = AVC, bukan EXECVE ✔ (koreksi ini benar) |
| Pra-registrasi mendahului data | `git log --date=iso-strict` | koreksi epoch v3 `26200a8` pukul **15:15:55**, instruksi `ee51a22` **15:19:08**, keluaran utama bertanda **15:28:50**, commit bukti `dac56bd` **16:26:26** ✔ |

Catatan kecil: header `PRAREGISTRASI_K01.md` baris 3 masih menulis v3 *"belum di-commit"*, padahal `26200a8` adalah commit v3. Ini cacat redaksi, bukan cacat data; Pembimbing perlu merapikannya.

---

## 3. Klaim yang DIDUKUNG keluaran mentah

1. **Ekstraksi satu lintasan konsisten.** 5 berkas, 164.965 record terparse; jumlah per jendela dan per berkas saling cocok (Bagian 2).
2. **Tepat satu record di `[16:20:31, 23:34:00]` menurut skrip beku**, dan SATU-satunya record itu diidentifikasi sebagai `type=AVC msg=audit(1795681231.802:20227)` (`bukti/K-01_tambahan_2026-12-01.txt:2`). Karena itu jendela pra-terdaftar `1795681232–1795707239` berisi **0 record**. Ini mendukung **P2** sebagai *hasil ukur*.
3. **P1 (batas awal) cocok** untuk tipe, epoch, dan serial: AVC `1795681231`, `serial 20227`. Catatan: identitas ini berasal dari berkas **pasca-data** tanpa sidecar; lihat batas di Bagian 4 butir 3.
4. **P3 LULUS sebagai turunan skrip:** EXECVE pertama sesudah 23:34:00 pada `1795707307` (23:35:07), delta 67 dtk ≤ 600 dtk (`bukti/K-01_2026-12-01.txt:198-199`). Karena `fe2` disaring sebagai `type=EXECVE`, syarat evaluabilitas A-2 tidak terpicu. **Ini menguji pemulihan telemetri, bukan kinerja deteksi.**
5. **Tidak ada boot di dalam celah.** `last -x` dan `journalctl --list-boots` menunjukkan boot `-2` mencakup 25 Nov 23:41–27 Nov 00:21 (`bukti/K-01_2026-12-01.txt:163-194`). Ini **melemahkan H-A**, bukan menutupnya.
6. **Flag/ruleset hari verifikasi sehat.** `auditctl -s` = `enabled 1`, `lost 0`; `auditctl -l` memuat `-S execve` untuk `exec_detection` dan `T1059_*` (`bukti/K-01_diagnostik_2026-12-01.txt:100-124`).
7. **Pemuatan 23:35 memuat kedua set rule.** `/etc/audit/audit.rules` yang dihasilkan memuat `-D` sekali di awal lalu rule `exec_detection` **dan** `T1059_*`, diakhiri `-e 1`; mtime 26 Nov 23:35 (`:20`, `:81-99`). Ini **menolak H-F untuk pemuatan 23:35**, bukan untuk 16:20.
8. **`99-enable.rules` berisi `-e 1` dan bertanggal 23:35** (`:26-30`) — konsisten sebagai **pemulihan** di ujung celah, bukan sebab di awal celah.
9. **Kesimpulan inti yang sah:** tidak ada `type=EXECVE` pada jendela run resmi T1059.004 **17:17:25–17:20:42**, karena jendela itu berada di dalam `1795681232–1795707239` yang berisi 0 record. FN 10/10 pada teknik itu **tidak dapat dibaca sebagai celah cakupan ruleset yang teramati**; celah cakupan tetap bersifat **laten** (`wazuh-logtest`, C-01).

---

## 4. Klaim yang TIDAK didukung / harus diturunkan statusnya

1. **"Kernel audit berstatus `enabled 0` sejak 16:20:31 sampai 23:34"** — **TIDAK didukung sebagai pengamatan.** Tidak ada `auditctl -s` bertanggal 26 Nov di keempat berkas. Yang ada: (a) nol record pada jendela, (b) screenshot 23:34 (`BUKTI-KONTEMPORER`, artefak manusia, bukan keluaran mesin), (c) `enabled 1` pada 1 Des. Prareregistrasi §1.1 sendiri menegaskan 16:20:31 dan 23:34 adalah **titik pengamatan**, bukan saat transisi. Status tetap **`DUGAAN-KUAT` → `[VERIFIKASI]`**, bukan fakta.
2. **"Penyebabnya `enabled 0`" / P-b / P-c / H-C / H-F / `-e 1` sebagai sebab** — **TIDAK didukung.** Tidak ada `CONFIG_CHANGE`, `DAEMON_START/END`, atau jejak `auditctl -e` di dalam celah. Tidak ada bukti bahwa `auditctl -e 0` menghasilkan record; jadi H-C tidak boleh disingkirkan. H-F hanya diuji untuk 23:35. Semua tetap `OPEN`.
3. **Korroborasi "isi sama" antara `K-01_tambahan` dan `K-01_journal_boot-2`** — **terlalu kuat.** Berkas journal hanya **1 baris, 201 byte, terpotong di `pid=21`**; tidak memuat `serial 20227` ataupun `comm="apparmor_parser"`. Yang benar: keduanya sepakat pada **tipe AVC + jam 16:20:31 + awal PID**, bukan "isi sama" penuh. Selain itu `K-01_tambahan_*` dibuat **pasca-data** dan **tanpa sidecar `.sha256`**; bobotnya lebih rendah daripada dua berkas utama.
4. **"Aktivasi 23:34 berhasil menyalakan flag lewat `augenrules --load`"** — **overclaim.** Saya sudah mencatat di `catatan/review_2026-12-01_preregistrasi_K01.md:200-201` bahwa pemetaan perintah→keluaran pada screenshot rusak (`head -n 5` tidak mungkin menghasilkan blok 9 baris). Data baru tidak memperbaiki ini. Tetap `[VERIFIKASI]`.
5. **P4** — **TIDAK DIUKUR.** Tidak ada penghitungan `"Failed password"` di mana pun. Jangan tulis LULUS/GAGAL; tulis `TIDAK DIUKUR` (konsekuensi A-5).
6. **"Sebaran EXECVE per jam 26 Nov"** — **TIDAK ADA.** Bagian D `skrip/verifikasi_k01_audit.sh` tidak dijalankan (D-1). Ini bagian dari teks K-01 yang belum terpenuhi.
7. **Baris `execve_di_gap = 1` (`bukti/K-01_2026-12-01.txt:202`)** — **salah label** (terbukti dari `skrip/tambalan_k01_audit.sh:233`). Dilarang dikutip sebagai "1 EXECVE di celah"; angka itu adalah 1 record AVC.
8. **"Audit mati selama 7 jam penuh" sebagai durasi absolut** — **rentan *clock step*.** Data membuktikan nol record **pada epoch yang tercatat**, tetapi tidak mengukur apakah jam target di-*step* di dalam celah. Ini tidak merusak klaim "nol EXECVE pada jendela run yang ber-epoch", tetapi **merusak klaim durasi**. Tetap `[VERIFIKASI]`.
9. **Baris matriks T1059.004 otomatis berubah** — **TIDAK.** Status `TERCEMAR-TELEMETRI` dan pemulihan baseline tetap menjadi keputusan **K-02**, terlepas dari K-01.

---

## 5. Temuan (format serah-terima)

| ID | Fakta | Bukti (keluaran/berkas) | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| R-K01-A | K-01 tidak boleh ditutup dengan redaksi `enabled 0` | `LEDGER.md:9`; `bukti/K-01_2026-12-01.txt:206-208`; prareg §1.1 | Inferensi akan dibaca sebagai fakta di Bab IV | Ubah redaksi item sebelum `CLOSED` | Pembimbing | **OPEN (penghalang penutupan)** |
| R-K01-B | Klaim pengukuran "nol record/EXECVE pada jendela" didukung | `bukti/K-01_2026-12-01.txt:55-79,198-199`; hitung ulang Bagian 2 | FN T1059.004 tetap `TERCEMAR-TELEMETRI`; klaim "EXECVE terjadi saat run" gugur | Usulkan `CLOSED` untuk redaksi baru | Reviewer → Pembimbing | **USULAN CLOSED** |
| R-K01-C | `execve_di_gap=1` salah label | `skrip/tambalan_k01_audit.sh:233`; `bukti/K-01_2026-12-01.txt:202` | Risiko salah kutip di sidang | Koreksi di dokumen; skrip tetap beku | Pembimbing | KOREKSI TERKIRIM |
| R-K01-D | P4 tidak diukur; journal terpotong; `tambahan` tanpa hash | `CATATAN_EKSEKUSI_K01.md:75-77`; `bukti/K-01_journal_boot-2_2026-12-01.txt:1` | P1 lebih lemah dari yang diklaim; P4 tak boleh dinilai | Turunkan klaim; minta sidecar bila perlu | Teknis + Pembimbing | `[VERIFIKASI]` |
| R-K01-E | Clock step dan penyebab tidak teruji | prareg §5, H-A…H-F; `bukti/K-01_2026-12-01.txt:158-160` | Durasi celah dan kausalitas tidak bisa dipertahankan | Tulis sebagai keterbatasan; buka item penyebab | Pembimbing | `[VERIFIKASI]` |

---

## 6. Usulan penutupan / penolakan (untuk Pembimbing)

**Penolakan:** jangan menulis `CLOSED` pada baris K-01 yang sekarang.

**Usulan penutupan bersyarat** — lakukan semua ini sebelum/status saat `CLOSED`:

1. Ubah kolom **Item** K-01 menjadi:
   > "Tidak ada record audit / `type=EXECVE` pada jendela `1795681232–1795707239` (16:20:32–23:33:59) dan pada jendela run T1059.004 17:17:25–17:20:42; EXECVE pertama sesudah celah pada 23:35:07 (P3 LULUS)."
2. Isi kolom **Bukti** dengan:
   > `bukti/K-01_2026-12-01.txt`; `bukti/K-01_tambahan_2026-12-01.txt`; `bukti/K-01_diagnostik_2026-12-01.txt`; `bukti/K-01_journal_boot-2_2026-12-01.txt`; `catatan/review_2026-12-01_k01_data.md`
3. Kutip **kalimat pembatas A-5** secara verbatim di Bab IV: keluaran K-01 hanya sah untuk pertanyaan *"apakah ada record audit di jendela 16:20:31–23:34 dan di jendela run T1059.004?"*, **bukan** untuk menilai P1/P2/P4 sebagaimana dirumuskan dan **bukan** untuk menetapkan penyebab.
4. Buka item terpisah (usulkan ID **K-11**, status `OPEN`, pemilik Teknis) untuk: "`enabled 0`/ruleset kosong/`auditctl -e 0`/clock step sebagai penyebab celah — belum teruji". Jangan tutup lewat K-01.
5. Perbaiki redaksi: baris `execve_di_gap = 1` → "record di gap = 1 (AVC)"; koreksi klaim "isi sama" pada journal; koreksi header prareg v3; tulis P4 sebagai `TIDAK DIUKUR`.
6. Perbarui `PROJECT_CANON.md` Bagian 4 butir 1–2 **hanya** menjadi: "tidak ada EXECVE pada run resmi T1059.004 → FN tidak comparable sebagai celah ruleset yang teramati". Kalimat "penyebabnya `enabled 0`" **dilarang** sampai K-11 `CLOSED`.
7. Baris matriks T1059.004 dan keputusan A/B tetap di **K-02**.

Bila poin 1–5 tidak dilakukan, **penolakan penutupan tetap berlaku**. Saya tidak menulis `LEDGER.md` sendiri.

---

## 7. Koreksi diri Reviewer

- Di `catatan/review_2026-12-01_preregistrasi_K01.md:218,233` saya mensyaratkan uji *clock step* dan falsifikasi lewat aktivitas fase persiapan. Data baru **menjawab sebagian**: `pre=6.255` dan `post=4.351` dalam satu berkas memberi *bracket* liveness di dua sisi celah. **Clock step tetap tidak diukur**; saya mempertahankannya sebagai `[VERIFIKASI]`.
- Di `AGENTS_REVIEWER.md` §6 saya menulis bahwa bukti mentah K-01 "belum saya lihat". Setelah membaca keempat berkas itu, keterbatasan saya berubah: saya **telah** melihat keluaran mesin skrip, tetapi **belum** melihat baris `audit.log*` itu sendiri maupun baris `type=EXECVE` mentah untuk `fe2`. Itu saya nyatakan jujur di bawah.

---

## Berkas yang saya baca

- `AGENTS_REVIEWER.md`; `PROJECT_CANON.md` (dimuat otomatis); `LEDGER.md` (baris 1–20).
- `PRAREGISTRASI_K01.md` v3; `CATATAN_EKSEKUSI_K01.md`; `INSTRUKSI_EKSEKUSI_K01.md` (grepping untuk provenance).
- `bukti/K-01_2026-12-01.txt`; `bukti/K-01_2026-12-01.txt.sha256`; `bukti/K-01_diagnostik_2026-12-01.txt`; `bukti/K-01_diagnostik_2026-12-01.txt.sha256`; `bukti/K-01_tambahan_2026-12-01.txt`; `bukti/K-01_journal_boot-2_2026-12-01.txt`; `bukti/K-01_kontemporer_26nov_2334.png.sha256`.
- `skrip/tambalan_k01_audit.sh` (baris 80–240); `skrip/verifikasi_k01_audit.sh` (baris 1–80).
- `catatan/review_2026-12-01_preregistrasi_K01.md` (catatan Reviewer saya sendiri, untuk koreksi diri).
- `git log` repo (urutan commit pra-data vs pasca-data).

## Yang tidak saya lihat

- Isi baris mentah `/var/log/audit/audit.log*` (termasuk `.gz`) dan cadangannya di VM — saya hanya melihat turunan `file<TAB>tipe<TAB>epoch` yang dicetak skrip.
- Baris mentah `type=EXECVE msg=audit(1795707307…)` yang mendasari `fe2`; angka `1795707307` saya terima sebagai keluaran skrip, bukan sebagai baris log yang saya baca.
- `auth.log*` / penghitungan `"Failed password"` (P4), jadi P4 tetap `TIDAK DIUKUR`.
- `data/alerts.json` dan `data/hasil_default_resmi/window_units.csv` untuk jendela 26 Nov.
- Proses eksekusi di VM: saya tidak mengakses, tidak menjalankan, dan tidak mengaku melihat `auditctl -s` 26 Nov secara langsung.
- Gambar PNG kontemporer sudah saya verifikasi hashnya di sesi sebelumnya (`catatan/review_2026-12-01_preregistrasi_K01.md:196`), tetapi dalam penilaian ini saya **tidak membaca ulang pikselnya** — saya hanya memakai sidecar + catatan saya sendiri sebagai korroborasi, bukan sebagai bukti utama.
