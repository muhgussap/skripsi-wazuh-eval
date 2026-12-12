# review_2026-12-12_fase3_r2.md — Penilaian Data Fase 3 Ronde 2 (12 Des 2026)

**Reviewer:** analis validitas metodologi (read-only di host; tidak punya akses VM).
**Tanggal review:** 12 Desember 2026.
**Objek:** `bukti/fase3_20261212_r2/**` (ronde 2 Fase 3, T1059.004, ruleset default, 14:24:40–15:05:05) dan jejak ronde 1 yang dibatalkan.
**Pertanyaan yang dijawab:** delapan butir (Q1–Q8) yang diajukan Peneliti, ditambah verdict status K-02.
**Batas metode saya:** saya tidak dapat mengekstrak `*.tar.gz`, tidak dapat menghitung ulang `sha256sum`, tidak dapat menjalankan ulang skrip analisis, dan tidak melihat `audit.log*` mentah. Karena itu, angka yang saya nilai adalah angka yang **dilaporkan** di artefak, bukan hasil hitung ulang saya — kecuali aritmetika sederhana yang saya tulis eksplisit. Semua dugaan ditandai **[VERIFIKASI]**.

---

## 0. VERDICT (ringkas)

1. **Data r2 sah sebagai pengukuran jumlah alert, bukan sebagai bukti "celah ruleset teramati per event".** Terukur: 490 EXECVE kerja (49 × 10), 21 alert dalam jendela+buffer, **0 alert level ≥ 5**, **0 TP strict-mitre T1059.004**, **0 alert tak teratribusi**. Ini jauh lebih kuat daripada baris 26 Nov yang nol record.
2. **Kalimat "Recall 0/10" boleh dipakai hanya dengan empat syarat redaksi** (Q3): sebut versi `v4.14.11-rc2`, sebut "satu fase/satu hari/bukan hold-out", sebut CI Wilson 0–27,8%, dan jangan menulis "celah ruleset terbukti" tanpa `wazuh-logtest` pada baris r2.
3. **Dua angka telemetri yang tampak berbeda (959/1009 vs 944/994) bukan kontradiksi.** Selisih +15 pada **keduanya** dijelaskan oleh jendela akhir yang 3 detik lebih panjang dan oleh proses *bookkeeping* harness sendiri; `execve_kerja` tetap 490 di kedua perhitungan. Status: **TERKUNCI** (dengan catatan metode).
4. **Selisih 60 vs 49 (uji manifest vs satu iterasi fase) belum dapat dijelaskan dari data yang ada.** Status: **PENDING**. Ini tidak merusak metrik fase (semua `.cmd` ber-hash sama dan 49 konsisten 10×), tetapi harus dijelaskan atau diuji ulang sebelum dikutip sebagai "satu manifest = 60 EXECVE".
5. **Ronde 1 tidak menghasilkan data yang dapat dipakai.** Yang ada hanya diagnostik. Label "analysisd macet" adalah **gejala**, bukan diagnosis; penyebab tidak ditetapkan. Status ronde 1: **TIDAK DIUKUR**.
6. **Gate pre-flight "19/19 LULUS" overstated.** Tiga gate lemah: `ruleset_manager` lolos secara vakum (`TIDAK_ADA`/`TIDAK_ADA`), `ossec_conf` hanya cek keterbacaan, dan `agen_wazuh` hanya `systemctl is-active` di sisi target — persis jenis gate yang tidak menangkap kegagalan ronde 1. Status: **PENDING**.
7. **Data r2 adalah baseline/design-set, bukan hold-out.** Jika dipakai untuk merancang E0b, data ini tidak boleh merangkap sebagai H0. H0/H1 harus ronde baru (Canon §4.4/§6).
8. **K-02 tidak boleh dinaikkan ke `CLOSED` sekarang.** Opsi A sudah dieksekusi, tetapi (a) B (H0 vs H1) belum, (b) empat syarat validitas di Q3 belum dipenuhi, (c) isi tar belum diverifikasi. Usul: tetap `OPEN`, atau pecah menjadi K-02a/K-02b (lihat §11).
9. **Ketiadaan alert dari decoder `auditd` di jendela fase bukan bukti `audit.log` tidak dibaca** — rule default 80700 untuk EXECVE berlevel 0 dan tidak ditulis ke `alerts.json`. Pembacaan audit.log harus dibuktikan terpisah (`wazuh-logtest` + `ossec.log` agent); lihat Q3 dan Q7 butir 8.

---

## 1. Q1 — Apakah 49 EXECVE/iterasi dan 490 total konsisten? Bagaimana menjelaskan 959/1009 vs 944/994, dan 60 vs 49?

### Verdict
- **49 × 10 = 490 dan konsisten.** Status: **TERKUNCI**.
- **959/1009 vs 944/994: selisih +15 pada kedua kolom, bukan data hilang.** Status: **TERKUNCI** (penjelasan di bawah).
- **60 (uji manifest) vs 49 (satu iterasi fase): belum terjelaskan.** Status: **PENDING**.

### Bukti
- Setiap iterasi melaporkan delta 49 dan kumulatif yang naik tepat 49:
  `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/bukti_ronde_v3.txt:109` (`iter=1 … execve_kerja_delta=49 … kum=49`), `:113` (98), `:117` (147), `:121` (196), `:125` (245), `:129` (294), `:133` (343), `:137` (392), `:141` (441), `:145` (490).
- `jendela.tsv:1-10` berisi 10 baris, kolom delta semuanya `49`, status `OK`.
- Ringkasan fase: `fase_ringkas.tsv:1` = `3  10  490  959  1009  10  LULUS`; `bukti_ronde_v3.txt:147` (`[AMBANG-V3] … execve_kerja_serial=490 … hasil=LULUS`).
- Titik waktu yang menjelaskan selisih:
  - `bukti_ronde_v3.txt:145` — iterasi 10: `t1=1797059105`.
  - `bukti_ronde_v3.txt:146` — `[FASE-SELESAI] … epoch=1797059108` → **3 detik** setelah `t1` iterasi 10.
  - `skrip/ronde_v3.sh:989` — metrik per-iterasi dihitung dengan `hitung_jendela "$mulai_epoch" "$t1"` (kumulatif sampai `t1`).
  - `skrip/ronde_v3.sh:1042` — metrik `[AMBANG-V3]` dihitung dengan `hitung_jendela "$mulai_epoch" "$akhir_epoch"` (termasuk 3 detik *bookkeeping* setelah `t1`).
  - Di 3 detik itu harness menjalankan, antara lain: `marker END` (`logger`, `skrip/ronde_v3.sh:894-895`), `baca_state_cepat` (`auditctl -s`), `systemctl is-active`, `hitung_jendela` (membaca 5 berkas `audit.log*` dengan `zcat/awk`), dan `hitung_ipt` (`journalctl`). Semua **root**, bukan `uid=1001`.
