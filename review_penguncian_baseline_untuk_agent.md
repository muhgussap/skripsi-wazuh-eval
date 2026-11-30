# Review atas `penguncian_baseline.md` (untuk Agent Asisten Penelitian)

> **ERRATA 30 Nov 2026 (berlaku untuk bagian EXECVE/T1059.004):** Asisten Teknis melaporkan kernel audit `enabled 0` sejak 26 Nov 16:20:31 hingga 23:34, sehingga run T1059.004 (17:17:25-17:20:42) kemungkinan besar tidak menghasilkan EXECVE. Ini konsisten dengan hasil hitung ulang 0 di jendela itu dan menjelaskan angka 983 (total isi file, sebagian besar sebelum 16:20:31). Maka FN T1059.004 **tercemar telemetri** dan celah cakupan ruleset hanya terbukti laten via `wazuh-logtest`. Status bukti: DUGAAN-KUAT (K-01). Rujukan: `PROJECT_CANON.md` Bagian 4. Bagian lain di dokumen ini tidak berubah, kecuali kalibrasi rule kompensasi T1110 (K-07: 5760 per iterasi = 5 pada 8 iterasi dan 4 pada iterasi 2 dan 7, sehingga `frequency=5/timeframe=30` tanpa margin).

**Peran dokumen ini:** review analitis. Item bertanda **[VERIFIKASI]** harus dicek dengan data sebelum dipakai dalam tulisan.
**Dokumen pendamping:** `catatan_reviewer_untuk_agent.md` (temuan baseline, desain hold-out, standar metrik).

## Ringkasan verdict
- **Rantai bukti akar FN (tautan 3 dan 4) kuat** dan menyelesaikan koreksi T1046 yang saya ajukan sebelumnya. Pertahankan.
- **Status "BASELINE DIKUNCI" boleh berlaku untuk angka confusion matrix**, tetapi **tautan 1 (983 EXECVE) belum terverifikasi** dan tautan 2 mengandung klaim yang kurang akurat. Tandai keduanya **PENDING** sampai dibereskan (Bagian B).
- **Roadmap E0-E2 punya enam risiko validitas** (Bagian C). Yang paling serius: prediksi dan evaluasi R1/R2 memakai skrip dan kadens yang sama dengan data yang dipakai merancang rule (kebocoran data / overfitting).

---

## A. Yang sudah benar (pertahankan)
1. Tautan 3 dan 4: `wazuh-logtest` menunjukkan decoder `kernel` dan `auditd` mengenali event, lalu ruleset default berhenti di rule grouping level 0 (4100 dan 80700). Ini **mengonfirmasi** hipotesis bahwa event tidak menjadi alert karena level 0, bukan karena kegagalan koleksi.
2. Koreksi redaksi #1 (frasa "tidak menghasilkan alert sama sekali") dan #3 (kalimat limitasi `logall_json` nonaktif). Keduanya jujur dan tepat.
3. Prediksi E1 "tidak menurunkan FPR (tetap 100%)" dan angka E2 "tanpa kompensasi: FPR 70%, DR T1110 40%" **cocok** dengan hitung ulang saya dari `classification_audit.csv` (7 jendela benign ber-40112/5551; 4 jendela T1110 ber-5551/5763).
4. Larangan mengubah konfigurasi antara baseline dan tuning tanpa pencatatan di jurnal.

---

## B. Temuan yang harus dibereskan sebelum R1

