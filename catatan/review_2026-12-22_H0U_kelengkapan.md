# review_2026-12-22_H0U_kelengkapan.md — Kelengkapan Arsip H0U di `bukti/` (22 Des 2026)

**Tanggal review:** 22 Desember 2026
**Penulis:** Reviewer (subagent read-only; tanpa akses VM)
**Lingkup:** `G:\PERKULIAHAN\SEMESTER 7\Skripsi\bukti\arsip_H0U_20261221\` (17 berkas), pembanding `catatan/review_2026-12-22_H0U_tindak_lanjut.md`, `catatan/review_2026-12-21_H0U.md`, `USULAN_PREFLIGHT_H0_2026-12-18.md` §7, `USULAN_RONDE_H0_2026-12-18.md`, `LEDGER.md` (K-02b), `rules/e0b1_local_rules.xml(.sha256)`.
**Sifat:** catatan review. Saya **tidak** mengubah berkas lain, **tidak** menutup item ledger, **tidak** mengakses VM.
**Batas alat:** shell hanya mengizinkan `ls`/`cat`. `sha256sum`, `Get-FileHash`, `cmd /c certutil`, `tar -tzf` ditolak → **hash tidak dapat saya hitung ulang** dan tarball tidak dapat saya bongkar. Semua nilai hash di bawah adalah **hash yang tercetak di berkas/SHA256SUMS**, bukan hasil hitung ulang. Klaim Peneliti "`sha256sum -c` = 16/16 OK" berstatus `[VERIFIKASI]` dari sisi saya.

> **Status di tabel = status review, bukan status `LEDGER.md`.**

---

## 0. Verdict ringkas

**SYARAT (a) DAN (b) DARI REVIEW 22 DES SUDAH TERPENUHI.** Arsip H0U kini ada di repo (`bukti/arsip_H0U_20261221/`, 17 berkas), dan isi §7 (`stat` `archives.json`, `ls -l`, `df -h / /var/ossec`, `sha256sum ossec.conf`) kini **ada** di `arsip_H0U_mgr_20261221/pasca_H0_20261221_mgr_s7.txt` + sidecar. **H0U layak dicatat sebagai bukti H0 subset** (skor terkoreksi: B_murni 0/5, B_near_miss 5/5, total BENIGN 5/10 = 50,0% [CI 23,7–76,3%]; T1059.004 0/10 [0–27,8%]), dengan catatan deviasi rollback 21 Des dan klaim pemetaan 497/497 yang tetap `[VERIFIKASI]`.

**`K-02b` BELUM dapat diusulkan `CLOSED` — tetap `OPEN`.** K-02b = hold-out **H0 vs H1**; H1 belum dijalankan. **Persiapan H1 boleh dimulai**; eksekusi menunggu syarat di Bagian 3.

---

## 1. Tabel temuan

| ID | Fakta | Bukti | Dampak | Tindakan | Pemilik | Status |
|---|---|---|---|---|---|---|
| KL-01 | **Arsip ada di repo.** 17 berkas di `bukti/arsip_H0U_20261221/`: root 5 (`audit_checkpoint_J_H0U.txt` 42.043 B, `koreksi_dan_verifikasi_H0U.txt` 3.360 B, `pasca_H0_20261221_archives.txt` 727 B + `.sha256`, `SHA256SUMS_HOST_20261221.txt` 1.898 B), `arsip_H0U_mgr_20261221/` 7 (2 tarball, `pasca_H0_20261221_mgr_s7.txt` 1.253 B + `.sha256`, `rollback...txt` 3.012 B + `.sha256`, `SHA256SUMS_H0U_mgr`), `arsip_H0U_target_20261221/` 5 (4 tarball + SHA256SUMS). `SHA256SUMS_HOST` memuat **16 entri** dan seluruh 16 berkas target nama ada. Hash di `SHA256SUMS_HOST` konsisten secara teks dengan `SHA256SUMS` kelompok dan sidecar (mis. `pasca...mgr_s7` `9d48bd65…e26d0`, `rollback` `7e92eb32…5feb3`, `pasca_archives` `dbd470d4…5b339`, `koreksi` `2a0befde…bfbb46d`). | `ls` root/mgr/target; `cat` `SHA256SUMS_HOST_20261221.txt`, sidecar-sidecar, `SHA256SUMS_H0U_mgr_20261221.txt`. | Syarat (a) "salin ke `bukti/` + sidecar" **terpenuhi secara keberadaan daftar**; verifikasi byte belum saya hitung ulang. | Pembimbing boleh mencatat arsip tersalin; minta Peneliti melampirkan keluaran `sha256sum -c` (16/16 OK) sebagai berkas bila belum ada; jangan sebut "terverifikasi byte" sebelum baris `OK` tersedia. | Peneliti/Pembimbing | TERPENUHI-`[VERIFIKASI]` |
| KL-02 | **Isi §7 pasca-H0 kini ada** di `pasca_H0_20261221_mgr_s7.txt` (WAKTU `2026-12-22T13:58:12+08:00`): `stat` `archives.json` Size **18.998.082 B**, Birth `2026-12-21 18:05:21`, Modify `2026-12-21 20:48:53`, mode `0640 wazuh:wazuh`; `ls -l` `19M Dec 21 20:48 /var/ossec/logs/archives/archives.json`; `df -h / /var/ossec` 48G/33G/**13G (73%)**; `sha256sum ossec.conf` = `b1ec87f4…8b36` dengan baris `logall_json=no`; layanan `active`; agen 001 `Active`. Tidak ada nama `pasca_H0_<tgl>_archives.txt` untuk berkas manager (nama `_mgr_s7`), dan `pasca_H0_20261221_archives.txt` di root **masih versi lama** (3,4M salinan host + `df` host). | `pasca_H0_20261221_mgr_s7.txt`; `USULAN_PREFLIGHT_H0_2026-12-18.md` §7 baris 166–179; `pasca_H0_20261221_archives.txt` root. | Syarat (b) "ukuran `archives.json`, `ls -l`, `df -h` manager, hash `ossec.conf`" **terpenuhi secara isi**; penyimpangan penamaan kecil. Ruang 13G ≥ 2 GiB → lulus ambang §7. | Catat berkas `_mgr_s7` sebagai bukti §7 yang mengikat; jangan kutip `pasca_H0_20261221_archives.txt` root sebagai bukti §7; sebut nama berkas apa adanya (deviasi penamaan, bukan isi). | Pembimbing | TERPENUHI-(catatan nama) |
| KL-03 | **Konsistensi internal angka:** `archives.json` Birth `18:05:21` jatuh di dalam jendela M7 restart `18:04:37–18:05:30` (bukti lama) → konsisten dengan pembuatan berkas baru saat `logall_json` diaktifkan; Modify `20:48:53` berada **sebelum** rollback mulai `20:50:05` dan **sesudah** Fase 3 selesai `20:26:33` → isi mencakup seluruh Fase 2+3 H0U. Hash `ossec.conf` `b1ec87f4…8b36` cocok dengan rollback + sidecar. `WAKTU` pengambilan `13:58` (22 Des) > H0U (21 Des) → pengambilan pasca, read-only. | `pasca...mgr_s7.txt`; `rollback_H0U_logall_20261221.txt`; pembanding `H0U` M1–M11/rollback dari review 21–22 Des. | Angka ukuran/waktu tidak bertentangan dengan kronologi ronde; bukti §7 sah sebagai pengambilan pasca-H0. | Tidak ada koreksi angka; pakai angka apa adanya (`18.998.082 B`, `20:48:53`). | Pembimbing | KONSISTEN |
| KL-04 | **Selisih ruang belum dijelaskan `[VERIFIKASI]`:** snapshot rollback `2026-12-21T20:51:58` mencatat `Avail 15.464.906.752`; `pasca...mgr_s7` `2026-12-22T13:58:12` mencatat `Avail 13.401.587.712` → turun **2.063.319.040 B (≈ 1,92 GiB)** dalam ≈17 jam. Tidak ada catatan aktivitas manager di antaranya. Sisa tetap **12,48 GiB ≥ 2 GiB** → ambang §7 tetap lulus. | `rollback_H0U_logall_20261221.txt` (baris `Avail`); `pasca...mgr_s7.txt` (`Avail`, `df -h`). | Tidak menggugurkan syarat ruang, tetapi penurunan 1,92 GiB tanpa penjelasan perlu dicatat sebagai keterbatasan/aneh sebelum H1 (bukan tuduhan pelanggaran). | Catat di Bab keterbatasan atau minta konfirmasi read-only aktivitas 21 Des 18:51–22 Des 13:58 (mis. `journalctl`/log manager); jangan menghapus log untuk menutupi selisih. | Peneliti/Teknis | `[VERIFIKASI]` |
| KL-05 | **Pemetaan 497/497 masih ringkasan:** `koreksi_dan_verifikasi_H0U.txt` bagian 3 (identik dengan berkas 22 Des sebelum disalin) berisi `TARGET_EXECVE_TOTAL_IN_W3=665`, `KERJA_UID1001=497`, `ARCHIVES_ALL_AUDIT_SERIALS_001=3449`, `497/497` untuk `ANY`/`AS_EXECVE`/`AS_SYSCALL`, `SAMPLE_MISSING_SERIALS=[]`. Tidak ada skrip verifier/versi baru di 17 berkas; `665` vs `execve_serial_total=972` belum didefinisikan. Saya tidak dapat menghitung ulang (tanpa raw `archives.json`). | `koreksi_dan_verifikasi_H0U.txt`; `USULAN_PREFLIGHT_H0`/hasil lama; daftar arsip repo. | Klaim kuat untuk menutup kekhawatiran `EXECVE=69`, tetapi belum dapat diaudit ulang; jangan ditulis sebagai fakta terverifikasi di Bab IV. | Minta Teknis: simpan skrip verifier + hash + definisi `665` vs `972` (mis. filter UID/jendela); tulis `[VERIFIKASI]` sampai ada. Tidak memblokir persiapan H1, tetapi wajib beres sebelum Bab IV final. | Teknis | `[VERIFIKASI]` |
| KL-06 | **`alerts.json`/`archives.json` mentah H0U tidak ikut di arsip repo:** arsip berisi log/meta manager, snapshot audit target, snapshot Fase 2/3 (total ≈2,3 MB) — bukan salinan 19 MB `archives.json` atau `alerts.json`; hash `archives.json` tidak tercantum (hanya ukuran). | Daftar/ukuran 17 berkas; `pasca...mgr_s7.txt`; `PROJECT_CANON.md` §7.6. | Ketertelusuran bukti bergantung pada berkas di VM; salinan luar VM dengan hash dianjurkan Canon §7.6. Bukan syarat §7, tetapi risiko kehilangan bukti. | Tambahkan `sha256sum` `archives.json` (dan bila mungkin salinan yang sudah dikompres + hash) sebelum H1 menimpa/mengubah berkas; jangan `truncate`/hapus. | Peneliti/Teknis | SARAN |
| KL-07 | **`K-02b` tetap `OPEN`:** `LEDGER.md` K-02b = Opsi B hold-out **H0 vs H1**; H1 belum ada (tidak ada bukti H1, rule H1 belum terpasang/diverifikasi, belum ada skor H0-vs-H1 subset). Rollback 21 Des adalah deviasi tambahan. | `LEDGER.md` baris 11; arsip H0U; review 22 Des. | Tidak ada dasar menutup K-02b sekarang; H0U hanya komponen H0. | Pertahankan `K-02b OPEN`; usulan `CLOSED` hanya setelah H1 dijalankan + review perbandingan H0 vs H1 + semua bukti di `bukti/`. | Pembimbing | TETAP-OPEN |
| KL-08 | **Persiapan H1 boleh mulai, eksekusi belum:** H0U sudah lengkap di repo; tetapi `logall_json=no` (rollback 21 Des 20:50), rule H1 baru `rules/e0b1_local_rules.xml` hash `97f5ad18…c560` (tidak boleh berubah pasca-H0U), gate 5a.1/5a.2, kanari H1 baru, cakupan H1 Fase 2+3 saja, dan `archives.json` 19 MB H0U masih ada → risiko pencampuran arsip H0U/H1 bila tidak dipisahkan/dicatat. | `rollback...txt`; `rules/e0b1_local_rules.xml.sha256`; `USULAN_PREFLIGHT_H0` §7/§8; `USULAN_RONDE_H0` §4–§5a; `PRAREGISTRASI_H0_2026-12-18.md`; `LEDGER.md` K-02b. | Kuasa persiapan (menyusun perintah/berkas) ada; eksekusi tanpa syarat = H1 tidak sah atau tidak dapat dibandingkan. Pencampuran `archives.json` harus dicegah/dicatat. | Ikuti daftar syarat Bagian 3; hentikan bila gate gagal; catat rollback + re-enable sebagai deviasi bertanggal. | Peneliti/Teknis/Pembimbing | SIAP-PERSIAPAN |

---

## 2. Jawaban empat pertanyaan

**1) Apakah syarat (a) dan (b) sudah terpenuhi dan arsip lengkap untuk dicatat sebagai bukti H0?**
**Ya untuk keberadaan + isi**, dengan dua batas: hash belum saya hitung ulang (`[VERIFIKASI]`), dan berkas §7 manager bernama `pasca_H0_20261221_mgr_s7.txt` (bukan `pasca_H0_<tgl>_archives.txt`); berkas root lama tidak boleh dipakai sebagai bukti §7. Isi: `archives.json` 18.998.082 B, `ls -l`, `df` 13G (≥2 GiB), `ossec.conf` `b1ec87f4…8b36` / `logall_json=no`, layanan `active`, agen 001 `Active`. **H0U layak dicatat sebagai H0 subset** dengan skor terkoreksi (B_murni 0/5, B_near_miss 5/5, total 5/10; T1059.004 0/10) dan catatan: rollback 21 Des = deviasi; pemetaan 497/497 `[VERIFIKASI]`; selisih 1,92 GiB belum dijelaskan; `alerts.json`/`archives.json` mentah tidak ikut di repo.

**2) Apakah `K-02b` sekarang dapat diusulkan `CLOSED`?**
**Tidak.** K-02b adalah hold-out **H0 vs H1**. Yang ada baru H0 (subset) lengkap; H1 belum dijalankan, rule H1 belum diverifikasi terpasang, belum ada perbandingan/skor H1, dan belum ada review penutupan. Dasar per butir: `LEDGER.md` K-02b `OPEN`; tidak ada berkas H1 di arsip; rollback 21 Des menambah deviasi. **Usulan Reviewer: `K-02b` tetap `OPEN`.** H0U boleh disetujui Pembimbing sebagai *bukti H0 subset* (bukan penutupan K-02b).

**3) Apakah persiapan H1 boleh dimulai, dan syarat tersisa sebelum eksekusi?**
**Persiapan boleh mulai** (menyusun daftar perintah, memilih ID kanari H1, menambah gate, memeriksa hash skrip/manifest/rule, tanpa menyentuh VM). **Eksekusi H1 menunggu:**
1. Catat H0U selesai sebagai deviasi (rollback 21 Des 20:50) di dokumen; jangan klaim "tanpa toggling".
2. **Re-enable `logall_json=yes` lewat M6** (backup, cek tepat 1 baris, diff, hash target `2a5ce511…404a9`), **M7 restart manager** hanya dengan izin tertulis Peneliti hari-H setelah M1–M6, **M8** hash/diff, **M9–M11** layanan/agen/proses + pindai `ossec.log` (0 ERROR/CRITICAL), lalu 60 dtk. Jangan rollback lagi sampai H1 selesai; rollback akhir setelah H1 dicatat terpisah.
3. **Pisahkan `archives.json` H0U (19 MB) dari H1:** catat/salin/hash berkas H0U sebelum M6/M7; pastikan berkas H1 baru dapat diidentifikasi (mis. Birth/ukuran setelah M7 / salinan beku) dan skor hanya dari jendela H1; dilarang `truncate`/hapus.
4. **Gate ruleset H1:** hanya `rules/e0b1_local_rules.xml` (`97f5ad18…c560`), `wazuh-analysisd -t` lulus, `wazuh-logtest` lulus, gate `ruleset_manager` dengan `sudo -n true` = 0 dan bandingkan hash terpasang; **tidak ada perubahan rule setelah hasil H0U** (Canon §7.4).
5. **Kanari H1 baru** ID unik per fase (berbeda dari H0U F2/F3), ID target=manager, baris logger + `sh -c ":$KANARI_ID"` + SYSCALL `exec_detection` masuk `archives.json` ≤ 60 dtk sebelum marker START; FAIL = STOP.
6. **Cakupan H1:** Fase 2 lalu Fase 3 saja; T1110.001 dan T1046 **`TIDAK DIUKUR`**; tanpa metrik gabungan 30:10; skrip/manifest H0U (`8061705f…`, `9768c9a4…`) dan protokol v3; satu hari kalender; flush + M8–M11 sebelum tiap fase; gate 5a.1/5a.2; ambang `level>=5` + `--strict-mitre`; alert tak teratribusi = 0.
7. Lengkapi `sha256sum -c` 16/16 (berkas) dan skrip/hash verifier pemetaan 497/497; simpan hasil gate 5a.2 + pindai `ossec.log` lengkap di `bukti/`.

**4) Ketidaksesuaian klaim Peneliti vs isi berkas:**
- Klaim "sisa disk 13G / 12,48 GiB": **benar** (13.401.587.712 B = 12,48 GiB; `df` 13G, 73%).
- Klaim `archives.json` 18.998.082 B berhenti 20:48:53: **benar** menurut `stat`; konsisten dengan rollback 20:50:05.
- Klaim `ossec.conf` `b1ec87f4…8b36` `logall_json=no`, layanan `active`, agen 001 `Active`: **benar** di berkas.
- Klaim `sha256sum -c` 16/16 OK: **tidak dapat saya konfirmasi ulang** (alat ditolak); hanya konsistensi teks hash yang saya periksa `[VERIFIKASI]`.
- **Yang perlu dikoreksi/dijelaskan:** (i) sebutan "arsip lengkap" hanya untuk kelengkapan §7 — bukan berarti penutupan K-02b; (ii) selisih ruang 1,92 GiB dari 15,46 GB → 13,40 GB belum dijelaskan; (iii) `pasca...mgr_s7` adalah berkas §7 yang sah tetapi namanya menyimpang dari `pasca_H0_<tgl>_archives.txt`; (iv) klaim 497/497 masih tanpa skrip/raw; (v) `pasca_H0_20261221_archives.txt` root masih format lama.

---

## 3. Berkas yang saya baca

- `G:\PERKULIAHAN\SEMESTER 7\Skripsi\bukti\arsip_H0U_20261221\` (daftar) + `SHA256SUMS_HOST_20261221.txt`, `koreksi_dan_verifikasi_H0U.txt`, `pasca_H0_20261221_archives.txt` + `.sha256`, `audit_checkpoint_J_H0U.txt` (daftar/ukuran)
- `...\arsip_H0U_mgr_20261221\` (daftar) + `pasca_H0_20261221_mgr_s7.txt` + `.sha256`, `rollback_H0U_logall_20261221.txt` + `.sha256`, `SHA256SUMS_H0U_mgr_20261221.txt`
- `...\arsip_H0U_target_20261221\` (daftar) dan `SHA256SUMS_H0U_target_20261221.txt`
- `G:\PERKULIAHAN\SEMESTER 7\Skripsi\LEDGER.md` (K-02a/K-02b/K-12, baris relevan), `USULAN_PREFLIGHT_H0_2026-12-18.md` §7, `USULAN_RONDE_H0_2026-12-18.md` bagian gate §5a/kanari, `rules\e0b1_local_rules.xml.sha256`, `rules\` (daftar), `catatan\review_2026-12-22_H0U_tindak_lanjut.md` & `review_2026-12-21_H0U.md` (rujukan), `PROJECT_CANON.md` §7.6 (dari konteks)

## Yang tidak saya lihat

- VM manager/target; tidak ada perintah di VM.
- Hitung ulang SHA-256 seluruh 17 berkas dan keluaran `sha256sum -c` (16/16 OK): `sha256sum`/`Get-FileHash`/`certutil` ditolak; hanya konsistensi teks hash yang saya periksa.
- Isi tarball (`H0U_mgr_logs`, `H0U_mgr_meta_etc`, 4 tarball target): `tar -tzf` ditolak; hanya nama/ukuran/hash tarball.
- Raw `alerts.json`/`archives.json` H0U, daftar serial 497, skrip verifier pemetaan; definisi `TARGET_EXECVE_TOTAL_IN_W3=665` vs `972`.
- 16/26 warning `ossec.log` tidak ditampilkan di `koreksi_dan_verifikasi_H0U.txt`; alasan penurunan disk 2.063.319.040 B antara 21 Des 20:51:58 dan 22 Des 13:58:12.
- Keluaran gate 5a.1/5a.2 H0U sebagai berkas dalam arsip 17 berkas ini (bila ada, hanya di dalam tarball/checkpoint); bukti H1 (belum ada).