- Aritmetika: `959 − 944 = 15`; `1009 − 994 = 15`; `execve_kerja` tetap `490` di kedua hitungan (`bukti_ronde_v3.txt:145` dan `:147`). Jadi 15 record itu **tambahan non-kerja** di jendela 3 detik, konsisten dengan *observer effect* proses pengukuran itu sendiri. **[VERIFIKASI]** Konfirmasi: ekstrak 15 serial itu dari backup audit (serial di antara `t1` iterasi 10 dan `akhir`) dan petakan `comm/exe`-nya; dugaan saya: `logger`, `auditctl`, `systemctl`, `zcat`, `awk`, `journalctl`, `date`.

### Mengenai 60 vs 49
- Uji manifest: `bukti/uji_v3_manifest_20261212.txt:16` (`T0=1797050347`, 12:39:07), `:58` (`T1=1797050360`, 12:39:20, durasi 13 dtk), `:66` (`execve_kerja_serial=60`, `execve_serial_total=68`, `execdet=71`).
- Fase: `bukti_ronde_v3.txt:109` dst. (49/iterasi), `:145` (490 total).
- Perintah dan manifest identik: `uji_v3_manifest_20261212.txt:15` vs `fase3_20261212_r2/.../ronde/f3_iter1.out:1`, dan hash manifest sama-sama `9768c9a47f37…b90f1` (`uji_v3_manifest_20261212.txt:14` vs `bukti_ronde_v3.txt:105`).
- Fakta yang membatasi tafsir: `.cmd` semua iterasi ber-hash sama (`SHA256SUMS.txt:11,13,15,17,19,21,23,25,27,29`), dan ke-10 `.out` memuat 4 `Exit code: 0` (`pasca_fase3_20261212_r2.txt:13-22`). Jadi **beban kerja fase konsisten**; yang tidak konsisten adalah **cara hitung/konteks uji manifest 13 detik itu**.
- **[VERIFIKASI]** Kandidat sebab (belum terbukti): (i) jendela 13 dtk uji manifest juga memuat perintah `uid=1001` lain di luar manifest (shell pembungkus/sesi operator), (ii) pembungkus eksekusi berbeda menambah/mengurangi proses `uid=1001` (runner fase memakai `timeout 200 runuser -u targetuser -- bash -c`, `skrip/ronde_v3.sh:799-800`), atau (iii) perbedaan cakupan hitung antara `--hitung-jendela` dan `ada_execve_sejak`. Arahnya belum dapat ditentukan dari artefak yang saya baca.

### Tindakan
1. Jangan memakai angka 60 sebagai "ekspektasi per iterasi". Gate hanya memakai `≥ jumlah iterasi` (`skrip/ronde_v3.sh:1044`), jadi 60 tidak pernah menjadi ambang.
2. Untuk menutup Q1: (a) `ausearch -i` pada serial 12:39:07–12:39:20 dan klasifikasikan `comm/exe/uid`; (b) ulang **satu** eksekusi manifest dengan pembungkus identik (`runuser -u targetuser -- bash -c …`), isolasi ≥250 dtk, lalu `ronde_v3.sh --hitung-jendela <t0> <t1>`; (c) tulis hasilnya di `bukti/`.
3. Di Bab III/IV, tulis angka 490 (bukan 959) sebagai jumlah EXECVE kerja; 959 adalah "total EXECVE semua uid termasuk proses harness", dan jelaskan bedanya dalam satu kalimat.

---

## 2. Q2 — Apakah 21 alert berasal dari ART, atau dari harness/operator?

### Verdict
**Tidak satu pun berasal dari ART.** Ke-21 alert adalah artefak harness/operator. Status: **TERKUNCI**.

### Bukti
- Ringkasan: `bukti/fase3_20261212_r2/analisis_atribusi_fase3_20261212_r2.txt:4` (21 alert), `:7-9` (10×5501, 10×5502, 1×5502 buffer), `:12-15` (0 level ≥ 5, TP 0, 0/10, 0 tak teratribusi). **Catatan kecil:** header `:2` menulis "buffer +30s", sedangkan `:9`/`:38` memberi label `BUFFER_10S` untuk alert ke-21 (15:05:13, 8 dtk setelah akhir). Label ini perlu diseragamkan; angkanya tidak berubah.
- 20 alert di dalam marker adalah sesi **`runuser`** milik harness, bukan ART:
  - `alerts.json:68` — `runuser[6688]: pam_unix(runuser:session): session opened for user targetuser …` (timestamp 14:24:41+0800; `full_log` 06:24:40 — lihat §9.6).
  - `alerts.json:69` — sesi yang sama ditutup pada `full_log` 06:24:53 (= 14:24:53 +08; alert 14:24:55).
  - Pola berulang sampai iterasi 10: `alerts.json:70-71` (iter 2), `:72-73` (iter 3), `:74-75` (4), `:76-77` (5), `:78-79` (6), `:80-81` (7), `:82-83` (8), `:84-85` (9), `:86-87` (10).
- Alert ke-21 (buffer) adalah **penutupan shell `sudo` operator**, bukan ART: `alerts.json:88` — `sudo[6394]: pam_unix(sudo:session): session closed for user root` (15:05:13 +08; `full_log` 07:05:12 UTC); sesi itu dibuka sebelum jendela, `alerts.json:66` (timestamp 14:24:33, `full_log` 06:24:31).
- `5402` (8 alert agent 001) adalah perintah diagnostik/arsip operator: `alerts.json:57,60` (`auditctl -s`), `:63` (`grep … ossec.log`), `:89` (`auditctl -s` 15:14), `:93` (`journalctl -u systemd-journald`), `:95` (`tar` arsip v3), `:98` (`tar` arsip audit), `:101` (`chown` dua tar). Kedelapannya di luar jendela fase: 3 pada **14:24:33** (`full_log` 06:24:31, sebelum marker mulai 14:24:40) dan 5 pada **15:14** (pasca-fase).
- `5715` di 14:24:32 adalah login SSH operator ke manager (`alerts.json:56`), **sebelum** marker fase (14:24:40), dan bukan ART.
- Tidak ada alert dari decoder `auditd` di jendela fase; semua `location` alert adalah `journald`. Artinya: **kanal delivery hidup** (lihat 20 alert `runuser`), tetapi **tidak ada rule yang menaikkan EXECVE ART ke level ≥ 5**.