### B1. Tautan 1: angka 983 EXECVE belum valid (PENDING)
- 983 berasal dari `grep -c "type=EXECVE" audit.log`, yaitu **total isi file**, bukan selisih run resmi.
- Hitung ulang per jendela (17:17:25-17:20:42, epoch dari semua `audit.log*`) menghasilkan **0**. Zona waktu target `+08`, sehingga bukan masalah zona waktu.
- `ausearch ... -ts ... -te ...` juga 0, **tetapi tidak bermakna**: `ausearch` tanpa `-if` hanya membaca `audit.log` aktif. Baris EXECVE pertama di log aktif bertanggal 29 Nov 18:20 (epoch 1795947603), artinya **sudah terjadi rotasi** setelah listing 29 Nov 17:21. Data 26 Nov kini berada di file rotasi.
- Hasil 0 pada perintah awk atas **semua** file belum terjelaskan. Penyebab yang mungkin: data jendela sudah terhapus rotasi (pastikan melalui hitungan per file), format/parsing, atau tidak ada EXECVE di jendela itu.
- **Efek pengamat:** perintah diagnostik yang dijalankan di target sendiri tercatat sebagai EXECVE. Inilah sebabnya epoch terakhir = waktu sekarang dan muncul baris kosong pada diagnosis sebelumnya. Anchoring regex ke awal baris mengatasi sebagian kebingungan ini.
- **Tindakan (di target dan di salinan cadangan):**
  ```bash
  # per file: jumlah EXECVE dan rentang waktunya
  sudo bash -c 'for f in /var/log/audit/audit.log*; do echo "== $f"; grep -c "^type=EXECVE" "$f"; grep "^type=EXECVE" "$f" | sed -n "1p;\$p" | sed -E "s/.*audit\(([0-9]+)\..*/\1/" | while read t; do date -d @$t; done; done'

  # sebaran per jam untuk 26 Nov (semua file)
  sudo bash -c 'cat /var/log/audit/audit.log*' | sed -n 's/^type=EXECVE msg=audit(\([0-9]*\)\..*/\1/p' \
    | awk '{print int($1/3600)}' | sort -n | uniq -c \
    | while read c h; do echo "$(date -d @$((h*3600)) '+%F %H:00') $c"; done | grep "2026-11-26"

  # ausearch atas file rotasi (ganti audit.log.1 sesuai hasil per file)
  sudo ausearch -i -m EXECVE -if /var/log/audit/audit.log.1 -ts 11/26/2026 17:17:25 -te 11/26/2026 17:20:42 2>&1 | grep -c "type=EXECVE"
  ```
- Verifikasi juga bahwa **cadangan** `audit.log*` berisi file yang mencakup 26 Nov 17:17-17:21 (jalankan perintah di atas pada direktori cadangan). Cadangan yang dibuat setelah rotasi ganda bisa kehilangan data.
- Cari angka delta dari terminal run T1059 resmi ("`type=EXECVE` bertambah: N") atau dari `~/hasil_eksperimen/t1059/iter*.out`.
- **Jika terbukti tidak ada EXECVE di jendela:** klaim "event terjadi di target" untuk T1059.004 harus ditulis ulang dan R1 untuk T1059 harus ditunda sampai telemetri auditd terbukti (periksa `auditctl -l`, aturan execve, dan apakah `iter*.out` menunjukkan ART benar-benar menjalankan tes).
- Selisih +7.690 (gladi bersih) vs hasil run resmi tetap harus dijelaskan. **[VERIFIKASI]** Dokumen menyebut gladi bersih 24 Nov, sedangkan rotasi besar `audit.log.1`-`.3` terjadi 26 Nov 00:17-00:21. Klarifikasi kapan aktivitas T1059 yang menghasilkan volume besar itu dijalankan.

### B2. Tautan 2: "63 alert level <5 berasal dari target" kurang akurat
- Dari `classification_audit.csv`: 63 = 3 (rule 502, "Wazuh server started", dari **manager**) + 12 (5402) + 21 (5501) + 23 (5502) + 4 (5715).
- Rule 5402 (sudo) dan 5501/5502 bisa berasal dari manager (restart `sudo systemctl restart wazuh-manager` pada tiap *flush state*) maupun target. CSV tidak memuat kolom agent.
- **[VERIFIKASI]** hitung per agent pada rentang evaluasi:
  ```bash
  jq -r 'select(.timestamp >= "2026-11-26T16:53:14" and .timestamp <= "2026-11-26T17:56:30") | [.agent.name, .rule.id] | @tsv' ~/hasil_resmi/alerts.json | sort | uniq -c
  ```
