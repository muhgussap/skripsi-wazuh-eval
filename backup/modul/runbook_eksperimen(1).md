# RUNBOOK EKSPERIMEN — Langkah Praktis dari Nol

**Arsitektur:** Wazuh Manager all-in-one v4.14 (4 vCPU / 8 GB) + Target Ubuntu Server 22.04 (agent + auditd + rsyslog), keduanya host-only, IP statis.
**Cara pakai:** kerjakan bagian A → H berurutan. Setiap langkah punya **Tanda berhasil** — jangan lanjut ke langkah berikutnya sebelum tanda itu tercapai. Ganti semua angka/IP yang saya tandai `<GANTI>` dengan nilai Anda.

---

## Bagian A — Pulihkan & re-analisis baseline 10 Nov (opsional, ±15 menit)

Data lama Anda bernilai sebagai **pilot study** di skripsi: bukti mengapa prosedur awal direvisi.

**A1.** Di **Wazuh Manager**, cek apakah alert 10 Nov masih ada (Wazuh merotasi alert per hari):
```bash
ls -lh /var/ossec/logs/alerts/ | grep -i nov
```
> **Tanda berhasil:** muncul file seperti `alerts-2026-Nov-10.json`. Kalau tidak ada, lompat ke Bagian B dan tandai 10 Nov sebagai pilot tanpa re-analisis.

**A2.** Simpan salinannya (jangan kerjakan di file aslinya):
```bash
mkdir -p ~/baseline_10nov
sudo cp /var/ossec/logs/alerts/alerts-2026-Nov-10.json ~/baseline_10nov/alerts.json
sudo chown $USER:$USER ~/baseline_10nov/alerts.json
```

**A3.** Di **Target Server**, cek apakah marker masih ada di syslog:
```bash
grep -h "TEST-T1110.001-iter1-START" /var/log/syslog* | head
```
> **Tanda berhasil:** ada baris marker. Kalau kosong (terrotasi/truncate), data 10 Nov **tidak bisa** diatribusikan ulang — tandai sebagai pilot dan lanjut.

**A4.** Di **Target Server**, ekspor semua marker (pencocokan menerima baik `BENIGN-iter…` maupun `BENIGN-WORKLOAD-iter…`):
```bash
grep -hE "(TEST|BENIGN)-[A-Za-z0-9._-]*-iter[0-9]+-(START|END)" /var/log/syslog* | sort -M > ~/baseline_10nov/markers.txt
wc -l ~/baseline_10nov/markers.txt
```
> **Tanda berhasil:** 80 baris (4 skenario × 10 iterasi × 2 marker). Kurang = marker hilang; catat di jurnal eksperimen.

**A5.** Pindahkan kedua file ke satu mesin (manager atau laptop), lalu jalankan alat analisis (file `analyze_wazuh_eval.py`, cara mendapatkannya di Bagian H0):
```bash
python3 analyze_wazuh_eval.py --alerts alerts.json --markers markers.txt --year 2026 --outdir hasil_pilot --strict-mitre
```
> **Tanda berhasil:** muncul summary. Rekor hasilnya (TP/FN/FP/TN dan "Alert tak teratribusi") — ini bahan Bab IV bagian pilot.

---

## Bagian B — Sinkronisasi jam (±10 menit, di KEDUA VM)

Atribusi alert↔marker lintas mesin mati kalau jam kedua VM beda. Wajib sebelum eksperimen.

```bash
sudo timedatectl set-timezone Asia/Jakarta
date
```
Jalankan di kedua VM, bandingkan output `date`:
> **Tanda berhasil:** selisih waktu kedua VM **< 2 detik**.

Kalau selisih besar:
- **VM punya akses internet** (adapter NAT kedua):
  ```bash
  sudo apt install -y chrony && sudo systemctl enable --now chrony
  ```
- **Tidak ada internet:** pastikan VirtualBox Guest Additions terpasang di kedua VM (time sync otomatis dari host), cek ulang `date`.

---

## Bagian C — Telemetri T1046: logging iptables (±20 menit, di TARGET)