### Tindakan
1. Di Bab IV, jangan menyebut 21 alert sebagai "aktivitas serangan" atau "TP". 20 di antaranya adalah *canary delivery* sesi `runuser`; 1 adalah penutupan shell operator.
2. Sebutkan secara eksplisit bahwa label `DALAM_MARKER` di `analisis_atribusi…:18-37` berarti **dalam jendela waktu**, bukan **berkaitan dengan ART**.
3. Pertahankan `location: journald` sebagai bukti bahwa alert sampai ke manager; jangan menyamakannya dengan bukti bahwa `audit.log` dibaca `logcollector` (lihat Q3).

---

## 3. Q3 — Apakah kalimat "Recall T1059.004 0/10" valid? Bagaimana dibandingkan dengan baseline 26 Nov?

### Verdict
**Valid sebagai pengukuran jumlah alert; belum cukup sebagai klaim "celah cakupan ruleset teramati".** Status: **TERKUNCI (pengukuran)** / **PENDING (tautan decode + hash ruleset)**.

Kalimat yang diajukan Peneliti — *"Recall 0/10 hanya berlaku untuk baris T1059.004 pada ruleset default Wazuh v4.14.11 + kernel 208, dengan telemetri hidup"* — **arahnya benar, tetapi belum lengkap**. Tambahkan empat hal:

1. **Definisi 0/10:** "0 dari 10 iterasi memiliki alert `level ≥ 5` dengan MITRE `T1059.004` (strict)." Bukan "0 alert" (ada 21 alert level 3).
2. **Ketidakpastian:** CI Wilson 95% untuk 0/10 = **0–27,8%** (angka Canon; saya tidak menghitung ulang).
3. **Cakupan:** satu fase, satu hari, n=10, **bukan hold-out**, dan **tidak menguji akumulasi lintas iterasi** karena kadens v3 memisahkan iterasi 250 dtk ( berbeda dari 26 Nov yang berjeda ~5 dtk, `bukti/verifikasi_v1_lengkap_2026-12-11.txt:17-20`).
4. **Tautan bukti:** "terkumpul" terbukti (490 EXECVE di `audit.log`, `bukti_ronde_v3.txt:145`); "didecode + dinilai" **belum** diamati untuk baris r2 — yang ada adalah C-01 (`wazuh-logtest` pada baris 26 Nov → decoder `auditd` → rule 80700 level 0). Untuk r2, jalankan `wazuh-logtest` pada **satu baris EXECVE r2** (dari backup audit) di manager `v4.14.11-rc2`.

### Bukti
- Telemetri hidup: `bukti_ronde_v3.txt:27` (`enabled 1 … lost 0`), `:28` (`rule_execve=6`), `:78-80` (gate enabled/lost/rule), `:145` (490); `pasca_fase3_20261212_r2.txt:3-9` (`enabled 1`, `lost 0`, `active`).
- Beban kerja berjalan: `f3_iter1.out:4-42` (4 sub-tes + cleanup), `:43` (`exit=0`); `pasca_fase3…:13-22` (4 exit code 0 di setiap iterasi); `.cmd` identik 10× (`SHA256SUMS.txt:11,13,…`).
- Zero level ≥ 5: `analisis_atribusi…:12` (`Alert level>=5 dalam jendela fase: 0`), `:13` (`TP … : 0`), `:14` (`0/10`).
- Alert sampai ke manager: 21 alert di `alerts.json:68-88`; `analisis_atribusi…:4`.
- Versi: `bukti_ronde_v3.txt:33` (`wazuh_versi=v4.14.11`); `bukti/cek_manager_etc_20261212.txt:2-4` (`WAZUH_VERSION="v4.14.11"`, `WAZUH_REVISION="rc2"`). Canon masih menulis `v4.14.10-rc2` (`PROJECT_CANON.md:35`).
- Kernel: `bukti_ronde_v3.txt:23` (`5.15.0-208-generic`).
- Ruleset "default": `cek_manager_etc_20261212.txt:28` hanya ada `local_rules.xml.disabled`; hash `:30-31`. **Tidak ada hash berkas ruleset default.** Gate `ruleset_manager` lolos secara vakum: `bukti_ronde_v3.txt:81` (`sha256_manager=TIDAK_ADA harap=TIDAK_ADA`).
- Kanal `auditd` **pernah** hidup pada 12 Des (bukan pada jendela fase): `alerts.json:19-23` (03:18, decoder `auditd`) dan `:25-27` (04:12–05:02, rule 80730, `/var/log/audit/audit.log`). Ini menunjukkan `logcollector`/decoder bisa membaca audit.log, tetapi **tidak** membuktikan pembacaan pada 14:24–15:05. Karena itu `wazuh-logtest` pada baris r2 tetap diperlukan untuk menutup rantai.
- **Ketiadaan alert `auditd` pada 14:24–15:05 bukan bukti audit.log tidak dibaca.** Rule default untuk EXECVE lewat decoder `auditd` adalah **80700 level 0** (C-01), dan alert level 0 tidak ditulis ke `alerts.json`. Jadi 0 alert `auditd` di jendela fase **konsisten dengan dua kemungkinan**: (a) audit.log dibaca tetapi tidak ada rule level ≥ 1 yang cocok, atau (b) audit.log tidak dibaca. Yang membedakan hanya: `wazuh-logtest` pada baris r2, ditambah baris `ossec.log` agent yang menyatakan monitoring `audit.log` tanpa error baca.

### Perbandingan dengan 26 Nov (jangan digabung)
| Aspek | 26 Nov (baris lama) | 12 Des r2 (baris baru) |
|---|---|---|
| Telemetri | **nol record** pada jendela run (`PROJECT_CANON.md:59-60`, K-01) | **490 EXECVE**, `enabled 1`, `lost 0` |
| Status baris | `TERCEMAR-TELEMETRI` | **baru, terukur** (bukan perbaikan angka lama) |
| Versi | `v4.14.10-rc2` (Canon) | `v4.14.11-rc2` |
| Kadens | ~5 dtk antar iterasi | 250 dtk + `sleep` |
| Stimulus | ART 1,5,9,11 | ART 1,5,9,11 (manifest) |
| Hasil | 0/10 (tidak dapat dibaca) | 0/10 (dapat dibaca, dengan syarat) |

**Konsekuensi:** baris 26 Nov **tetap** `TIDAK TERUKUR/TERCEMAR-TELEMETRI`; baris 12 Des adalah **baris baru**. Jangan menjumlahkan, merata-ratakan, atau menyebut "dua run konfirmasi". Kesamaan hasil (0/10) bukan replikasi, karena yang satu tidak menghasilkan record.

