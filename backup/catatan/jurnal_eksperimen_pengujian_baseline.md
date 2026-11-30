Catatan jurnal eksperimen berikut disusun berdasarkan seluruh log terminal, timestamp eksekusi
resmi, dan hasil evaluasi `analyze_wazuh_eval.py` pada sesi **Kamis, 26 November 2026** untuk
langsung didokumentasikan ke dalam logbook penelitian dan draf Bab IV skripsi.

---

## Jurnal Eksperimen Pengujian Baseline Wazuh (Ruleset Default)

### 1. Identitas & Lingkungan Pengujian

- **Tanggal Pelaksanaan:** Kamis, 26 November 2026 (Zona Waktu: WITA / `Asia/Singapore`, UTC+8)
- **Wazuh Manager:** `wazuh-manager` (`192.168.56.10`), Wazuh v4.14.10-rc2
- **Target Server:** `target-server-01` (`192.168.56.20`)
- **Konfigurasi Ruleset:** Ruleset bawaan pabrik (_default_); aturan kustom dinonaktifkan
  (`local_rules.xml.disabled`)
- **Unit Analisis & Ambang Deteksi:** Per iterasi eksekusi (jendela `START`–`END` via `logger`),
  ambang deteksi positif `rule.level >= 5` dengan validasi teknik MITRE ATT&CK ketat
  (`--strict-mitre`)

### 2. Verifikasi Pra-Eksekusi (_Pre-Flight_) & Standarisasi Instrumen

1. **Sinkronisasi Waktu:** Saat VM diaktifkan kembali sebelum pengujian, terdeteksi selisih waktu
   sekitar 11 jam antara Manager (`05:36:39`) dan Target (`16:31:11`). Koreksi sinkronisasi waktu
   dilakukan pada `wazuh-manager` hingga selisih waktu kedua VM berada di bawah 2 detik sebelum Fase
   1 dimulai.
2. **Validasi Telemetri Log:**

- **Auditd (`T1059.004`):** Layanan `auditd` aktif dan `/var/log/audit/audit.log` terbaca oleh agen
  Wazuh (`log_format: audit`) untuk merekam _system call_ `type=EXECVE`.
- **Iptables (`T1046`):** Aturan logging pada rantai `INPUT` terpasang tepat 1 aturan
  (`IPT-SCAN-IN`) untuk koneksi TCP `NEW` pada rentang port `1:21,23:1024` dengan pembatas laju
  `60/min` (burst `120`).

3. **Standarisasi Jendela Iterasi:** Keempat skrip skenario (`benign_workload_v2.sh`,
   `t1110_bruteforce_v2.sh`, `t1059_execution_v2.sh`, dan `t1046_portscan_v2.sh`) diseragamkan
   dengan menambahkan jeda penutup `sleep 3` tepat sebelum pencatatan marker `END`. Langkah ini
   memastikan alert hasil pemrosesan asinkron terakhir tidak jatuh di luar jendela iterasi.

### 3. Kronologi Eksekusi & Kendala Teknis Selama Pengujian

| Tahap                                    | Timestamp Mulai (WITA) | Aktivitas & Parameter Teknis                                                                                                                                                                          | Status & Catatan Teknis                                                                                                                                                                                                  |
| ---------------------------------------- | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Flush State 1 & Fase 1 (`BENIGN`)**    | `2026-11-26 16:53:14`  | Restart `wazuh-manager` + jeda 60 detik, dilanjutkan `benign_workload_v2.sh` (10 iterasi aktivitas normal + simulasi salah ketik password 2x per iterasi).                                            | Selesai normal (20 marker `BENIGN-iter1..10-START/END` tercatat).                                                                                                                                                        |
| **Flush State 2 & Fase 2 (`T1110.001`)** | `2026-11-26 17:03:37`  | Restart `wazuh-manager` + jeda 60 detik, dilanjutkan `t1110_bruteforce_v2.sh` (Hydra 5 password $\times$ 4 _thread_ paralel $\times$ 10 iterasi).                                                     | Selesai normal. Tercatat 167 baris `Failed password` pada `/var/log/auth.log`.                                                                                                                                           |
| **Flush State 3 & Fase 3 (`T1059.004`)** | `2026-11-26 17:10:17`  | Restart `wazuh-manager` + jeda 60 detik, dilanjutkan `t1059_execution_v2.sh` (Atomic Red Team `T1059.004` sub-tes `#1, #5, #9, #11` mode _offline_, 10 iterasi).                                      | Sempat gagal pada _guard_ PowerShell karena modul `Invoke-AtomicRedTeam.psd1` belum di-import; diperbaiki dengan menambahkan `Import-Module` sebelum iterasi dimulai. Tercatat 983 event `type=EXECVE` pada `audit.log`. |
| **Flush State 4 & Fase 4 (`T1046`)**     | `2026-11-26 17:43:52`  | Restart `wazuh-manager` + jeda 60 detik, dilanjutkan `t1046_portscan_v2.sh` (Atomic Red Team `T1046` tes `#12` ke `192.168.56.20` port `1-1024`, 10 iterasi). Iterasi ke-10 berakhir pada `17:56:20`. | Sempat gagal pada _guard_ modul PowerShell; diperbaiki dengan memuat `Invoke-AtomicRedTeam.psd1` dan argumen target eksplisit. Tercatat pertambahan 233 event `IPT-SCAN-IN` pada log kernel target.                      |

