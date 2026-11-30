# Konteks Eksperimen Skripsi: Evaluasi & Tuning Ruleset Wazuh

Dokumen ini berisi ringkasan lengkap arsitektur lab, status konfigurasi, hasil gladi bersih (*dry run*), temuan teknis, dan langkah selanjutnya untuk melanjutkan sesi percakapan baru secara mulus.

---

## 1. Tujuan & Status Penelitian Saat Ini
* **Topik:** Evaluasi performa deteksi *ruleset* bawaan (*default*) Wazuh terhadap teknik serangan MITRE ATT&CK (`T1110.001`, `T1059.004`, `T1046`) dan aktivitas normal (`BENIGN`), dilanjutkan dengan perancangan *custom rules* (*tuning*) untuk menekan *False Negative* (FN) dan *False Positive* (FP).
* **Status Terakhir:** **Gladi bersih (*dry run*) selesai dan lulus.** Saat ini siap menjalankan **verifikasi bukti telemetri gladi bersih (Cek A & Cek B)** serta **eksekusi pengambilan data *baseline* resmi (ruleset default murni)** dalam satu hari kalender.

---

## 2. Infrastruktur & Konfigurasi Sistem Lab
Kedua VM berjalan di VirtualBox menggunakan jaringan *Host-Only* dengan zona waktu identik **`Asia/Singapore` (UTC+8)** (selisih waktu antar VM terverifikasi **< 2 detik**):

1. **Wazuh Manager (`wazuh-manager` — `192.168.56.10`):**
   * **Versi:** Wazuh v4.14.10 (`rc2`).
   * **Status Ruleset:** *Baseline default* murni. File *custom rule* uji coba T1046 (parent rule `100210` dengan `<if_sid>4100</if_sid>` dan child rule `100211`) sudah divalidasi dan dinonaktifkan menjadi `/var/ossec/etc/rules/local_rules.xml.disabled`.
   * **Alat Analisis:** `~/hasil_baseline/analyze_wazuh_eval.py` (versi terbaru yang sudah mendukung marker `BENIGN-iterX` maupun `TEST-<kode>-iterX`, serta format waktu `journalctl -o short` dan `-o short-precise`).
2. **Target Server (`target-server-01` — `192.168.56.20`):**
   * **OS & Agen:** Ubuntu Server 22.04 dengan Wazuh Agent aktif, `auditd` aktif, dan `journald`/`rsyslog`.
   * **Telemetri Firewall T1046:** Aturan `iptables` permanen (`iptables-persistent`) pada rantai `INPUT` untuk koneksi TCP `NEW` port `1:21,23:1024` (mengecualikan SSH port 22) dengan prefix `"IPT-SCAN-IN "` (terverifikasi tunggal: `sudo iptables-save | grep -c "IPT-SCAN-IN"` = `1`).
   * **Tools Pengujian:** PowerShell 7.6.6 (`pwsh`), Atomic Red Team (`~/AtomicRedTeam`), `hydra`, dan `nmap`.

---

## 3. Metodologi & Aturan Main Eksperimen (Runbook Bagian E–H)
* **Unit Analisis:** Per iterasi eksekusi (10 iterasi per skenario × 4 skenario = **40 unit analisis** / **80 marker `START` & `END`** via `logger`).
* **Ambang Deteksi Positif:** Alert Wazuh dengan `level >= 5` dan pemetaan MITRE ATT&CK yang sesuai (`--strict-mitre`).
* **Protokol Isolasi Fase (Wajib Berurutan dalam 1 Hari Kalender):**
  1. Sebelum **setiap fase**, jalankan *flush state* di `wazuh-manager`:
     ```bash
     sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt
     ```
  2. Urutan eksekusi: **Fase 1 (`BENIGN`)** → *restart* → **Fase 2 (`TEST-T1110.001`)** → *restart* → **Fase 3 (`TEST-T1059.004`)** → *restart* → **Fase 4 (`TEST-T1046`)**.
  3. **Integritas Log:** Dilarang melakukan `truncate` pada log apa pun. Sisa log pilot/gladi bersih dipisahkan secara transparan menggunakan parameter `--since "<YYYY-MM-DD HH:MM:SS>"` (waktu mulai `BENIGN-iter1-START` resmi).
  4. **Syarat Sah Data:** Nilai `Alert tak teratribusi` pada `summary.txt` wajib **`0`**.

---