### Tindakan
1. Tulis ulang kalimat menjadi: *"Pada 12 Des 2026, Fase 3 (T1059.004) pada ruleset default Wazuh v4.14.11-rc2 (kernel 5.15.0-208) menghasilkan 0/10 iterasi dengan alert level ≥ 5 strict-mitre T1059.004 (CI Wilson 95% 0–27,8%); telemetri hidup (490 EXECVE, enabled 1, lost 0). Ini bukan hold-out; baris 26 Nov tetap TERCEMAR-TELEMETRI."*
2. Jangan menulis "celah ruleset terbukti". Yang boleh: "tidak ada alert level ≥ 5; celah cakupan **laten** ditunjukkan C-01 (`wazuh-logtest` → 80700 level 0)". Untuk r2, ulangi logtest pada baris r2.
3. Bekukan hash ruleset default: `sudo bash -c 'sha256sum /var/ossec/ruleset/rules/*.xml | sort -k2' > ruleset_v4.14.11_20261212.txt`; simpan hash-nya di `bukti/`. Jika hash tidak tersedia, gate harus **gagal-tertutup**, bukan `TIDAK_ADA/TIDAK_ADA → LULUS`.
4. Catat di keterbatasan: versi manager berubah (11 Des 05:47 mtime `/var/ossec/etc`; boot manager 12 Des 01:39:32, `cek_manager_2026-12-11.txt:4`), jadi r2 **tidak sebanding langsung** dengan 26 Nov.

---

## 4. Q4 — Nilai label "ronde 1 dibatalkan (analysisd macet)" dan kelayakan menyimpan buktinya

### Verdict
**Ronde 1 tidak menghasilkan data; yang ada hanya bukti insiden.** Status: **TIDAK DIUKUR**.
**Label "analysisd macet" = gejala, bukan diagnosis.** Status label: **PENDING** (ganti redaksi).

### Bukti
- Pada 13:47:19, `wazuh-analysisd is running` **tetapi** agent 001 `Disconnected` dan socket queue menolak koneksi:
  - `bukti/fase3_20261212_r2/diag_manager_alerts_20261212.txt:10` (`wazuh-analysisd is running`), `:23` (`001 … Disconnected`), dan `:56-95` (`Failed to connect to socket 'queue/sockets/queue' … Connection refused`, 13:28:22–13:46:52).
- Sisi target: agent gagal konek dan enrollment ditolak berulang:
  - `bukti/fase3_20261212_r2/diag_target_agent_20261212.txt:15,17,19,21,23` (`Transport endpoint is not connected`, 13:39:06–13:48:25), `:11`/`:28` (`Duplicate agent name …`).
- Socket manager: `diag_manager_socket_20261212.txt:7,15` (`analysis` dan `queue` bermtime **01:40**, sedangkan `auth/com/control/...` **08:55**), dan `:24-73` enrollment duplikat tiap ~6 menit sepanjang hari. Pola mtime ini **konsisten dengan** analysisd lama tidak ikut di-restart pada 08:55; `wazuh-control status` bisa membaca pidfile yang sudah tidak melayani. **Ini belum membuktikan** process itu hang; perlu `ss -lx`/status proses. **[VERIFIKASI]**
- Pemulihan: agent `Active` pada 14:23:57 (`verif_koneksi_001_20261212.txt:6`) dan `Active` lagi pada 15:17 (`pasca_manager_fase3_20261212_r2.txt:7`); "Manager started" 14:22:59 (`alerts.json:30`) dan agent started 14:22:56 (`alerts.json:29`). Restart manager itu sendiri **tidak tercatat sebagai perintah** di artefak yang saya baca; waktu tepatnya **[VERIFIKASI]** dari `journalctl -u wazuh-manager` / `ossec.log`.

### Tindakan
1. Ganti label menjadi: *"Percobaan Fase 3 pertama (sekitar 13:28–13:48) tidak menghasilkan unit: agent 001 tidak terhubung ke manager (queue socket menolak, agent Disconnected, enrollment duplikat). Penyebab tidak ditetapkan; layanan pulih bertepatan dengan restart manager sekitar 14:22. Tidak ada marker/bukti ronde, jadi tidak ada data."*
2. **Simpan** ketiga berkas diagnostik sebagai bukti insiden (berguna untuk Bab keterbatasan dan untuk Q7). **Jangan** menghitung metrik apa pun darinya, dan **jangan** menyebutnya "ronde 1" tanpa kata "gagal/tidak menghasilkan data".
3. Pastikan tidak ada direktori ronde 1 di target yang tercampur: `ls -la ~/hasil_eksperimen/v3_fase3_20261212*`. Jika ada EXECVE r1 di `audit.log`, itu di luar jendela r2 (r2 mulai 14:24:40), jadi **tidak mencemari r2**; tetapi jangan menghitung "total harian" dari backup audit tanpa memisahkan r1.
4. Catat sebagai deviasi: restart manager (waktu [VERIFIKASI]) dan outage 13:28–13:48.

---

## 5. Q5 — Integritas artefak: hash, tar, dan 103 vs 120 baris

### Verdict
- **Konsistensi tekstual hash: TERKUNCI** (nilai di sidecar sama dengan nilai di keluaran pasca).
- **Verifikasi kriptografis dan isi tar: PENDING** (tidak dapat saya jalankan).
- **103 vs 120 baris: TERKUNCI** (beda waktu snapshot, bukan kontradiksi).

### Bukti
- Hash tar konsisten di dua tempat:
  - `pasca_fase3_20261212_r2.txt:23-24` = `5a4ecf…` (v3) dan `f0f1f3…` (audit); sama dengan `arsip_fase3_20261212_r2.sha256:1-2`.
  - `pasca_manager_fase3_20261212_r2.txt:56` = `8f4c56…` (alerts); sama dengan `alerts_fase3_20261212_r2.sha256:1`.
- Hash manifest konsisten di tiga tempat: `uji_v3_manifest_20261212.txt:14`, `bukti_ronde_v3.txt:105`, `CATATAN_PEMBIMBING_2026-12-11_manifest.md:5` (semua `9768c9a4…b90f1`).
- Hash skrip konsisten: `bukti_ronde_v3.txt:20` dan `:187` (`8061705f…690e7`).
- `.cmd` 10× ber-hash sama: `SHA256SUMS.txt:11,13,15,17,19,21,23,25,27,29`.
- 103 vs 120:
  - `pasca_manager…:46-47` — pada **15:14:33**, `alerts.json` = **103 baris**, 49 alert sejak 14:24.
  - Salinan lokal `alerts/alerts.json` = **120 baris** (dibaca sampai baris 120); 17 baris tambahan (`:104-120`) bertimestamp **15:17** dan berisi aksi operator (termasuk perintah `tar` yang membuat arsip alerts, `:118`). Baris `:89-103` sudah ada pada snapshot 15:14. Jadi tidak ada baris yang hilang/duplikat.
  - Jadi 103 → 120 adalah **pertambahan snapshot**, bukan data hilang/duplikat. Yang formal tetap **21 alert** dalam jendela+buffer (`analisis_atribusi…:4`).

