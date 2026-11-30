# Catatan Reviewer untuk Agent Asisten Penelitian

> **ERRATA 30 Nov 2026 (berlaku untuk bagian EXECVE/T1059.004):** Asisten Teknis melaporkan kernel audit `enabled 0` sejak 26 Nov 16:20:31 hingga 23:34, sehingga run T1059.004 (17:17:25-17:20:42) kemungkinan besar tidak menghasilkan EXECVE. Ini konsisten dengan hasil hitung ulang 0 di jendela itu dan menjelaskan angka 983 (total isi file, sebagian besar sebelum 16:20:31). Maka FN T1059.004 **tercemar telemetri** dan celah cakupan ruleset hanya terbukti laten via `wazuh-logtest`. Status bukti: DUGAAN-KUAT (K-01). Rujukan: `PROJECT_CANON.md` Bagian 4. Bagian lain di dokumen ini tidak berubah, kecuali kalibrasi rule kompensasi T1110 (K-07: 5760 per iterasi = 5 pada 8 iterasi dan 4 pada iterasi 2 dan 7, sehingga `frequency=5/timeframe=30` tanpa margin).

**Topik:** Evaluasi & tuning ruleset Wazuh (T1110.001, T1059.004, T1046, BENIGN)
**Status baseline:** Run resmi 26 Nov 2026 selesai (TP=10, FN=20, FP=10, TN=0; unattributed=0).
**Peran dokumen ini:** hasil review analitis atas data baseline. Isinya temuan terverifikasi, koreksi klaim, keputusan desain yang disarankan, dan item yang masih harus diverifikasi. Dokumen ini bukan perintah eksekusi buta. Setiap item bertanda **[VERIFIKASI]** harus dicek dengan data sebelum dipakai dalam tulisan.

---

## 1. Temuan terverifikasi dari data baseline

### 1.1 Komposisi alert (dari `classification_audit.csv`, 385 baris = 384 alert + header)
| Skenario | Rule (level): jumlah |
|---|---|
| BENIGN (FP, 47) | 5760 (5): 20 · 5503 (5): 18 · 40112 (12): 7 · 5551 (10): 2 |
| T1110.001 (TP, 90) | 5760 (5): 48 · 5503 (5): 36 · 5551 (10): 4 · 5763 (10): 2 |
| T1059.004 | 0 alert level >= 5 |
| T1046 | 0 alert level >= 5 |
| Di bawah ambang (63) | 5501, 5502, 5715, 5402, 502 (semua level 3) |
| Pra/post (184) | 90 (jam manager belum sinkron, 01:31-05:38) + 80 (persiapan/instalasi paket, 16:34-16:52) + 14 (penyalinan file pasca-eksperimen, 17:59-18:03) |

Rekonsiliasi: 384 - 184 - 63 = 137 = 47 FP + 90 TP. Konsisten.

### 1.2 T1110.001 per iterasi
- Iterasi 1, 3, 4, 6, 8, 10: hanya rule level 5 (5760, 5503).
- Iterasi 2, 5, 7, 9: ada 5551 (level 10); iterasi 2 dan 7 juga 5763.
- **Kesimpulan: 6 dari 10 "TP" hanya diselamatkan rule yang menyala pada satu kegagalan login.**

### 1.3 Ambang rule frekuensi bawaan (terverifikasi dari file ruleset)
| Rule | Level | Ambang | Catatan |
|---|---|---|---|
| 5551 (PAM) | 10 | 8 kegagalan / 180 detik | berasal dari 5503, `same_source_ip` |
| 5763 (sshd) | 10 | 8 kegagalan / 120 detik, `ignore=60` | berasal dari 5760, `same_source_ip` |
| 40112 | 12 | `timeframe=240` | kegagalan diikuti sukses dari IP sama (lihat 2.4 untuk status verifikasi) |

Hydra mengirim sekitar 5 percobaan per iterasi (5 password), yaitu di bawah ambang 8. Jeda antar iterasi hanya 5 detik. Kegagalan dari iterasi sebelumnya ikut terhitung, sehingga 5551 menyala selang-seling (iterasi 2, 5, 7, 9) dan 5763 hanya dua kali. **Deteksi level 10 pada T1110 bergantung pada akumulasi lintas iterasi.**