- Gunakan hanya alert yang benar-benar `agent.name = target-server-01` sebagai bukti jalur target ke manager hidup.
- Catat batasnya: bukti ini membuktikan jalur hidup, bukan bahwa event EXECVE/IPT spesifik diteruskan (sudah diakui di limitasi #3, pertahankan).

### B3. Redaksi "120 event berasal dari gladi bersih"
Benar, tetapi tambahkan: 120 alert itu adalah **119 alert rule kustom 100210 (level 3) dan 1 alert 100211 (level 8)**, jadi dihasilkan saat rule kustom aktif. Jangan dipakai sebagai bukti perilaku ruleset default.

### B4. Angka 233 IPT-SCAN-IN mengukur rate limiter
Rule iptables memakai `--limit 1/sec --limit-burst 120`. Run resmi 122 detik, sehingga batas atas log sekitar 120 + 122 = 242. Teramati 233; gladi bersih 120 (= burst). Tambahkan kalimat di tautan 1: jumlah event dibatasi rate limiter, bukan intensitas scan. **[VERIFIKASI]** hitung event per jendela iterasi (dugaan: iterasi 1 sekitar 120, iterasi 2-10 sekitar 12-13).

### B5. Status penguncian
Ubah baris status menjadi: *"Angka confusion matrix DIKUNCI; rantai bukti tautan 1 dan 2 PENDING verifikasi (lihat B1, B2)."*

---

## C. Risiko pada roadmap E0-E2

### C1. E0 / T1046: prediksi "DR 100%" belum bisa diklaim
- 100211 memakai `frequency=20`, `timeframe=60`, `ignore=60`. Siklus iterasi T1046 hanya 13 detik dan seluruh run sekitar 122 detik. Setelah menyala, rule diam 60 detik, sehingga perkiraan saya hanya sekitar 2-3 dari 10 iterasi mendapat alert. Itu keterbatasan konfigurasi, bukan kemampuan deteksi.
- Distribusi event per iterasi kemungkinan sangat tidak merata (C. B4), sehingga `frequency=20` bisa tidak tercapai di iterasi 2-10.
- Opsi: kecilkan atau hapus `ignore`; perlebar jeda antar iterasi (>= 120 detik mengisi ulang burst; >= 250 detik juga memenuhi syarat independensi rule lain). Catat setiap perubahan di jurnal tuning.
- Uji dengan benign mirip-scan (mis. `nc -z` ke beberapa port) agar `frequency=20` tidak memicu FP.

### C2. E0 / T1059: rule frekuensi atas EXECVE generik lemah secara konstruk
- Rule "N EXECVE dalam T detik" mendeteksi **lonjakan eksekusi proses**, bukan penggunaan interpreter bash (T1059.004). Kaitan MITRE-nya lemah dan mudah diserang penguji.
- Aktivitas normal juga menghasilkan EXECVE dan `sh -c`. Contoh dari log target: `sh -c` yang memanggil `last -n 20` muncul pada aktivitas rutin.
- Argumen auditd sering **di-encode heksadesimal**: `a2=6C617374202D6E203230` sebenarnya `last -n 20`. Rule berbasis isi argumen harus memperhitungkan ini atau memakai field yang tidak ter-encode (mis. `a0`).
- Saran: cari fitur pembeda semantik dari **data desain** (induk proses, kombinasi `a0`/`a1`, lokasi skrip, rantai `pwsh` -> `bash`), lalu uji terhadap benign yang mirip-serangan. Pertahankan rule frekuensi hanya sebagai pelengkap, bukan satu-satunya sinyal.
- Jumlah EXECVE per iterasi serangan harus dibandingkan dengan benign (hitung per jendela dari sumber yang valid, lihat B1) sebelum menentukan ambang.

### C3. E1: kalibrasi terhadap kadens artifisial (risiko sirkular)
- 40112 menyala karena jeda iterasi benign (sekitar 48 detik) lebih pendek dari timeframe 240 detik. Itu artefak kadens eksperimen. Admin nyata tidak salah ketik 2x tiap 48 detik.
- Jawaban penguji #3 ("parameter dihitung dari pola beban: 2 gagal/iterasi, sekitar 40 detik antar-iterasi") **sirkular**: rule disetel agar cocok dengan kadens buatan sendiri.
- Rule 5551 adalah detektor T1110 yang sah dan menyumbang 4 dari 6 alert level 10 pada T1110. Melemahkannya mengurangi TP.
- Saran: **perbaiki desain** (jeda >= 250 detik, benign dipecah menjadi B-murni dan B-near-miss terisolasi) alih-alih menyetel rule bawaan untuk lab. Jika tetap melakukan override, beri label "penyesuaian khusus lab" dan jelaskan alasannya.
- Ganti jawaban #3: *"parameter dirancang pada data desain (baseline) lalu divalidasi pada ronde hold-out dengan variasi parameter yang tidak dipakai saat perancangan."*

### C4. E2: rule kompensasi T1110 tidak menyala pada satu jendela
- Rancangan: `if_sid 5760`, `frequency` sekitar 8, `timeframe` 60. Rule `if_sid 5760` hanya menghitung 5760, yaitu **sekitar 4,8 per jendela serangan** (48 alert / 10). Angka "sekitar 9" adalah gabungan 5760 + 5503.
- Dengan frequency 8, rule ini baru menyala lewat penumpukan lintas iterasi (jeda 5 detik), artefak yang sama dengan 5763 (hanya menyala 2x). Prediksi "DR tetap 100%" tidak terjamin.
- Opsi: kalibrasi ke volume nyata (mis. frequency 5, timeframe 15-30 detik), atau hitung kedua sumber sekaligus dengan `<if_group>authentication_failed</if_group>` **[VERIFIKASI]** grup yang dimiliki 5503/5760.
- Cek margin terhadap benign: tiap iterasi benign menghasilkan 2 kegagalan, jeda sekitar 48 detik, sehingga jendela 60 detik bisa memuat sampai 4 event. Frequency 4 berisiko FP; frequency >= 5 memberi margin.
- Setelah kalibrasi, uji juga serangan lebih lambat (mis. Hydra `-t 1`, atau jeda antar percobaan) agar rule tidak hanya cocok untuk satu intensitas.

### C5. Kebocoran data: R1 dan R2 bukan validasi independen
- Rule dirancang dari baseline ("prediksi kuantitatif dari data audit CSV resmi"), lalu R1/R2 dijalankan dengan **skrip, kadens, wordlist, dan sub-tes yang sama**. Peningkatan akan bias optimistis.
- Tambahkan **R3 (hold-out)**: bekukan `local_rules.xml` (catat hash dan timestamp), lalu jalankan ronde dengan variasi parameter (sub-tes ART lain yang offline-capable dan aman, rentang port lain, wordlist >= 12 entri, jeda >= 250 detik, benign terpecah). Jalankan juga ruleset default pada ronde yang sama agar perbandingan apple-to-apple (lihat `catatan_reviewer_untuk_agent.md` Bagian 4).
- Tabel Bab IV: kolom baseline, R1, R2 (hasil *design set*) dan R3 (hasil validasi). Nyatakan eksplisit mana yang bias.

### C6. FPR 0-20% tercapai "by construction"
Benign hanya berisi near-miss autentikasi. Setelah alert tunggal diturunkan ke level 4 dan rule akumulasi dilemahkan, FP hilang hampir secara definisi. Sertakan benign murni dan near-miss realistis (terisolasi) di R3, dan laporkan FPR per subkelas, rata-rata alert per iterasi, dan CI Wilson 95%.

### C7. Catatan kecil
- Ringkas jawaban penguji #1: sebutkan bahwa alert tunggal level 4 tetap terlihat dan bukti 6/10 jendela T1110 yang hanya level 5 adalah alasan rule kompensasi diperlukan. Bagian ini sudah baik.
- Jawaban #2 (ambang tetap 5) kuat. Tambahkan tabel sensitivitas ambang (5/10/12) sebagai pelengkap, bukan sebagai alat ukur utama.

---

## D. Tambahan untuk checklist penguncian artefak (Bagian 4 dokumen asli)
- **Cadangan `/var/log/audit/` di target**, plus hash-nya (bukti EXECVE; rentan terhapus rotasi, `num_logs=5`, `max_log_file=8`).
- **Ekspor `IPT-SCAN-IN` per jendela run** dari `kern.log`/journal target (mis. `journalctl -k --since ... --until ...`), simpan sebagai file.
- Konfigurasi sebagai bukti reprodusibilitas: `auditctl -l` dan `/etc/audit/rules.d/`, `iptables-save`, `ossec.conf` (manager dan agent), daftar file di `/var/ossec/etc/rules/`, versi Wazuh, hash `analyze_wazuh_eval.py` dan keempat skrip skenario.
- Simpan keluaran `wazuh-logtest` (tautan 3 dan 4) sebagai file, bukan hanya diringkas di dokumen.
- `tar czf` pada direktori `.` yang berisi tarball itu sendiri akan menyertakan arsip tersebut. Tulis tarball di luar direktori sumber.
- Salin arsip keluar VM (host atau penyimpanan cloud) dan pertimbangkan snapshot VM.
- Jika skrip diubah untuk hold-out, simpan sebagai versi baru (`v3`), **jangan menimpa v2**.

---

## E. Urutan kerja yang disarankan
1. Selesaikan B1 dan B2, lalu perbarui status tautan 1 dan 2.
2. Perbaiki redaksi B3 dan B4, lalu ubah baris status (B5).
3. Lengkapi artefak penguncian (Bagian D).
4. Revisi rancangan E0-E2 sesuai C1-C4 (rule berbasis fitur, parameter terkalibrasi, tanpa menyetel untuk kadens buatan).
5. Dahului R1/R2 dengan pembekuan rule, lalu tambahkan R3 hold-out (C5, C6).
6. Evaluasi dengan standar pelaporan di `catatan_reviewer_untuk_agent.md` Bagian 6.