### 4. Hasil Evaluasi Resmi Baseline (`analyze_wazuh_eval.py`)

- **Rentang Evaluasi:** `--since "2026-11-26 16:53:14" --until "2026-11-26 17:56:30"`
- **Statistik Pemrosesan Log:**
- Total marker valid: **80 baris** (40 unit iterasi lengkap)
- Total alert dibaca dari `alerts.json`: **384 alert**
- Alert pra/post-eksperimen (diabaikan): **184 alert** (termasuk 2 alert autentikasi pada `18:03:15`
  dan `18:03:19` saat proses penyalinan file pasca-eksperimen)
- Alert di bawah ambang (`level < 5`, diabaikan): **63 alert**
- Alert tak teratribusi: **0 alert** (validasi atribusi jendela waktu bersih 100%)

**Tabel Rekapitulasi Confusion Matrix Per Skenario:**

| Skenario              | Kategori               | TP     | FN     | FP     | TN    | Keterangan Teknis                                                                                                                        |
| --------------------- | ---------------------- | ------ | ------ | ------ | ----- | ---------------------------------------------------------------------------------------------------------------------------------------- | ------------ | ----------------- | -------------------- |
| `BENIGN`              | Aktivitas Normal       | 0      | 0      | 10     | 0     | Seluruh 10 iterasi memicu alert level $\ge 5$ (total 47 alert _false positive_).                                                         |
| `TEST-T1110.001`      | Serangan (Brute Force) | 10     | 0      | 0      | 0     | Terdeteksi penuh oleh ruleset bawaan SSH/PAM Wazuh.                                                                                      |
| `TEST-T1059.004`      | Serangan (Bash Exec)   | 0      | 10     | 0      | 0     | _Coverage gap_: 983 event `EXECVE` tercatat di `audit.log`, tetapi tidak ada rule bawaan yang mengangkatnya ke level $\ge 5$.            |
| `TEST-T1046`          | Serangan (Port Scan)   | 0      | 10     | 0      | 0     | _Coverage gap_: 233 event `IPT-SCAN-IN` terkumpul, tetapi tidak ada rule bawaan yang mendeteksi pemindaian port tanpa `local_rules.xml`. |
| **Total Keseluruhan** | **40 Unit Iterasi**    | **10** | **20** | **10** | **0** | \*\*Recall: 33,33%                                                                                                                       | FPR: 100,00% | Precision: 50,00% | F1-Score: 40,00%\*\* |

### 5. Analisis Akar Masalah untuk Dasar Optimasi (_Tuning_)

1. **Taksonomi False Positive pada Skenario Benign (Total 47 Alert):**

- **Rule `5760` (Level 5, 20 kemunculan):** `sshd: authentication failed.` — menyala pada setiap
  kegagalan autentikasi SSH tunggal.
- **Rule `5503` (Level 5, 18 kemunculan):** `PAM: User login failed.` — menyala pada setiap
  kegagalan autentikasi modul PAM tunggal.
- **Rule `40112` (Level 12, 7 kemunculan):**
  `Multiple authentication failures followed by a success.` — menyala akibat akumulasi gagal login
  lintas iterasi dalam `timeframe="240"` detik yang diikuti login berhasil dari IP sumber yang sama.
- **Rule `5551` (Level 10, 2 kemunculan):** `PAM: Multiple failed logins in a small period of time.`
  — menyala ketika tumpukan gagal login PAM melewati ambang korelasi waktu bawaan.

2. **Bukti Pemisahan _Collection Gap_ vs _Ruleset Coverage Gap_:**

- Nilai `FN = 20/20` pada `T1059.004` dan `T1046` terbukti bukan disebabkan oleh kegagalan agen
  mengumpulkan log (`983` event `EXECVE` dan `233` event `IPT-SCAN-IN` terverifikasi masuk ke
  sistem), melainkan murni keterbatasan cakupan aturan deteksi standar (_ruleset default_) Wazuh.

### 6. Daftar Artefak Bukti Penelitian yang Telah Dikunci

- **Pada `wazuh-manager` (`~/hasil_resmi/`):**
- `alerts.json` (salinan utuh log alert eksperimen resmi)
- `markers.txt` (80 baris marker waktu tervalidasi)
- `hasil_default_resmi/summary.txt`
- `hasil_default_resmi/classification_audit.csv`
- `hasil_default_resmi/window_units.csv`

- **Pada `target-server-01` (`~/hasil_eksperimen/`):**
- `benign/eksekusi.log` beserta `iter1.out` – `iter10.out`
- `t1110/eksekusi.log` beserta `iter1.out` – `iter10.out`
- `t1059/eksekusi.log` beserta `iter1.out` – `iter10.out`
- `t1046/eksekusi.log` beserta `iter1.out` – `iter10.out`