Inilah yang membuat port scan **punya jejak** — penyebab FN=10 kemarin adalah tidak ada telemetry-nya sama sekali.

**C1.** Cek file log apa saja yang dibaca Wazuh agent:
```bash
sudo grep "<location>" /var/ossec/etc/ossec.conf
```
> **Tanda berhasil:** ada `/var/log/syslog` **atau** `/var/log/kern.log`. Kalau keduanya tidak ada, edit `ossec.conf`, tambahkan blok berikut sebelum `</ossec_config>`, lalu `sudo systemctl restart wazuh-agent`:
```xml
<localfile>
  <log_format>syslog</log_format>
  <location>/var/log/kern.log</location>
</localfile>
```

**C2.** Pasang rule iptables yang mencatat koneksi baru ke rentang port 1–1024. Port 22 **sengaja dikecualikan** supaya FP kategori brute force (auth.log) tidak tercampur dengan FP kategori scan:
```bash
sudo iptables -A INPUT -p tcp -m conntrack --ctstate NEW -m multiport \
  --dports 1:21,23:1024 -m limit --limit 60/min --limit-burst 120 \
  -j LOG --log-prefix "IPT-SCAN-IN " --log-level 4
sudo apt install -y iptables-persistent
sudo netfilter-persistent save
```

**C3.** Uji manual bahwa jejaknya benar-benar tercatat:
```bash
sudo nmap -sT -p 1-500 <GANTI: IP host-only TARGET sendiri, cek dengan `ip -4 addr`>
sudo tail -20 /var/log/kern.log
```
> **Tanda berhasil:** banyak baris berisi `IPT-SCAN-IN ... DPT=...`. Di Wazuh Dashboard mungkin muncul alert level rendah — itu normal; yang mengangkatnya jadi deteksi T1046 adalah rule custom di Bagian D.

---

## Bagian D — Custom rule T1046 (±15 menit, di MANAGER)

File `local_rules_t1046.xml` disertakan. Konsepnya **rule chaining**: rule parent menangkap satu koneksi terlog (level 3, di bawah ambang), rule child mengangkatnya jadi deteksi kalau terjadi `frequency` kali dalam `timeframe` detik.

**D1.** Salin isi `local_rules_t1046.xml` ke:
```bash
sudo nano /var/ossec/etc/rules/local_rules.xml
```

**D2.** Uji sintaks + decoder tanpa restart:
```bash
sudo /var/ossec/bin/wazuh-logtest
```
tempel baris uji ini:
```
Nov 23 10:00:00 target-server-01 kernel: IPT-SCAN-IN IN=eth0 OUT= MAC= SRC=192.168.56.1 DST=192.168.56.10 PROTO=TCP SPT=50000 DPT=80 SYN
```
> **Tanda berhasil:** output menyebut rule **100210** (level 3). Keluar dengan `quit` atau Ctrl-D.

**D3.** Restart dan uji live:
```bash
sudo systemctl restart wazuh-manager
# jalankan lagi nmap seperti C3, lalu:
sleep 90
sudo grep 100211 /var/ossec/logs/alerts/alerts.json | tail -3
```
> **Tanda berhasil:** ada alert rule 100211 dengan `mitre` berisi T1046. Kalau **tidak menyala**: turunkan `frequency` ke `10` di XML, restart, uji lagi — lalu naikkan pelan-pelan. Catat nilai akhirnya; perilaku `frequency` ini bagian dari dokumentasi tuning Anda.

---

## Bagian E — Protokol fase: cegah kontaminasi state (aturan main eksperimen)

Inilah perbaikan untuk kasus rule 40112 kemarin (login sah benign "mencuri" state hydra).

**Aturan wajib, tulis juga di skripsi (Bab III):**
1. **Jangan pernah lagi `truncate`** `alerts.json` / `syslog` / `auth.log`.
2. Sebelum **setiap fase** (benign, T1110, T1059, T1046), flush state frequency:
   ```bash
   # di MANAGER:
   sudo systemctl restart wazuh-manager && sleep 60 && date >> ~/fase_log.txt
   ```