### 1.4 Rule 40112 dan independensi iterasi
- 7 alert 40112, semuanya jatuh **di dalam** jendela iterasi 4-10 (diverifikasi terhadap `markers.txt`). Tidak ada di iterasi 1-3. Polanya sesuai penumpukan lintas iterasi dalam jendela 240 detik.
- Iterasi BENIGN berjarak sekitar 48 detik dan tiap iterasi menghasilkan 2 kegagalan PAM, sehingga 5551 (8 kegagalan / 180 detik) menyala di iterasi 4 dan 8. Ini menjelaskan mengapa 5503 hanya 18x, bukan 20x: di dua iterasi itu 5551 menggantikan satu 5503.
- **Kadens salah-ketik di BENIGN (2x per 48 detik dari IP sama) tidak realistis.** FP level >= 10 di BENIGN adalah akibat kadens eksperimen, bukan perilaku admin normal.

### 1.5 Sensitivitas ambang (dihitung dari data, tanpa eksekusi ulang)
| Ambang level | TP T1110 | FP BENIGN |
|---|---|---|
| >= 5 | 10/10 | 10/10 |
| >= 10 | 4/10 | 7/10 |
| >= 12 | 0/10 | 7/10 |

Rule 40112 (level 12) hanya menyala di BENIGN, tidak pernah di T1110. Menaikkan ambang level menurunkan TP lebih cepat daripada FP. **Level bukan pembeda yang baik.**

### 1.6 Topologi
- Hydra dan simulasi benign menarget `127.0.0.1`. Seluruh 90 alert T1110 punya `srcip=127.0.0.1` (terverifikasi).
- Scan T1046 menarget `192.168.56.20`, IP server itu sendiri. **[VERIFIKASI]** nilai `IN=`/`SRC=` pada log iptables (kemungkinan `IN=lo`).
- Penyerang dan korban adalah satu mesin. Ini keterbatasan realisme yang harus ditulis.

