# CATATAN_PEMBIMBING_2026-12-13_e0b1_rancangan.md

**Tanggal:** 13 Desember 2026
**Objek:** commit `ead9288` — `skrip/kandidat_e0b_local_rules.xml` + `bukti/desain_e0b_20261213.txt`.
**Status:** **DITERIMA SEBAGAI RANCANGAN** oleh Supervisor (via Peneliti, 13 Des). **Bukan** rule terpasang, **bukan** hasil, **bukan** validasi.

---

## 1. Label wajib untuk angka “10/10”

Angka **“10/10 deteksi 100311”** adalah **KECOCOKAN DESIGN-SET**, yaitu rule 100311 cocok pada 10 dari 10 iterasi r2 **ketika ambangnya dikalibrasi pada r2 yang sama**. Ini **bukan** recall, **bukan** hasil, dan **bukan** bukti kemampuan deteksi pada data baru.

| dilarang | yang benar |
|---|---|
| “recall 10/10” | “kecocokan design-set 10/10 iterasi (ambang dikalibrasi pada r2)” |
| “deteksi 100%” | “prediksi design-set 100% pada data yang dipakai mengkalibrasi” |
| “hasil E0b 10/10” | “simulasi offline design-set; belum ada ronde H1” |
| “terbukti mendeteksi T1059.004” | “kandidat rule; validitas menunggu H0/H1” |

Sumber angka: `bukti/desain_e0b_20261213.txt` baris 11, yang sudah menulis “**prediksi** deteksi 100311 = 10/10 iterasi”. Berkas `bukti/` milik Peneliti dan **tidak disunting** oleh Pembimbing; label tegas di atas berlaku untuk seluruh dokumen root, LEDGER, dan Bab IV.

**Alasan:** `frequency=8` dan `timeframe=20` dipilih setelah melihat 16 kecocokan 100310 per iterasi pada r2. Data kalibrasi = data evaluasi ⇒ **sirkularitas design-set**. Angka itu hanya boleh dipakai untuk menunjukkan rule **dapat** menyala pada pola r2, bukan untuk mengklaim unjuk kerja.

---

## 2. Margin tipis — risiko FP yang wajib ditulis

| metrik | nilai | implikasi |
|---|---|---|
| Latar belakang maksimum (non-serangan, r2) | **6 kejadian / 20 dtk** | 6 dari ambang 8 = **75%** |
| Ambang 100311 | **8 / 20 dtk** | hanya perlu **+2** kejadian untuk FP |
| Klaster 05 | 8 kejadian tersebar **73,68 dtk** | tidak memicu (di luar 20 dtk), tetapi menunjukkan latar belakang bisa mencapai 8 bila termampatkan |
| B_murni | ≤ 5 pemanggilan shell | aman secara desain, tetapi dekat |
| B_near_miss | 2 subshell, jeda 45 dtk | aman terhadap `timeframe=20`, tetapi `ignore=60` perlu diuji di H1 |

**Konsekuensi:** margin 2 kejadian adalah **risiko FP** yang harus diukur per subkelas BENIGN di H1 (B_murni vs B_near_miss), bukan diasumsikan aman. Jangan menaikkan `frequency` setelah melihat H1 (itu membatalkan hold-out); bila H1 gagal, hasil negatif dicatat dan E0b direvisi lewat pra-registrasi baru.

---

## 3. Arsitektur yang diterima (ringkas)

- **Tanpa decoder kustom**; memakai field SYSCALL bawaan `auditd`: `audit.type`, `audit.key`, `audit.success`, `audit.exe`, `audit.uid`, `audit.auid`. Tidak ada pencocokan pola hex `a2`.
- **Rule 100310** (level 3, `if_sid 80700`): SYSCALL `exec_detection`, `success=yes`, `exe` interpreter shell, `uid != 0`, `auid != 4294967295`.
- **Rule 100311** (level 8, `frequency=8`, `timeframe=20`, `ignore=60`, `same_field=audit.auid`, MITRE `T1059.004`): burst subshell berantai per sesi.
- Berkas: `skrip/kandidat_e0b_local_rules.xml` — sha256 `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` (cocok dengan sidecar).
- Rancangan: `bukti/desain_e0b_20261213.txt` — sha256 `7fc63a4131cef7936d48c0ab39fa365e5a984ce4f79a0ad9bc7fa47b636f8e86` (cocok dengan sidecar).

