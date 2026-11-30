# Rangkuman Tahapan Eksperimen Baseline Wazuh (Versi Fixed)

Dokumen ini merangkum seluruh tahapan pelaksanaan pengujian *baseline* Wazuh (ruleset *default*, `local_rules.xml.disabled`) mulai dari **Verifikasi Bukti Telemetri (Cek A–C)**, **Sinkronisasi Pra-Eksekusi**, **Eksekusi Fase 1 hingga Fase 4**, hingga **Pengumpulan Data & Evaluasi Resmi**, lengkap dengan catatan kendala yang sempat muncul dan perintah perbaikan (*fixed*) yang terbukti berhasil.

---

## 1. Tahap Verifikasi Bukti Telemetri & Taksonomi FP (Cek A–C)

### A. Cek A — Verifikasi Telemetri Port Scan (`T1046`) di Wazuh Manager
* **Kendala yang sempat dialami:** Perintah `grep "IPT-SCAN-IN" ~/hasil_baseline/alerts.json | head -1` menampilkan baris eksekusi perintah `sudo iptables ...` (Rule `5402`), bukan log paket jaringan dari kernel.
* **Perintah versi *fixed* (di `wazuh-manager`):**
  ```bash
  grep "IPT-SCAN-IN IN=" ~/hasil_baseline/alerts.json | wc -l
  grep "IPT-SCAN-IN IN=" ~/hasil_baseline/alerts.json | head -1
  ```
* **Hasil & Makna Metodologis:** Ditemukan **120 event** kernel `IPT-SCAN-IN IN=` yang masuk melalui *decoder* `kernel`. Ini membuktikan jalur pengiriman log dari `iptables` $\rightarrow$ `journald` $\rightarrow$ Wazuh Agent $\rightarrow$ Manager berfungsi normal, sehingga `FN=10/10` pada `T1046` adalah murni celah cakupan aturan (*ruleset coverage gap*).

### B. Cek B — Verifikasi Telemetri Eksekusi (`T1059.004`) & Definisi Rule `40112`
* **Kendala yang sempat dialami:** Perintah `sudo grep -B2 -A8 'id="40112"' /var/ossec/ruleset/rules/*` gagal dengan pesan `No such file or directory` karena *shell* mengekspansi wildcard `*` sebelum hak akses `sudo` diterapkan pada direktori terbatas.
* **Perintah versi *fixed* (di `wazuh-manager`):**
  ```bash
  grep "TEST-T1059.004" ~/hasil_baseline/hasil_default/classification_audit.csv | head -10
  grep "FP-EVIDENCE" ~/hasil_baseline/hasil_default/classification_audit.csv | cut -d';' -f2,3,5 | sort | uniq -c
  sudo bash -c 'grep -B2 -A8 "id=\"40112\"" /var/ossec/ruleset/rules/*'
  ```
* **Hasil & Makna Metodologis:**
  * `TEST-T1059.004` menghasilkan **0 alert** level $\ge 5$ meskipun `type=EXECVE` tercatat pada `audit.log` (*coverage gap*).
  * Rule `40112` (`0280-attack_rules.xml`, level 12, `timeframe="240"`) terbukti memicu *false positive* pada beban normal karena setiap kombinasi `authentication_failures` yang diikuti `authentication_success` dari IP yang sama dalam 240 detik langsung diangkat ke level 12 tanpa ambang frekuensi tinggi.

### C. Cek C — Verifikasi Status `local_rules.xml` & Aturan `iptables`
* **Kendala yang sempat dialami:** Perintah `sudo ls -l /var/ossec/etc/rules/local_rules.xml*` menghasilkan `No such file or directory` karena ekspansi wildcard oleh *shell* non-root.
* **Perintah versi *fixed*:**
  * Di **`wazuh-manager`**:
    ```bash
    sudo ls -la /var/ossec/etc/rules/
    ```
    *(Dipastikan hanya terdapat `local_rules.xml.disabled`, tidak ada `local_rules.xml` aktif).*
  * Di **`target-server-01`**:
    ```bash
    sudo iptables-save | grep -c "IPT-SCAN-IN"
    ```
    *(Dipastikan tepat bernilai `1`).*