### 1.7 Workload
- T1059.004: hanya 4 sub-tes ART offline (#1, #5, #9, #11), tiap iterasi diakhiri `-Cleanup`.
- BENIGN: hanya perintah admin sederhana (`uname`, `uptime`, `df`, `free`, `ps`, `ls`, `systemctl`, `cat`) ditambah 2 salah ketik password. Tidak ada aktivitas benign yang mirip eksekusi skrip (curl, python -c, cron, skrip bash admin) maupun yang mirip scanning.

### 1.8 Rule kustom T1046 dan telemetri iptables (terverifikasi dari file)
- Rule iptables target: `-A INPUT -p tcp -m conntrack --ctstate NEW -m multiport --dports 1:21,23:1024 -m limit --limit 1/sec --limit-burst 120 -j LOG --log-prefix "IPT-SCAN-IN "`. Tidak ada pembatasan interface atau sumber.
- `local_rules.xml.disabled` memuat rule 100210 (level 3, `if_sid 4100`, `match "IPT-SCAN-IN "`) dan 100211 (level 8, `frequency=20`, `timeframe=60`, `ignore=60`, `same_source_ip`, MITRE T1046). Rule contoh bawaan `100001` (srcip 1.1.1.1) juga ada di file itu dan tidak relevan.
- **Telemetri T1046 praktis jenuh oleh rate limit.** Anggaran log = burst 120 + isi ulang 1/detik. Run resmi berlangsung 122 detik (17:54:18-17:56:20), sehingga batas atasnya sekitar 120 + 122 = 242 event. Teramati 233. Gladi bersih mencatat 120 alert, tepat sama dengan ukuran burst. Jumlah event mengukur kapasitas rate limiter, bukan intensitas scan.
- **Hipotesis [VERIFIKASI]:** distribusi per iterasi sangat tidak merata. Iterasi 1 kira-kira 120 event (menghabiskan burst), iterasi 2-10 kira-kira 12-13 event masing-masing (siklus iterasi 13 detik x 1/detik). Rata-rata "23 per iterasi" menyesatkan. Hitung per jendela iterasi dari log kernel/journal target.
- **Konsekuensi untuk 100211 (`ignore=60`):** setelah menyala sekali, rule diam 60 detik. Dengan 10 iterasi dalam sekitar 122 detik, rule kemungkinan hanya menyala sekitar 2-3 kali, sehingga recall per iterasi dibatasi oleh `ignore` dan siklus iterasi, bukan oleh kemampuan deteksi. Efek yang sama membatasi 5763 pada T1110.

---

## 2. Koreksi klaim dan inkonsistensi yang harus dibereskan di dokumen

### 2.1 KOREKSI: klaim "bukan collection gap" untuk T1046
- Klaim lama: 233 event `IPT-SCAN-IN` "terverifikasi masuk ke sistem".
- Fakta: 233 dihitung dari log kernel **di target**. `grep "IPT-SCAN-IN IN=" ~/hasil_resmi/alerts.json` menghasilkan **0 baris**.
- Bukti penerimaan di manager berasal dari `~/hasil_baseline/alerts.json` (gladi bersih): 119 alert rule kustom `100210` (level 3) dan 1 alert `100211` (level 8). Ini terjadi saat **rule kustom aktif**, bukan ruleset default.
- Hipotesis **[VERIFIKASI]**: pada ruleset default, event firewall berlevel 0 sehingga tidak ditulis ke `alerts.json`. Cara cek: `wazuh-logtest` dengan satu baris `IPT-SCAN-IN` contoh, atau `logall_json` jika aktif.
- Redaksi yang disarankan: *"Event IPT-SCAN-IN tercatat di log kernel target (233 event pada run resmi). Penerimaan dan decoding oleh manager dibuktikan pada pengujian pendahuluan dengan rule kustom 100210; pada run baseline resmi event tersebut tidak menghasilkan alert."* Kesimpulan *coverage gap* tetap berlaku.

### 2.2 EXECVE: 983 vs +7.690
- `grep -c "type=EXECVE" audit.log` menghitung **total isi file**, bukan selisih. Pada 29 Nov nilainya 4.885 (file terus tumbuh).
- Rotasi `audit.log.1`-`.3` terjadi 26 Nov 00:17-00:21, sebelum run resmi, sehingga tidak ada rotasi saat run resmi.
- Angka yang valid untuk run resmi adalah selisih yang dicetak skrip T1059 ("`type=EXECVE` bertambah: N") atau hitungan per jendela waktu. **[VERIFIKASI]** dan ganti angka 983 di jurnal dan Bab IV.
- Selisih besar antara gladi bersih (+7.690) dan run resmi harus dijelaskan (kemungkinan sub-tes ART berbeda atau mode berbeda). **[VERIFIKASI]**
- **Hasil hitung ulang per jendela (17:17:25-17:20:42, semua `audit.log*`) = 0.** Zona waktu target `+08` sama dengan eksperimen, jadi bukan masalah zona waktu. Hasil 0 bertentangan dengan 983/4.885 total EXECVE, sehingga penyebabnya (parsing, rentang timestamp audit, atau hal lain) harus ditemukan. **Jangan memakai angka 0 maupun 983 di tulisan sebelum ini beres.** Diagnosis: lihat contoh baris `type=EXECVE`, rentang epoch EXECVE yang ada di semua file, dan bandingkan dengan `ausearch -i -m EXECVE -ts 11/26/2026 17:17:25 -te 11/26/2026 17:20:42`. Jika benar tidak ada EXECVE di jendela itu, bukti *collection gap vs coverage gap* untuk T1059.004 runtuh dan harus ditulis ulang.
- **RISIKO BUKTI:** `audit.log` sudah 8,2 MB (batas 8 MB), `num_logs=5`. Rotasi berikutnya menghapus file tertua. Cadangkan segera: `sudo cp -a /var/log/audit ~/hasil_eksperimen/audit_backup_<tanggal>`.

### 2.3 Lain-lain
- Nama skrip tidak konsisten (`t1059_exec_v2.sh` vs `t1059_execution_v2.sh`). Seragamkan.
- `--since` run resmi memakai waktu selesai *flush* (16:53:14), bukan `BENIGN-iter1-START` (16:53:31). Jelaskan di metodologi.
- Jurnal mencatat `grep -c "Failed password"` = 167 sebagai hasil Fase 2, padahal itu total isi `auth.log` (termasuk sisa gladi bersih). Selisih yang valid ada di output skrip (ekspektasi sekitar 50; alert 5760 teramati 48).

### 2.4 Item terbuka lain
- **[VERIFIKASI]** Skrip benign tidak punya login sukses yang disengaja, tetapi rule 5715 (login sukses) muncul tiap iterasi dan 40112 membutuhkannya. Telusuri `full_log` 5715 di jendela BENIGN untuk mengetahui sumbernya (kemungkinan autentikasi berbasis kunci atau mekanisme `sshpass`).
- Isi rule 100210/100211 sudah diketahui (lihat 1.8). Yang masih perlu **[VERIFIKASI]**: jumlah event `IPT-SCAN-IN` per jendela iterasi, dan berapa kali scan dijalankan saat validasi 100211 (hanya 1 alert level 8 di gladi bersih).

---

## 3. Ancaman validitas yang harus ditulis di bab keterbatasan
1. **Definisi FP:** FPR 100% adalah artefak desain workload (salah ketik password dengan kadens tidak realistis). Tidak ada iterasi benign murni, sehingga belum terbukti bahwa aktivitas admin saja menghasilkan 0 FP.
2. **Independensi iterasi:** jeda 5 detik (T1110) dan 48 detik (BENIGN) lebih pendek dari timeframe rule (120/180/240 detik).
3. **Penyerang = korban** (`127.0.0.1`; scan IP sendiri).
4. **Sampel kecil** (n=10 per skenario). Sertakan interval Wilson 95%. Contoh: 10/10 memberi CI sekitar 72-100%.
5. **Rate limit iptables** (`1/sec`, burst 120, setara 60/min) membatasi telemetri T1046. Total 233 event hampir sama dengan batas atas anggaran log (sekitar 242 untuk 122 detik), dan distribusi per iterasi kemungkinan sangat tidak merata (lihat 1.8).
6. **Workload sempit:** 4 sub-tes ART untuk T1059.004; benign tanpa aktivitas mirip-serangan.
7. **Wazuh v4.14.10-rc2** (release candidate).
8. **Risiko overfitting:** data baseline sudah dilihat saat merancang rule.
9. Metrik gabungan (Precision 50%, F1 40%) bergantung pada rasio kelas 30:10. Jadikan **metrik per teknik** sebagai hasil utama.

---

## 4. Rekomendasi desain: ronde hold-out (disarankan)

Tujuan: membuktikan rule tuning bekerja pada data yang **tidak dipakai untuk merancangnya**.

### 4.1 Pembagian peran data
- **Data desain** = baseline resmi 26 Nov (sudah terpapar). Boleh dipakai untuk merancang dan mengkalibrasi rule.
- **Data validasi** = ronde baru (hold-out). **Bekukan dulu** `local_rules.xml` (simpan hash dan timestamp) sebelum ronde dimulai. Tidak boleh ada perubahan rule sesudah melihat hasil.

### 4.2 Perbaikan desain eksekusi
| Aspek | Baseline | Hold-out |
|---|---|---|
| Jeda antar iterasi | 5-48 detik | >= 250 detik, atau restart manager + jeda 60 detik per iterasi (juga melampaui `ignore=60` dan mengisi ulang burst rate limit) |
| Password Hydra | 5 entri | >= 12 entri berbeda dari baseline, agar satu iterasi bisa melampaui ambang 8 |
| Sub-tes ART T1059.004 | #1, #5, #9, #11 | sub-tes lain yang offline-capable dan aman **[VERIFIKASI]** |
| Port T1046 | 1-1024 | rentang/mode lain (mis. rentang berbeda atau `nmap` mode berbeda), telemetri iptables tidak diubah |
| BENIGN | satu jenis | dipecah (lihat 4.3) |
| Sumber serangan | loopback | opsional: VM ketiga sebagai penyerang. Jika tidak, tulis sebagai keterbatasan |

### 4.3 Subkelas BENIGN
- **B-murni:** perintah admin, skrip bash admin, `curl` ke layanan lokal, `python3 -c`, cron job, health check `nc -z localhost <port>`, koneksi sah ke beberapa port. Tanpa kegagalan autentikasi.
- **B-near-miss:** 1 salah ketik lalu login sukses, **terisolasi** dengan jeda >= 250 detik antar kejadian.
- Laporkan FPR dan rata-rata alert per iterasi secara terpisah untuk tiap subkelas.

### 4.4 Perbandingan apple-to-apple
Alert dihasilkan saat ingest, jadi data yang sama tidak otomatis bisa dievaluasi dengan dua ruleset. Jalankan ronde hold-out dua kali dengan skrip dan parameter identik: (H0) ruleset default, (H1) ruleset tuned, dengan *flush state* sebelum tiap fase. Perbedaan antar-run harus diakui. Hasil baseline 26 Nov tetap dilaporkan sebagai hasil awal.

### 4.5 Jika waktu tidak cukup (jalur alternatif)
Tulis temuan Bagian 3 sebagai keterbatasan dan lakukan tuning pada data yang ada. Dalam kasus ini:
- bagi iterasi (mis. 1-5 desain, 6-10 validasi) dan akui bahwa sampel menjadi sangat kecil;
- jangan mengklaim generalisasi; bahasanya "perbaikan pada data eksperimen yang sama".

---

## 5. Pedoman tuning (guardrail untuk perancangan rule)
1. **Jangan memodifikasi file ruleset bawaan.** Gunakan `local_rules.xml` (ID >= 100000) dan `overwrite="yes"` bila mengubah rule bawaan.
2. **Jangan meredam 5760/5503 tanpa pengganti.** Tanpa rule frekuensi, TP T1110 bisa jatuh dari 10/10 ke sekitar 4/10 (bahkan 0/10 jika iterasi independen). Kalibrasi ambang rule frekuensi dengan ambang realistis untuk volume kecil, pada **data desain saja**.
3. **40112:** pertimbangkan menaikkan ambang frekuensi atau memperpendek `timeframe` lewat override. Pastikan jalur deteksi T1110 tidak ikut hilang.
4. **T1046:** kalibrasi ambang terhadap volume log pasca rate limit, **bukan** jumlah paket sebenarnya. Aktifkan kembali rule kustom (copy ke `local_rules.xml`, tanpa rule contoh 100001), lalu validasi pada hold-out. Perhatikan:
   - `ignore=60` pada 100211 membatasi recall per iterasi bila siklus iterasi sekitar 13 detik. Turunkan atau hapus `ignore`, atau perlebar jeda antar iterasi, dan catat alasannya.
   - Jeda antar iterasi >= 120 detik mengisi ulang burst 120 sehingga tiap iterasi menghasilkan jumlah event yang sebanding. Jeda >= 250 detik sekaligus memenuhi syarat independensi rule lain.
   - `frequency=20/timeframe=60` perlu diuji terhadap benign yang mirip scan (mis. `nc -z` ke beberapa port).
5. **T1059.004:** jangan membuat rule "ada EXECVE = curiga", karena setiap perintah normal menghasilkan EXECVE. Cari fitur pembeda dari data desain (mis. induk proses, argumen `-c`, lokasi skrip di `/tmp`, rantai `pwsh` -> `bash`) dan uji terhadap benign yang mirip-serangan (4.3).
6. **Ablasi:** aktifkan satu perubahan rule per langkah dan catat dampaknya pada TP/FN/FP. Hasilnya menjadi tabel "kontribusi per rule" untuk Bab IV.
7. Dokumentasikan alasan setiap parameter (mengapa ambang tersebut) dengan rujukan ke angka data desain.

---

## 6. Standar pelaporan metrik
- Tabel utama: **recall per teknik** dengan CI Wilson 95%, dan **FPR per subkelas benign**.
- Metrik gabungan (Precision, F1) hanya pelengkap, dengan catatan rasio kelas.
- Tambahkan: rata-rata alert per iterasi BENIGN (baseline: 47/10 = 4,7), tabel sensitivitas ambang (1.5), dan latensi deteksi bila tersedia.
- Laporkan `Alert tak teratribusi` tiap ronde (wajib 0).

---

## 7. Aturan integritas (tetap berlaku)
- Dilarang `truncate` log apa pun. Pisahkan data lama dengan `--since/--until`.
- Satu hari kalender per ronde, urutan fase tetap, *flush state* sebelum tiap fase.
- Jam kedua VM selisih < 2 detik sebelum mulai.
- Cadangkan `audit.log*`, log kernel/journal, `alerts.json`, dan `markers.txt` setiap ronde segera setelah selesai.
- Perubahan rule sesudah melihat hasil validasi dianggap membatalkan status hold-out.

---

## 8. Daftar tugas yang diusulkan (urut prioritas)
1. Cadangkan `/var/log/audit` di target (risiko rotasi).
2. Selesaikan item **[VERIFIKASI]**: delta EXECVE run resmi, isi `local_rules.xml.disabled`, sumber 5715 di BENIGN, nilai `IN=`/`SRC=` iptables, level event firewall pada ruleset default.
3. Koreksi dokumen (jurnal dan draf Bab IV) sesuai Bagian 2.
4. Tulis bab keterbatasan sesuai Bagian 3.
5. Rancang rule tuning pada data desain (Bagian 5), lalu bekukan.
6. Siapkan skrip hold-out (Bagian 4.2-4.3) dan jalankan H0 dan H1.
7. Evaluasi dengan standar Bagian 6.