**Catatan versi:** `cek_manager_etc_20261212.txt` mengukur manager `WAZUH_VERSION="v4.14.11"`, `rc2`. `PROJECT_CANON.md` §3 masih menulis `v4.14.10-rc2`; data mentah menang, jadi Canon perlu dikoreksi (memerlukan konfirmasi Peneliti; bukan perubahan sesi ini).

---

## 4. Batas status

1. **Rancangan diterima**, bukan rule aktif. `local_rules.xml` di manager **belum** dipasang.
2. **`wazuh-logtest` sudah dijalankan 13 Des 2026** (lihat `CATATAN_PEMBIMBING_2026-12-13_langkahB_hasil.md`): 100310 cocok **16/16** baris, 100311 menyala **2×**; hasilnya **uji unit rule**, bukan kinerja.
3. **Belum ada ronde H1.** r2 adalah **design-set** (observasional + kandidat), **bukan H0**; H0 harus diukur ulang dengan skrip/kadens identik.
4. **Angka 490 EXECVE / 0 alert level ≥ 5** pada r2 tetap milik K-02a; rancangan E0b tidak mengubahnya.
5. Langkah B **sudah dilaksanakan** 13 Des 2026 (`846243c`) dan **sudah dipulihkan**; rule **tidak** terpasang, manager kembali ke default. Ringkasan: `CATATAN_PEMBIMBING_2026-12-13_langkahB_hasil.md`.

---

## 5. Apa yang akan membuatnya menjadi “hasil”

1. Bekukan `kandidat_e0b_local_rules.xml` dengan hash dan timestamp.
2. Jalankan **H1 (tuned)** dan **H0 (default)** dengan skrip v3 identik, satu hari kalender masing-masing.
3. Jangan mengubah rule setelah melihat hasil H1.
4. Laporkan recall per teknik + CI Wilson 95%, FP per subkelas BENIGN, dan rata-rata alert per iterasi; **10/10 design-set tidak masuk tabel hasil**.
5. Bila H1 tidak lebih baik dari H0, tulis apa adanya; jangan menyetel ulang pada hold-out.

---

## 6. Risiko terbuka (untuk dijawab di H1/logtest)

1. **~~Logtest dan rule frekuensi~~ — TERJAWAB 13 Des (`846243c`):** `frequency` **dimodelkan** di `wazuh-logtest`; 100311 menyala 2× (serial 5577, 5604) pada 16 baris berurutan dengan `frequency=8`, tanpa mengubah ambang. Dugaan awal saya bahwa state frekuensi tidak dimodelkan **salah** dan dikoreksi di `CATATAN_PEMBIMBING_2026-12-13_langkahB_hasil.md` §4. **Masih terbuka:** `ignore=60` tidak menahan tembakan kedua (jarak 2,06 dtk) → K-12/RF-01.
2. **Field bawaan mungkin tidak memisahkan harness dari ART:** 100310 akan mengenai semua shell `exec_detection` pengguna, termasuk 49 proses harness/iterasi. Itu **diterima sebagai desain**; besarnya alert volume harus diukur.
3. **`ignore=60`** dapat menelan burst kedua dalam satu menit; perlu diuji dengan B_near_miss dan iterasi berjeda.
4. **Level 3 pada 100310** menambah alert level 3; pastikan tidak mengubah ambang `level ≥ 5` untuk evaluasi T1059.004 (100311 level 8 yang dinilai).