### Tindakan
1. Jalankan `sha256sum -c SHA256SUMS.txt` dan `sha256sum -c *.sha256` pada salinan di host (di luar VM), lalu simpan hasilnya di `bukti/`.
2. Ekstrak tar di mesin host (bukan di VM), lalu: (a) hitung ulang 490/total dengan `--hitung-jendela` pada `audit.log*` hasil ekstrak; (b) periksa isi tar (lihat Q6).
3. Di dokumen, setiap kali menyebut "jumlah alert", sebutkan **cutoff**-nya: 21 (jendela+buffer), 49 (sejak 14:24, termasuk pasca-fase), atau 120 (snapshot 15:17). Jangan mencampur.

---

## 6. Q6 — Apakah ada kebocoran kunci (SSH baru, `manage_agents -e`)?

### Verdict
**Tidak ada materi kunci yang saya temukan di berkas teks yang saya baca; isi tar belum saya periksa.** Status: **PENDING**.

### Bukti
- `manage_agents -e 001` dijalankan 14:23:04 dan tercatat sebagai **perintah** sudo (rule 5402), bukan keluarannya: `alerts.json:40` (`COMMAND=/var/ossec/bin/manage_agents -e 001`); `alerts.log:314,317` juga hanya memuat command line.
- `client.keys` target: `diag_target_agent_20261212.txt:3-5` (mtime 29 Nov, `LEN_KEY=64`, `sha256=09c876…`). Nilai kunci tidak dicetak.
- Kunci SSH baru: `deviasi_ssh_manager_20261212.txt:1,3` (hanya **hash `.pub`** `26908c…`). Percobaan `UJI_BATCHMODE_ROOT_EPOCH` pertama **gagal** (`Host key verification failed.`) dan diperbaiki lewat `known_hosts` (`deviasi_ssh_manager_20261212_b.txt:1-13`, fingerprint host + epoch `1797047914`). Private key `id_ed25519_wazuh` tetap di target; tidak tercetak di artefak teks.
- Grep saya untuk penanda kunci (`PRIVATE KEY`, `BEGIN OPENSSH`, `ssh-ed25519`, `id_ed25519`, `manage_agents`) di seluruh berkas teks repo hanya menemukan: hash `.pub` di atas, nama berkas `client.keys` (bukan isinya), dan command line `manage_agents -e 001` di `alerts.json:40`/`alerts.log:314,317`. Untuk pola base64 panjang saya **tidak** melakukan pemindaian menyeluruh (lihat batas metode).

### Risiko (bukan temuan kebocoran)
1. **Kunci privat ada di mesin penyerang** (target) dan dipakai SSH ke manager sebagai `wazuhadmin` (gate `jam_manager`, `bukti_ronde_v3.txt:76`). Di lab ini penyerang = korban; di luar lab ini adalah jalur lateral. Dokumentasikan sebagai deviasi lab, dan hapus/rotasi setelah penelitian.
2. **`manage_agents -e` mencetak kunci agent ke TTY.** Jika keluarannya pernah diarahkan ke berkas/screenshot yang ikut diarsipkan, itu kebocoran. Saya tidak melihatnya di tar (belum diperiksa).
3. **Tar belum diperiksa** — bisa memuat log terminal, `bash_history`, atau `journalctl` yang menangkap keluaran kunci.

### Tindakan
1. Ekstrak tar di host, lalu:
   `grep -RInE "BEGIN (OPENSSH|RSA|EC|DSA) PRIVATE KEY|ssh-ed25519 AAAA|Agent key|ID: 001" <hasil-ekstrak>`
   dan `grep -RInE "[A-Za-z0-9+/]{60,}={0,2}" <hasil-ekstrak>` (tinjau manual; banyak false positive base64).
2. Jika ada kunci: **jangan** commit/unggah; rotasi agent (`manage_agents -r 001` lalu enroll ulang) dan hapus `id_ed25519_wazuh` dari target + `authorized_keys` manager setelah penelitian.
3. Simpan hanya hash `.pub` dan fingerprint (yang sudah ada) di dokumen; itu aman.

---

## 7. Q7 — Gate apa yang perlu ditambah/diperkuat (khususnya `agent_control -l` sisi manager)?

### Verdict
**Ya, gate sisi manager wajib ditambahkan.** Gate `agen_wazuh` yang ada **tidak** menguji apa yang diklaim. Status: **PENDING** (usulan).

### Bukti
- `skrip/ronde_v3.sh:652` — gate `agen_wazuh` hanya `systemctl is-active` (sisi target); `:988` — pemeriksaan per-iterasi juga `systemctl is-active`; `:1024-1027` — abort jika bukan `active`.
- Insiden ronde 1: manager melihat `001 … Disconnected` (`diag_manager_alerts…:23`) sementara target hanya sibuk reconnect (`diag_target_agent…:12-23`). Artinya: `systemctl is-active` bisa `active` sementara **tidak ada alert yang sampai**. Persis yang tidak ditangkap gate.
- Gate lain yang lemah:
  - `ruleset_manager`: `bukti_ronde_v3.txt:81` — `TIDAK_ADA`/`TIDAK_ADA` → `LULUS` (vakum).
  - `ossec_conf`: gate `bukti_ronde_v3.txt:94` hanya `berkas_terbaca`; hash memang dicatat di provenance `:32` (`d8257be…`) tetapi **tidak dibandingkan** dengan nilai beku.
  - Gate akhir `xa >= ITERASI`: `skrip/ronde_v3.sh:1044` — 490 ≥ 10; tidak mendeteksi iterasi yang hanya menjalankan sebagian sub-tes.
  - Per-iterasi hanya abort jika `delta <= 0` (`:999`) atau `kosong >= MAKS_KOSONG` (`:1029`); delta 1 pun lolos.

### Usulan gate (untuk ronde berikutnya; jangan ubah skrip beku `8061705f…690e7` tanpa versi baru)
1. **Manager-side Active (wajib, pre-flight dan pasca-fase):**
   `ssh wazuhadmin@192.168.56.10 'sudo -n /var/ossec/bin/agent_control -l'` → harus memuat `001 … Active`. Jika `sudo -n` tidak tersedia, Peneliti menjalankan perintah itu di manager dan menempelkan keluarannya ke `bukti/` sebelum fase dimulai. Ini menutup kegagalan ronde 1.