3. Urutan fase: **benign dulu** → restart → T1110 → restart → T1059 → restart → T1046.
4. Jalankan **semua fase dalam satu hari** (alerts.json berotasi tengah malam; kalau terpaksa lintas hari, gabungkan file rotasinya saat analisis).
5. Serangan dan benign **tidak boleh berjalan bersamaan**.
6. Di akhir hari, simpan data:
   ```bash
   # di MANAGER:
   mkdir -p ~/hasil_baseline
   sudo cp /var/ossec/logs/alerts/alerts.json ~/hasil_baseline/alerts.json
   sudo chown $USER:$USER ~/hasil_baseline/alerts.json
   # di TARGET — pakai jam mulai run resmi (lihat fase_log.txt) supaya sisa
   # run uji-coba/pilot tidak ikut terekspor:
   sudo journalctl -o short-precise --since "<GANTI: YYYY-MM-DD HH:MM:SS mulai Fase 1 resmi>" | \
     grep -E "(TEST|BENIGN)-[A-Za-z0-9._-]*-iter[0-9]+-(START|END)" > ~/hasil_baseline/markers.txt
   wc -l ~/hasil_baseline/markers.txt   # harus 80
   ```
   Alternatif bila rsyslog masih menulis file: `grep -hE "(TEST|BENIGN)-[A-Za-z0-9._-]*-iter[0-9]+-(START|END)" /var/log/syslog* | sort -M` lalu **buang baris di luar run resmi berdasarkan timestamp-nya** (jangan memilih "pertama/terakhir" tanpa melihat waktu).

---

## Bagian F — Skrip pengujian v2

**F1. Benign workload v2** — file `benign_workload_v2.sh` disertakan. Salin ke target, edit IP manager bila perlu, lalu:
```bash
chmod +x benign_workload_v2.sh && ./benign_workload_v2.sh
```
Perbedaan penting vs versi lama: menambah **near-miss autentikasi** (user SAH salah password 2× lalu berhasil — pemicu FP kategori ambiguitas), interval antar iterasi 35 detik agar akumulasi failed login tetap **di bawah** ambang `frequency` rule 5712/40112 (kategori FP tetap terpisah). Jangan menaikkan jumlah gagal per iterasi tanpa menghitung ulang.

**F2. T1110** — skrip hydra Anda masih valid, pakai apa adanya (plus marker yang sudah ada).

**F3. T1059** — sebelum loop, **buktikan dulu atomic test-nya jalan**:
```powershell
Invoke-AtomicTest T1059.004 -ShowDetails
```
> **Tanda berhasil:** muncul deskripsi test; saat eksekusi, output ART tidak ada error. Verifikasi jejak di target: `sudo grep -c "type=EXECVE" /var/log/audit/audit.log` — angkanya harus bertambah selama iterasi. Kalau ada alert muncul: itu hasil sah. Kalau tidak ada alert sama sekali di fase ini: **catat sebagai temuan baseline** (ruleset default memang belum membunyikan eksekusi generik) — custom rules untuk T1059 kita buat di fase tuning.

**F4. T1046 — perbaiki pemanggilan ART.** Perintah lama Anda `Invoke-AtomicTest T1046-12` kemungkinan besar **tidak pernah mengeksekusi apa pun** (folder teknik `T1046-12` tidak ada; T1046 tidak punya sub-teknik). Perbaiki:
```powershell
Invoke-AtomicTest T1046 -ShowDetails    # lihat daftar test + nomornya
Invoke-AtomicTest T1046 -TestNumbers <GANTI: nomor test port scan nmap>
```
Target scan = **IP host-only target sendiri** (bukan IP manager!) agar paket terlihat di chain INPUT target. Fallback sah bila ART bermasalah: `sudo nmap -sT -p1-1024 <IP target>` — dokumentasikan di jurnal bahwa Anda memakai fallback manual.

---

## Bagian G — Eksekusi baseline resmi (ruleset default murni)