## 4. Hasil Gladi Bersih & Perbaikan Teknis yang Ditemukan
Dari gladi bersih yang telah dijalankan, diperoleh hasil `TP=10, FN=20, FP=10, TN=0` (`Detection Rate = 33.33%`, `FPR = 100.00%`, `Precision = 50.00%`, `F1-Score = 40.00%`):
* **`BENIGN` (`FP=10, TN=0`):** Memicu *false positive* di setiap iterasi (kategori aktivitas normal & *near-miss* gagal login).
* **`TEST-T1110.001` (`TP=10, FN=0`):** Terdeteksi penuh oleh rule bawaan SSH brute force (5503/5760/5551/5763).
* **`TEST-T1059.004` (`TP=0, FN=10`):** Tercatat di `audit.log` (`type=EXECVE` bertambah +7.690 event), namun tidak memicu alert `level >= 5` pada *ruleset default* (aset fase *tuning*).
* **`TEST-T1046` (`TP=0, FN=10`):** Tidak memicu alert karena rule kustom `100211` masih dinonaktifkan (aset fase *tuning*).

### Perbaikan Teknis untuk Sesi Pengambilan Data Resmi
1. **Penyamaan Jeda Penutup (`sleep 3` sebelum `END`):** Pada gladi bersih ditemukan 5 *"Alert tak teratribusi"* (Rule `40112` pada sela iterasi Benign dan Rule `5760` sesudah `TEST-T1110.001-iter10-END`) yang masuk 1–2 detik setelah marker `END`. Keempat skrip (`benign_workload_v2.sh`, `t1110_bruteforce_v2.sh`, `t1059_exec_v2.sh`, dan `t1046_portscan_v2.sh`) wajib memiliki jeda `sleep 3` tepat sebelum baris `logger "...-END"`.
2. **Direktori Log T1059:** Memastikan `LOGDIR="$HOME/hasil_eksperimen/t1059"` pada skrip T1059 tidak menimpa folder `t1110`.
3. **Skrip Analisis Terbaru:** Menggunakan `analyze_wazuh_eval.py` versi terbaru yang menerima format mikrodetik (`-o short-precise`) maupun standar (`-o short`) serta regex opsional `BENIGN-iterX`.

---

## 5. Daftar Langkah Berikutnya (Untuk Sesi Baru)

### Langkah 1 — Kunci Bukti Telemetri & Taksonomi FP dari Data Gladi Bersih (Pre-Flight)
Jalankan di **`wazuh-manager`** sebelum memulai *run* resmi:
```bash
# Cek A: Pastikan telemetri T1046 masuk ke manager dengan level rendah (1-3)
grep -c "IPT-SCAN-IN" ~/hasil_baseline/alerts.json
grep "IPT-SCAN-IN" ~/hasil_baseline/alerts.json | head -1

# Cek B: Audit jejak T1059, taksonomi rule ID penyebab FP, dan ambang bawaan rule 40112
grep "TEST-T1059.004" ~/hasil_baseline/hasil_default/classification_audit.csv | head -10
grep "FP-EVIDENCE" ~/hasil_baseline/hasil_default/classification_audit.csv
sudo grep -B2 -A8 'id="40112"' /var/ossec/ruleset/rules/*
```

### Langkah 2 — Persiapan Skrip & Verifikasi Pra-Run Resmi
1. Pastikan keempat skrip di `target-server-01` (`benign_workload_v2.sh`, `t1110_bruteforce_v2.sh`, `t1059_exec_v2.sh`, `t1046_portscan_v2.sh`) sudah memiliki `sleep 3` sebelum marker `END` dan `LOGDIR` yang benar (opsional: pasang *Starship prompt* untuk stempel waktu *screenshot*).
2. Pastikan `local_rules.xml` di `wazuh-manager` masih berstatus `.disabled`, `iptables-save | grep -c "IPT-SCAN-IN"` bernilai `1`, dan jam kedua VM sinkron.

### Langkah 3 — Eksekusi Pengambilan Data Baseline Resmi & Analisis
1. Jalankan Fase 1 s.d. Fase 4 secara berurutan dalam satu hari kalender (disertai *flush state* `restart wazuh-manager && sleep 60` sebelum tiap fase).
2. Catat timestamp `BENIGN-iter1-START` resmi dari `journalctl`, ekspor 80 baris marker, salin `alerts.json`, dan jalankan:
   ```bash
   python3 analyze_wazuh_eval.py --alerts alerts.json --markers markers.txt \
     --year 2026 --since "<YYYY-MM-DD HH:MM:SS>" --outdir hasil_default_resmi --strict-mitre
   ```
3. Verifikasi `Alert tak teratribusi = 0`, kunci angka *baseline*, lalu lanjutkan ke **Fase Tuning** (aktivasi kembali rule T1046, pembuatan *custom rule* T1059 berbasis `auditd`, dan penyesuaian ambang untuk menekan FP).