2. **Canary delivery per iterasi (sudah ada, jadikan eksplisit):** 2 alert PAM `runuser` per iterasi (`alerts.json:68-87`) adalah bukti delivery. Tambahkan pemeriksaan pasca-fase: setiap iterasi harus punya ≥1 alert `runuser` di manager; jika tidak, tandai iterasi itu `DELIVERY_GAGAL` dan jangan hitung recall-nya.
3. **Ruleset hash gagal-tertutup:** hash `*/ruleset/rules/*.xml` + `local_rules.xml` (aktif/tidak) + `ossec.conf` manager & agent; bandingkan dengan nilai beku; jika tidak ada nilai pembanding → **GAGAL**, bukan LULUS.
4. **Ambang EXECVE per iterasi:** ganti `delta <= 0` dengan `delta < 40` (atau ambang pra-registrasi lain yang punya margin), dan gate akhir `xa >= 40 * ITERASI` (bukan `>= ITERASI`). Jelaskan bahwa 49 adalah angka r2, bukan angka yang boleh di-hardcode tanpa justifikasi.
5. **Laporkan dua jendela:** `t1_terakhir` dan `akhir`; atau pakai `t1` iterasi terakhir untuk `[AMBANG-V3]` agar 959/944 tidak perlu dijelaskan ulang.
6. **Sanity exclusion uji asap:** cetak tiga angka (14/23/36 di `bukti_ronde_v3.txt:83-86`) beserta predikatnya, dan **assert** `max(ABAIKAN_FILE) < serial pertama fase` (tidak ada tumpang-tindih).
7. **Gate lingkungan (Canon §7.8 belum ditegakkan):** tolak ronde jika `uptime -s` berubah, `pid auditd` berubah, `journalctl -u systemd-journald` memuat entri **start/restart/stop** selama ronde, atau `auditctl -s` bukan `enabled 1/lost 0` pada akhir. `pasca_fase3…:10-11` (`-- No entries --`) menunjukkan cek ini sudah dilakukan **pasca**, tetapi belum menjadi gate gagal-keras.
8. **Gate "audit.log benar-benar dibaca agent":** `alerts.json` tidak dapat membuktikan ini karena rule 80700 level 0 tidak tercatat. Tambahkan gate: (a) `ossec.log` agent memuat `Monitoring … /var/log/audit/audit.log` dan tidak memuat error baca pada jam fase; (b) satu baris EXECVE r2 diuji `wazuh-logtest` di manager dan hasilnya dilampirkan (`rule 80700, level 0`); (c) bila manager punya `archives.json`/`logall_json`, aktifkan **sebelum** ronde agar pembacaan dapat dibuktikan dari sisi manager — bukan setelah.

---

## 8. Q8 — Status data ini: design-set, baseline, atau hold-out?

### Verdict
**Baseline observasional pada ruleset default + calon design-set untuk E0b. BUKAN hold-out.** Status: **TERKUNCI**.

### Bukti
- Canon: Opsi A = ulang Fase 3 default, **deviasi protokol** (`PROJECT_CANON.md:84`); B = hold-out H0/H1 (`:85`); desain rule di design-set (`:96`); R1/R2 = design-set, R3 = hold-out (`:97-98`).
- r2 adalah eksekusi Opsi A (satu fase, default), bukan H0/H1. Tidak ada ronde H0/H1 di artefak.
- Jika data r2 dipakai untuk merancang E0b (mis. memilih fitur semantik dari 490 EXECVE), maka data itu **terekspos desain**; memakainya lagi sebagai H0 akan menjadi kebocoran (design/evaluation leakage).

### Tindakan
1. Di Bab IV, tempatkan r2 di kolom **Baseline** (baris T1059.004 baru), bukan di kolom H0/H1.
2. H0 dan H1 harus ronde baru dengan skrip/kadens identik (Canon §4.4:87) dan **lingkungan yang sama** (versi, ruleset, kernel). Karena versi berubah, bekukan `v4.14.11-rc2` untuk H0/H1, atau jalankan keduanya pada versi yang sama.
3. Jangan memakai r2 sebagai H0 hanya karena tanggalnya dekat. Itu akan membatalkan status hold-out (Canon §7.4).

---

## 9. Temuan baru yang tidak masuk delapan pertanyaan (wajib dicatat)

### 9.1 Peristiwa 12 Des 03:18:56 — journald crash + `audit_enabled=0` (di luar jendela r2)
- `alerts.json:19-22` — **empat** alert `ANOM_ABEND` (`sig=6`, **rule 80711, level 10**) pada 03:18:56 (agent 001): `systemd-logind`, `systemd-journald`, `systemd-networkd`, `systemd-udevd`.
- `alerts.json:23` — `CONFIG_CHANGE … op=set audit_enabled=0 old=1 … comm="systemd-journal" exe="/usr/lib/systemd/systemd-journald"` (rule 80705, level 3).
- Ini adalah **kejadian tambahan** dengan pola yang sama seperti K-11a: restart/keruntuhan journald **bertepatan dengan** `audit_enabled=0` (bukan sebab yang terbukti). Kejadian ini **lebih awal** dari timestamp `08:42:52` (`cek_awal_sesi…:2`; artinya belum diketahui, lihat §9.2) dan **di luar** jendela r2, jadi **tidak mencemari r2**. Tetapi:
  - Catat di Bab keterbatasan: VM tidak stabil pada hari ronde (03:18 crash journald + `audit_enabled=0`, 11:28 soft lockup `uji_v3_manifest…:13`, 13:28–13:46 outage manager, restart manager 14:22).
  - Untuk K-11b: periksa transisi `audit_enabled=1 old=0` di `audit.log` antara 03:18 dan 10:27 (saat `cek_awal_sesi…:3` sudah `enabled 1`). Jika record itu ada, itu bukti transisi yang selama ini hilang untuk 26 Nov; jika tidak ada, itu pertanyaan baru. **Jangan** menyimpulkan sebab dari kejadian ini.
  - **Pengamatan yang relevan untuk K-11b (bukan kesimpulan):** pada 12 Des, sesudah `audit_enabled=0` di 03:18, record `AVC` **tetap muncul** 04:12–05:02 (`alerts.json:25-27`). Pada 26 Nov, sesudah satu `AVC` 16:20:31, **nol record tipe apa pun** sampai 23:33 (`PROJECT_CANON.md:59`). Maka "`enabled 0`" saja **tidak otomatis** menjelaskan keheningan total; bila `enabled 0` memang bertahan 03:18–08:42, berarti ada perbedaan perilaku antara kedua hari yang belum diketahui. Ini alasan tambahan untuk **tidak** menulis "penyebabnya `enabled 0`" sebelum K-11 `CLOSED`. **[VERIFIKASI]** rekam `CONFIG_CHANGE op=set audit_enabled=*` pada 12 Des dari `audit.log`.