---

## 2. Tahap Pra-Eksekusi: Sinkronisasi Jam & Standarisasi Skrip

### A. Koreksi Sinkronisasi Waktu Antar VM
* **Kendala yang sempat dialami:** Setelah VM dinyalakan kembali pada 26 November 2026, jam `wazuh-manager` tertinggal ~11 jam (`05:36:39 AM`) dibanding `target-server-01` (`04:31:11 PM`).
* **Perintah versi *fixed* (di `wazuh-manager`):**
  ```bash
  sudo timedatectl set-ntp true
  sudo systemctl restart systemd-timesyncd 2>/dev/null || sudo chronyc makestep 2>/dev/null
  sleep 3
  date
  ```
  *(Jika lingkungan offline, gunakan `sudo timedatectl set-ntp false && sudo date -s "YYYY-MM-DD HH:MM:SS"` hingga selisih `date` kedua VM **< 2 detik**).*

### B. Penyeragaman Jendela Waktu & Perbaikan Modul PowerShell pada Skrip
* **Perbaikan pada seluruh skrip (`benign_workload_v2.sh`, `t1110_bruteforce_v2.sh`, `t1059_execution_v2.sh`, `t1046_portscan_v2.sh`):**
  1. Menambahkan `sleep 3` tepat sebelum baris `logger "...-END"` di keempat skrip agar alert pemrosesan terakhir tidak jatuh di luar jendela iterasi (`Alert tak teratribusi`).
  2. Memuat modul Atomic Red Team secara eksplisit (`Import-Module '$HOME/AtomicRedTeam/invoke-atomicredteam/Invoke-AtomicRedTeam.psd1'`) sebelum memanggil `Invoke-AtomicTest` pada skrip `T1059.004` dan `T1046`.
  3. Menetapkan argumen target lokal secara eksplisit (`-InputArgs @{'host'='127.0.0.1'}` pada `T1059.004` tes #1, serta `-InputArgs @{'host'='192.168.56.20'; 'port_range'='1-1024'}` pada `T1046` tes #12).

---

## 3. Tahap Eksekusi Resmi Fase 1 hingga Fase 4 (26 November 2026)

### Fase 1: Benign Workload (`BENIGN`)
1. **Flush State 1 (di `wazuh-manager`):**
   ```bash
   sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt && tail -1 ~/fase_log.txt
   ```
   *Timestamp tercatat:* `Thu Nov 26 04:53:14 PM +08 2026` (format ISO: `2026-11-26 16:53:14`).
2. **Eksekusi Skenario (di `target-server-01`):**
   ```bash
   chmod +x ~/benign_workload_v2.sh && ~/benign_workload_v2.sh
   ```

### Fase 2: Brute Force (`TEST-T1110.001`)
1. **Flush State 2 (di `wazuh-manager`):**
   ```bash
   sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt
   ```
   *Timestamp tercatat:* `Thu Nov 26 05:03:37 PM +08 2026`.
2. **Eksekusi Skenario (di `target-server-01`):**
   ```bash
   chmod +x ~/t1110_bruteforce_v2.sh && ~/t1110_bruteforce_v2.sh
   ```
3. **Verifikasi Log Target:**
   ```bash
   sudo grep -c "Failed password" /var/log/auth.log
   ```
   *Hasil terverifikasi:* `167` baris.

### Fase 3: Command and Scripting Interpreter (`TEST-T1059.004`)
* **Kendala yang sempat dialami:** Skrip awal berhenti di *guard* ke-3 dengan pesan `[GAGAL] modul Invoke-AtomicTest tidak termuat di pwsh`.
* **Solusi *fixed*:** Mengisi `ART_TEST_NUM="1,5,9,11"` dan menambahkan `Import-Module '$ART_MODULE'` di *guard* maupun di dalam fungsi `run_attack_once()`.
1. **Flush State 3 (di `wazuh-manager`):**
   ```bash
   sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt
   ```
   *Timestamp tercatat:* `Thu Nov 26 05:10:17 PM +08 2026`.
2. **Eksekusi Skenario (di `target-server-01`):**
   ```bash
   chmod +x ~/t1059_execution_v2.sh && ~/t1059_execution_v2.sh
   ```
3. **Verifikasi Log Target:**
   ```bash
   sudo grep -c "type=EXECVE" /var/log/audit/audit.log
   head -n 5 ~/hasil_eksperimen/t1059/iter1.out
   ```
   *Hasil terverifikasi:* `983` event `type=EXECVE` tercatat dan tes ART berjalan tanpa error.

### Fase 4: Network Service Scanning (`TEST-T1046`)
* **Kendala yang sempat dialami:** Skrip gagal pada *guard* PowerShell karena modul `Invoke-AtomicTest` belum di-import.
* **Solusi *fixed*:** Menambahkan `Import-Module '$ART_MODULE'` dan `-InputArgs @{'host'='192.168.56.20'; 'port_range'='1-1024'}` untuk tes `#12`.
1. **Flush State 4 (di `wazuh-manager`):**
   ```bash
   sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt
   ```
   *Timestamp tercatat:* `Thu Nov 26 05:43:52 PM +08 2026`.
2. **Eksekusi Skenario (di `target-server-01`):**
   ```bash
   chmod +x ~/t1046_portscan_v2.sh && ~/t1046_portscan_v2.sh
   ```
3. **Hasil Terverifikasi:** Pertambahan **233** event `IPT-SCAN-IN` di log kernel target; iterasi ke-10 berakhir pada `2026-11-26 17:56:20`.

---

## 4. Tahap Pengumpulan Marker & Evaluasi Resmi (Versi Fixed)

### Kendala yang Sempat Dialami & Solusinya
1. **Format Timestamp `journalctl`:** Menggunakan output mentah `date` (`Thu Nov 26 04:53:14 PM +08 2026`) menyebabkan error `Failed to parse timestamp`. Diperbaiki menggunakan format ISO 24-jam: `"2026-11-26 16:53:14"`.
2. **Alert Pasca-Eksperimen (`TAK TERATRIBUSI = 2`):** Muncul 2 alert autentikasi SSH pada pukul `18:03:15` dan `18:03:19` saat proses transfer file (`scp`) berlangsung setelah Fase 4 selesai. Diperbaiki dengan menambahkan batas akhir `--until "2026-11-26 17:56:30"` (10 detik setelah `TEST-T1046-iter10-END`).

### Perintah Ekspor & Evaluasi Resmi (Final)
1. **Di `target-server-01` (Ekspor 80 marker & salin ke Manager):**
   ```bash
   mkdir -p ~/hasil_resmi
   sudo journalctl -o short --since "2026-11-26 16:53:14" | \
     grep -E "(TEST|BENIGN)(-[A-Za-z0-9._-]+)?-iter[0-9]+-(START|END)" > ~/hasil_resmi/markers.txt
   wc -l ~/hasil_resmi/markers.txt
   scp ~/hasil_resmi/markers.txt wazuhadmin@192.168.56.10:~/hasil_resmi/
   ```
2. **Di `wazuh-manager` (Evaluasi Confusion Matrix):**
   ```bash
   mkdir -p ~/hasil_resmi
   sudo cp /var/ossec/logs/alerts/alerts.json ~/hasil_resmi/alerts.json
   sudo chown $USER:$USER ~/hasil_resmi/alerts.json
   cd ~/hasil_resmi
   python3 analyze_wazuh_eval.py --alerts alerts.json --markers markers.txt \
     --year 2026 --since "2026-11-26 16:53:14" --until "2026-11-26 17:56:30" \
     --outdir hasil_default_resmi --strict-mitre
   ```
3. **Hasil Akhir Terkunci:**
   * `TP = 10`, `FN = 20`, `FP = 10`, `TN = 0`
   * `Detection Rate / Recall = 33.33%` | `FPR = 100.00%` | `Precision = 50.00%` | `F1-Score = 40.00%`
   * `Alert tak teratribusi = 0`