**G0.** Sebelum eksekusi resmi, **nonaktifkan** rule custom uji tadi supaya baseline benar-benar default:
```bash
# di MANAGER:
sudo mv /var/ossec/etc/rules/local_rules.xml /var/ossec/etc/rules/local_rules.xml.disabled
sudo systemctl restart wazuh-manager
```
Kunci versi (catat di jurnal — klaim replikasi Anda bergantung pada ini):
```bash
sudo /var/ossec/bin/wazuh-control info
sudo md5sum /var/ossec/ruleset/rules/*.xml | md5sum
```

**G1.** Checklist per fase (ulangi 4×):

| Fase | Sebelum | Jalankan | Verifikasi cepat |
|---|---|---|---|
| Benign | restart manager (Bagian E) | `./benign_workload_v2.sh` | `grep -c "BENIGN-iter" /var/log/syslog` ≥ 20 |
| T1110 | restart manager | skrip hydra | `grep -c "Failed password" /var/log/auth.log` bertambah puluhan |
| T1059 | restart manager | loop pwsh ART | `grep -c "type=EXECVE" /var/log/audit/audit.log` bertambah |
| T1046 | restart manager | ART T1046 / nmap | `grep -c "IPT-SCAN-IN" /var/log/kern.log` > 500 |

**G2.** Akhir hari: simpan `alerts.json` + `markers.txt` (langkah 6 Bagian E).

---

## Bagian H — Analisis

**H0.** Dapatkan alatnya ke VM: unduh `analyze_wazuh_eval.py` dari sini ke laptop Anda, lalu salin ke manager (mis. via `scp` / shared folder), atau buat file baru `nano analyze_wazuh_eval.py` dan tempel isinya.

**H1.** Jalankan:
```bash
# WAJIB --since = waktu mulai Fase 1 resmi, supaya sisa alert/marker pilot
# dan uji-coba pra-G0 tidak ikut dihitung (terlihat di baris
# "Alert pra/post-eksperimen"):
python3 analyze_wazuh_eval.py --alerts alerts.json --markers markers.txt \
  --year 2026 --since "2026-11-24 09:00" --outdir hasil_default --strict-mitre
```

**H2.** Aturan interpretasi (tulis di metodologi):
- `Alert tak teratribusi` **harus 0**. Kalau bukan nol, data belum boleh dipakai: cek jam (Bagian B), kelengkapan marker (80), dan baris `TAK TERATRIBUSI` di `classification_audit.csv`.
- `TP-EVIDENCE` di audit CSV = bukti klasifikasi — lampirkan di skripsi sebagai jejak audit.
- `--strict-mitre` = TP hanya dihitung kalau alert bermapping MITRE sesuai teknik skenario. Laporkan hasil strict; kalau non-strict beda, jelaskan kenapa.
- Excel hanya untuk menyusun tabel laporan **dari** `summary.txt` — bukan untuk klasifikasi manual lagi.

**H3.** Fase tuning dilakukan SETELAH angka default final terkunci. Saat itu `local_rules.xml.disabled` diaktifkan kembali + rule/rule-chain tambahan kita tulis bersama.

---

## Troubleshooting cepat

| Gejala | Penyebab paling mungkin | Obat |
|---|---|---|
| Alert tak teratribusi > 0 | jam VM tidak sinkron; marker kurang; ada alert di luar fase | Bagian B; `wc -l` markers = 80; periksa audit CSV |
| Rule 100211 tidak menyala | `frequency` terlalu tinggi; prefix tidak match; iptables ke-throttle | turunkan frequency → cek `IPT-SCAN-IN` di kern.log → naikkan `--limit` |
| T1059 tanpa alert tapi EXECVE bertambah | perilaku sah ruleset default | catat sebagai temuan baseline |
| Marker ada tapi window salah | syslog.1 (rotasi) tidak ikut digrep | pakai `grep -h ... /var/log/syslog*` |
| `Invoke-AtomicTest T1046-12` error diam | nama teknik invalid | `-TestNumbers` (Bagian F4) |