### 9.2 Timestamp `08:42:52` di `cek_awal_sesi` tidak berlabel — jangan dikutip sebagai waktu boot
- `cek_awal_sesi_20261212.txt:2` = `2026-12-12 08:42:52` **tanpa label perintah**; `:3` (`enabled 1`), `:5` (`pid 629`), `:6-7` (`timedatectl` 10:27:12, `System clock synchronized: yes`).
- Tiga fakta yang membatasi tafsir:
  1. `alerts.json:1` — agent 001 `started` **01:40:31**; `:19-23` — alert 03:18:56 dari target yang sama. Maka `08:42:52` **bukan** waktu boot sistem.
  2. `alerts.json:25-27` — record `auditd` dari **`location=/var/log/audit/audit.log`** sudah terkumpul **04:12, 04:57, 05:02**. Maka `08:42:52` juga **tidak mungkin** berarti "auditd baru hidup" (audit sudah menghasilkan record sebelumnya).
  3. `pid auditd = 629` sama pada 10:27 (`:5`) dan 14:24:31 (`bukti_ronde_v3.txt:27`), jadi auditd tidak restart di antara kedua titik itu.
- Kesimpulan: arti `08:42:52` **belum diketahui** (kandidat: mtime/`ActiveEnterTimestamp` suatu unit lain, `stat` berkas, atau keluaran `last`). **[VERIFIKASI]** jalankan dengan label eksplisit: `uptime -s`, `systemctl show auditd -p ActiveEnterTimestamp`, `stat -c '%y %n' /var/log/audit/audit.log`, `last -x | head`. **Jangan** memakai `08:42:52` di Bab IV sebelum diverifikasi.
- Manager: `cek_manager_2026-12-11.txt:4` (uptime 01:39:32), `:8-9` (`v4.14.11`, `rc2`); restart lagi ~14:22:57 (`alerts.json:30`). Jadi **keseragaman lingkungan dengan 26 Nov pasti hilang** dari sisi manager.

### 9.3 `[PREFLIGHT] ruleset_manager` vakum dan `ossec_conf` hanya keterbacaan
- `bukti_ronde_v3.txt:81` (`sha256_manager=TIDAK_ADA harap=TIDAK_ADA`), `:94` (`ossec_conf OK detail=berkas_terbaca`; hash `d8257be…` ada di provenance `:32`, tetapi tidak dibandingkan dengan nilai beku).
- `[PREFLIGHT-RINGKAS] … lulus=19` (`:97`) menghitung gate vakum itu sebagai lulus. Klaim "19/19" harus ditulis "19 gate, 3 di antaranya tidak menguji klaimnya" atau diperbaiki.

### 9.4 Tiga angka uji asap yang tidak kongruen
- `bukti_ronde_v3.txt:83` (`record_execve_baru=14`), `:84` (`uji_asap_serial_dikecualikan=36`), `:86` (`execve_serial_total_jendela_asap=23`).
- Ketiganya dari predikat berbeda; jelaskan di metode dan tambahkan assert tidak ada tumpang-tindih dengan serial fase (lihat Q7 butir 6).

### 9.5 Versi manager berubah dari Canon
- `PROJECT_CANON.md:35` menulis `v4.14.10-rc2`; `cek_manager_etc_20261212.txt:2-4` menulis `v4.14.11`/`rc2`; `diag_target_agent…:12` meminta "v4.14.11 or higher".
- Data mentah menang: **perbarui Canon** (atau tulis eksplisit bahwa 26 Nov memakai 4.14.10-rc2 dan 12 Des memakai 4.14.11-rc2). Jangan biarkan dua versi ditulis sebagai satu.

### 9.6 Jam di `full_log` 8 jam di belakang `timestamp`
- `alerts.json:68` — `timestamp` **14:24:41+0800**, tetapi teks `full_log` **"Dec 12 06:24:40"**. Pola sama pada `:40` (14:23:04 vs 06:23:03), `:57` (14:24:33 vs 06:24:31), dan `:88` (15:05:13 vs 07:05:12).
- Artinya: teks journald dirender dalam UTC (atau zona 0) sementara `timestamp` alert memakai +0800. **Jangan** mengutip jam `full_log` sebagai jam lokal di Bab IV; gunakan `timestamp` dan `markers_v3.tsv` (keduanya +0800). Ini **tidak** mengubah 21 alert/0 TP karena analisis memakai `timestamp`.
- **[VERIFIKASI]** penyebab tampilan (TZ journald): periksa `timedatectl` dan `journalctl --utc` di kedua VM. Jika journald memang UTC, sebutkan di metode agar pembaca tidak mengira ada selisih jam 8 jam antar-VM.

---

## 10. Ringkasan status per pertanyaan

| Q | Topik | Status | Satu baris |
|---|---|---|---|
| Q1 | 49/iterasi, 490, 959 vs 944 | **TERKUNCI** (kecuali 60 vs 49 = **PENDING**) | Konsisten; +15 = jendela 3 dtk + proses harness |
| Q2 | Atribusi 21 alert | **TERKUNCI** | 20 `runuser` + 1 penutupan shell operator; 0 ART |
| Q3 | Validitas 0/10 & banding 26 Nov | **TERKUNCI** (pengukuran) / **PENDING** (decode+hash+baca audit.log) | 0/10 sah; baris baru; bukan hold-out |
| Q4 | Ronde 1 dibatalkan | **TIDAK DIUKUR** | Hanya insiden; label "macet" = gejala |
| Q5 | Integritas & 103 vs 120 | **TERKUNCI** (103 vs 120) / **PENDING** (tar/hash) | Beda snapshot; tar belum diperiksa |
| Q6 | Kebocoran kunci | **PENDING** | Tidak ada di teks; tar belum diperiksa |
| Q7 | Gate manager-side | **PENDING** | `agent_control -l` wajib; ruleset hash gagal-tertutup |
| Q8 | Design-set/hold-out | **TERKUNCI** | Baseline + design-set, bukan H0/H1 |

---

## 11. Usul status K-02 (eksplisit)

**K-02 tidak boleh dinaikkan ke `CLOSED` sekarang.** Alasan:

1. **B belum dijalankan.** K-02 = A + B (`PROJECT_CANON.md:82-85`); yang selesai baru A (eksekusi), dan itu pun belum diverifikasi penuh.
2. **Empat syarat validitas A belum dipenuhi:**
   - (i) `wazuh-logtest` pada baris EXECVE **r2** (bukan baru C-01 pada baris 26 Nov);
   - (ii) hash ruleset default + `ossec_conf` yang dibekukan dan dibandingkan;
   - (iii) penjelasan 60 vs 49;
   - (iv) verifikasi isi tar + `sha256sum -c`.
3. **Aturan dua jalur LEDGER** (`LEDGER.md:5`): butuh (a) keluaran mentah dan (b) catatan review yang menyarankan penutupan. (a) ada; (b) **belum** — catatan ini belum menyarankan penutupan penuh.
4. **Klaim "terbukti" dilarang** untuk item yang belum `CLOSED` (`AGENTS.md`). Saat ini yang sah: "terukur 0/10 dengan telemetri hidup; celah laten lewat C-01".

**Usul konkret (Pembimbing yang memutuskan):**
- **Pecah K-02** menjadi:
  - **K-02a — Opsi A (eksekusi Fase 3 default 12 Des):** calon `CLOSED` **setelah** empat syarat di atas dipenuhi. Bukti: `bukti/fase3_20261212_r2/**` + catatan ini.
  - **K-02b — Opsi B (H0 vs H1):** tetap `OPEN` sampai ronde hold-out dijalankan dengan skrip/kadens/lingkungan identik.
- Jika tidak dipecah: **tetap `OPEN`**, dan tambahkan baris "A terlaksana 12 Des; verifikasi PENDING" di kolom bukti.
- **Jangan** menaikkan ke `DUGAAN-KUAT` untuk seluruh K-02, karena "DUGAAN-KUAT" akan mencampur klaim A (kuat) dan B (belum ada).

**Yang sudah terpenuhi dari syarat penundaan 3 Des** (`LEDGER.md:10`): (b) `auditctl -s` pasca-uji = `enabled 1`, `lost 0` (`pasca_fase3…:3-9`); (c) manifest beku `9768c9a4…` (`bukti_ronde_v3.txt:105`); (a) mitigasi journald — **tidak ada** entri journald selama ronde (`pasca_fase3…:10-11`), tetapi kebijakan §7.8 belum menjadi gate gagal-keras.

---

## 12. Berkas yang saya baca

**Ronde 2 — inti:**
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/bukti_ronde_v3.txt` (seluruh, 194 baris)
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/fase_ringkas.tsv`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/jendela.tsv`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/markers_v3.tsv`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/preflight_ringkas.tsv`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/preflight_abai_uji_asap.txt`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/SHA256SUMS.txt`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/prov_ringkas.txt`
- `bukti/fase3_20261212_r2/v3_fase3_20261212_r2/ronde/f3_iter1.out`, `f3_iter1.cmd`, `f3_iter9.out`, `wordlist_fase3.txt`

**Ronde 2 — analisis/pasca:**
- `bukti/fase3_20261212_r2/analisis_atribusi_fase3_20261212_r2.txt`
- `bukti/fase3_20261212_r2/pasca_fase3_20261212_r2.txt`
- `bukti/fase3_20261212_r2/pasca_manager_fase3_20261212_r2.txt`
- `bukti/fase3_20261212_r2/verif_koneksi_001_20261212.txt`
- `bukti/fase3_20261212_r2/arsip_fase3_20261212_r2.sha256`
- `bukti/fase3_20261212_r2/alerts_fase3_20261212_r2.sha256`
- `bukti/fase3_20261212_r2/alerts/alerts.json` (baris 1–120, dibaca penuh) dan `alerts/alerts.log` (baris 1–12, 314, 317)

**Ronde 1 / diagnostik:**
- `bukti/fase3_20261212_r2/diag_manager_alerts_20261212.txt`
- `bukti/fase3_20261212_r2/diag_manager_socket_20261212.txt`
- `bukti/fase3_20261212_r2/diag_target_agent_20261212.txt`

**Lingkungan / manifest / skrip:**
- `bukti/uji_v3_manifest_20261212.txt`
- `bukti/cek_awal_sesi_20261212.txt`
- `bukti/cek_manager_2026-12-11.txt`
- `bukti/cek_manager_etc_20261212.txt` (bagian 1–48, 284–288, 595)
- `bukti/deviasi_ssh_manager_20261212.txt`
- `bukti/deviasi_ssh_manager_20261212_b.txt`
- `bukti/verifikasi_v1_lengkap_2026-12-11.txt` (baris 1–60)
- `skrip/ronde_v3.sh` (baris 160–219, 600–729, 780–903, 950–1044)
- `skrip/art_manifest_fase3.txt` (baris 1–30)
- `PROJECT_CANON.md` (Bagian 3, 4.3–4.4, 6–8)
- `LEDGER.md` (baris 3–23)
- `CATATAN_PEMBIMBING_2026-12-11_manifest.md` (baris 1–70)

---

## 13. Yang tidak saya lihat

1. **Isi `audit_backup_fase3_20261212_r2.tar.gz`** dan `v3_fase3_20261212_r2.tar.gz` — tidak dapat diperiksa di host ini: shell Reviewer menolak `tar`, `sha256sum`, dan `python3` di luar allowlist. Karena itu:
   - 490 EXECVE dan seluruh angka `jendela.tsv` **tidak saya hitung ulang** dari `audit.log*`; saya hanya memeriksa konsistensi internal laporan.
   - Audit transisi `audit_enabled` 12 Des 03:18–10:27 (K-11b) **tidak** dapat saya periksa.
   - Kebocoran kunci di dalam tar **tidak** dapat saya pastikan.
2. **`alerts_fase3_20261212_r2.tar.gz`** (manager) — tidak diekstrak; saya hanya membaca salinan `alerts.json`/`alerts.log` yang sudah diekspor.
3. **`SHA256SUMS.txt` dan `*.sha256`** — nilainya saya bandingkan secara tekstual, **bukan** saya hitung ulang (tidak ada `sha256sum` di host ini).
4. **`wazuh-logtest` pada baris EXECVE r2** — tidak ada di artefak; C-01 memakai baris 26 Nov. Ini titik lemah Q3.
5. **Hash berkas ruleset default** (`/var/ossec/ruleset/rules/*.xml`) — tidak ada di artefak.
6. **`ossec.log` manager** penuh untuk 14:21–14:24 (waktu restart) — tidak ada; saya hanya melihat `alerts.json`/daftar direktori.
7. **`ossec.conf` agent** isinya — hanya hash `d8257be…` (`prov_ringkas.txt:6`), bukan isi.
8. **Data ronde 1** — tidak ada marker/`bukti_ronde_v3.txt`/`fase_ringkas.tsv`; hanya diagnostik.
9. **Status proses manager saat outage** (`ss -lx`, `ps`, `strace`) — tidak ada; label "analysisd macet" tetap gejala.
10. **Keluaran `manage_agents -e 001`** — tidak ada di artefak teks yang saya baca; hanya command line-nya.
11. **`ossec.log` agent pada 14:24–15:05** — tidak ada; jadi saya tidak dapat memastikan apakah `logcollector` agent masih memantau `/var/log/audit/audit.log` selama fase (lihat Q3 dan Q7 butir 8).

---

*Catatan ini hanya mengusulkan. Penutupan/status ledger ditulis oleh Pembimbing setelah Teknis memverifikasi dengan keluaran mentah.*
