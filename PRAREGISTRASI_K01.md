# PRAREGISTRASI_K01.md — Pra-registrasi Verifikasi K-01

**Versi:** 3 (1 Desember 2026) — amendemen pra-data. v2 = commit `e7f2063` (1 Des 2026 12:17:52 +0800); **v3 = commit `26200a8`** (1 Des 2026 15:15:55 +0800), yaitu koreksi galat epoch R-K01-01 dan perbaikan header; **bukan** desain baru. Keluaran K-01 pertama bertanda waktu `15:28:50`, jadi v3 **mendahului** data. *(Koreksi redaksi 1 Des 2026: versi sebelumnya keliru menulis "belum di-commit"; lihat `catatan/review_2026-12-01_k01_data.md` §2.)*
**Pemilik dokumen:** Pembimbing. **Pengambil keputusan:** Peneliti. **Masukan:** Reviewer (via Peneliti).
**Rujukan:** `LEDGER.md` (K-01), `PROJECT_CANON.md` Bagian 4 dan 6, `skrip/verifikasi_k01_audit.sh` (beku, `B91A5175…D415B1`), `skrip/tambalan_k01_audit.sh` (`5E33FCE4…10909B`).

> **Dokumen ini bukan bukti.** Bukti hanya keluaran mentah di `bukti/`. Dokumen ini mencatat **apa yang ditetapkan lebih dulu**, supaya tidak ada ambang atau batas yang ditentukan setelah melihat hasil.

---

## 0. Aturan dokumen

1. Ditulis dan di-*commit* **sebelum** eksekusi verifikasi. Waktu commit adalah bukti bahwa isi ini mendahului data.
2. Setelah keluaran K-01 terlihat, Bagian 1–9 **tidak boleh diubah**. Perubahan hanya lewat **Amendemen** bernomor di Bagian 10, dengan alasan dan tanggal; ketentuan lama dicatat sebagai "digantikan", bukan dihapus.
3. Setiap pernyataan wajib berstatus: `KETERANGAN PENELITI`, `BUKTI-KONTEMPORER` (screenshot/artefak manusia), `VERIFIED-BUKTI` (keluaran mentah berjalur `bukti/...`), atau `[VERIFIKASI]` (dugaan + cara mengecek).
4. Tidak ada hipotesis yang boleh ditulis sebagai fakta di dokumen mana pun — termasuk draf Bab III/IV — sampai itemnya `CLOSED` di `LEDGER.md`.
5. **Cakupan yang diketahui terbatas (keputusan Peneliti, A-5).** Pra-registrasi ini dijalankan dengan cacat yang **sudah diketahui** (R-K01-03/05/06/08: P1 dan P4 belum punya blok ukur, A-2 tidak diimplementasikan di skrip, tabel keputusan belum ada). Karena itu keluaran K-01 **hanya sah** untuk pertanyaan *"apakah ada record di jendela 16:20:31–23:34 dan di jendela run"*, **bukan** untuk menilai P1/P2/P4 sebagaimana dirumuskan. Bila hasilnya dipakai untuk mengusulkan `CLOSED`, kalimat pembatas ini wajib dikutip di Bab IV.

---

## 1. Asal angka batas celah — **titik pengamatan, bukan saat transisi**

| Batas | Nilai | Asal angka | Status bukti |
|---|---|---|---|
| Awal celah (`b`) | **2026-11-26 16:20:31** (epoch `1795681231`) | record **terakhir semua tipe** yang teramati Peneliti pada malam 26 Nov; `type=AVC`, `serial=20227` | `KETERANGAN PENELITI` + didukung `BUKTI-KONTEMPORER` Bagian 2 |
| Akhir celah (`c`) | **2026-11-26 23:34** | waktu **prompt** saat `augenrules --load` dijalankan (terlihat pada screenshot, Bagian 2) | `BUKTI-KONTEMPORER` |

### 1.1 Yang harus dibaca dari tabel ini

- Kedua angka adalah **titik pengamatan** (*observation points*), **bukan** saat transisi. Transisi sebenarnya bisa terjadi **sebelum** 16:20:31 atau **sesudah** 23:34.
- Karena itu kalimat yang sah adalah: *"tidak ada record pada **rentang pengamatan** 16:20:31–23:34"*. Kalimat *"audit mati tepat pukul 16:20:31"* **tidak** didukung data.
- Arah galatnya **konservatif**: bila transisi sebenarnya lebih awal, celah sebenarnya lebih panjang daripada yang diklaim — klaim "nol record" makin kuat, bukan makin lemah.
- Bila verifikasi menemukan record **di antara** 16:20:31 dan 23:34, yang salah adalah **batas pengamatan ini**, bukan hanya kesimpulannya. Koreksi batas wajib dicatat sebagai amendemen, bukan disesuaikan diam-diam.

### 1.2 Verifikasi aritmetika (dikoreksi di v3; menggantikan teks v2)

Basis tunggal: **`1795681231` = 2026-11-26 16:20:31 (+08)**, diberikan Peneliti dan dipakai konsisten.

| Turunan | Perhitungan | Nilai |
|---|---|---|
| 16:20:32 (`b+1`) | `1795681231 + 1` | **`1795681232`** |
| 23:33:59 | `1795681231 + (7 j 13 m 28 s = 26.008 dtk)` | **`1795707239`** |
| 23:34:00 | `1795707239 + 1` | **`1795707240`** |
| 23:44:00 (ambang P3) | `1795707240 + 600` | **`1795707840`** |

**Koreksi R-K01-01 (v2 salah):** v2 menulis batas atas P2 = `1795736039` = `1795681231 + 54.808 dtk` = **27 Nov 07:33:59 lokal** → meleset **tepat 28.800 dtk (8 jam)**. Penyebab: batas bawah dan batas atas v2 dihitung dari **dua basis berbeda** (satu invokasi `date -d` berjalan dengan TZ=UTC), dan selisih galat itu keliru dibaca sebagai bukti konsistensi. Nilai yang benar: **`1795707239`**.

**Gerbang pengaman saat eksekusi (tanpa skrip baru; perintah read-only):** sebelum menghitung apa pun, jalankan
`date +%z` (harus `+0800`) dan `date -d '2026-11-26 16:20:31' +%s` (harus `1795681231`). Bila salah satu tidak terpenuhi → **berhenti**, jangan menghasilkan bukti.

Membuktikan **konsistensi aritmetika**, bukan keberadaan record. `type=AVC` dan `serial=20227` naik ke `VERIFIED-BUKTI` hanya bila `bukti/K-01_2026-12-01.txt` memuat record tersebut (atau ketidakadaannya dijelaskan, mis. berkas sudah terotasi).

---

## 2. Bukti kontemporer — screenshot 26 Nov 23:34–23:35

| Atribut | Nilai |
|---|---|
| Berkas | `bukti/K-01_kontemporer_26nov_2334.png` (126.234 byte) |
| sha256 | `a47e610e187d181fae0dd2b52558a9a3746fd0f574dd892f38118b2120dd47fb` |
| Sidecar | `bukti/K-01_kontemporer_26nov_2334.png.sha256` — **cocok**, diverifikasi Pembimbing 1 Des 2026 dengan `Get-FileHash` |
| Sifat | tangkapan layar terminal (**artefak manusia**), bukan keluaran mesin |
| Status | `BUKTI-KONTEMPORER` (korroborasi) — **bukan** pengganti keluaran mentah |

**Gambar asli tidak boleh diubah, dipotong, atau di-*resize*.** Transkripsi di bawah adalah pembacaan manusia atas gambar; bila berbeda dengan gambar, **gambar yang menang**.

### 2.1 Transkripsi (dari screenshot, apa adanya)

```text
targetuser ~ 23:34  sudo ls -la /etc/audit/rules.d/
total 16
drwxr-xr-x 2 root root 4096 Oct 24 22:17 .
drwxr-xr-x 4 root root 4096 Oct 24 01:51 ..
-rw-r----- 1 root root 1013 Oct 24 01:51 audit.rules
-rw-r----- 1 root root  460 Oct 24 17:33 mitre-attack.rules

targetuser ~ 23:34  sudo tail -n 10 /etc/audit/rules.d/*.rules
tail: cannot open '/etc/audit/rules.d/*.rules' for reading: No such file or directory

targetuser ~ 23:34  echo "-e 1" | sudo tee /etc/audit/rules.d/99-enable.rules
sudo augenrules --load
sudo auditctl -s | head -n 5
-e 1
No rules
enabled 0
failure 1
pid 631
rate_limit 0
backlog_limit 8192
… (blok auditctl -s berulang; lihat gambar untuk urutan lengkap) …
enabled 1
…

targetuser ~ 23:35  /bin/bash -c "echo test_audit_live"
sudo grep -B1 -A2 "key=\"T1059_bash\"" /var/log/audit/audit.log | tail -n 10
test_audit_live

targetuser ~ 23:35  sudo cat /etc/audit/rules.d/mitre-attack.rules
# Hapus aturan sebelumnya
-D
# Atur ukuran buffer
… (terpotong di tepi bawah gambar) …
```

### 2.2 Pengamatan dari gambar (status: `BUKTI-KONTEMPORER`, bukan kesimpulan)

- **O-1** `auditctl -s` sebelum aktivasi: **`enabled 0`**, **`pid 631`** — sesuai keterangan Peneliti.
- **O-2** Setelah `augenrules --load`: muncul **`enabled 1`**. Jadi aktivasi pada 23:34 **berhasil menyalakan** flag kernel.
- **O-3** `"No rules"` tercetak oleh `augenrules --load`, tetapi **dari gambar tidak dapat ditentukan berkas mana** yang memicunya. Baris pertama justru menunjukkan **dua berkas rules sudah ada sejak 24 Okt** (`audit.rules` 1013 B, `mitre-attack.rules` 460 B). Maka tafsir **"seluruh ruleset kosong" tidak didukung gambar**; tafsir yang lebih hati-hati: minimal satu berkas (paling mungkin `99-enable.rules` yang hanya berisi `-e 1`) dilaporkan "No rules".
- **O-4** `grep key="T1059_bash"` pada 23:35 **tidak menghasilkan baris**. Ini **belum** membuktikan EXECVE tidak terekam: kemungkinan yang sama kuat adalah **key yang dicari salah** (lihat Bagian 8: catatan Teknis menyebut `exec_detection`), atau record belum ter-*flush*. Status: `[VERIFIKASI]`.
- **O-5** Wildcard `*.rules` **tidak mengembang** (`tail: cannot open '…/*.rules'`) padahal berkasnya ada → pada sesi itu glob tidak aktif. Ini **membenarkan** aturan Canon Bagian 7 (`sudo bash -c '...'`) dan menjadi alasan diagnostik Bagian 6 wajib memakai `sudo bash -c`.
- **O-6** Tiga baris pertama `mitre-attack.rules` yang terlihat adalah `# Hapus aturan sebelumnya`, **`-D`**, dan `# Atur ukuran buffer`. Perintah **`-D` menghapus seluruh rule yang sudah termuat**. Karena `augenrules` menggabungkan `rules.d/*.rules` **berurutan menurut nama berkas**, `audit.rules` (a) dimuat **sebelum** `mitre-attack.rules` (m) — sehingga `-D` berpotensi **menghapus rule dari `audit.rules`** dan menyisakan hanya isi `mitre-attack.rules`. Status: `[VERIFIKASI]` — isi lengkap kedua berkas belum terlihat (gambar terpotong), dan urutan muat `augenrules` harus dibuktikan dari `augenrules --check`. **Bila benar**, ini kandidat mekanisme P-b yang paling konkret.

### 2.3 Keterbatasan bukti kontemporer (wajib dikutip bila dipakai di sidang)

1. Gambar menampilkan **jam 23:34/23:35 tanpa tanggal**; tanggal 26 Nov berasal dari **konteks**, bukan dari gambar.
2. **mtime berkas di repo (1 Des 2026 11.19) = waktu ditambahkan ke repo**, bukan waktu pengambilan. Jangan dipakai sebagai bukti kontemporer.
3. Screenshot **tidak dapat di-*parse* ulang** oleh mesin; nilainya adalah **kedekatan waktu**, bukan ketertelusuran. Kekuatan utamanya: dibuat **pada malam itu**, bukan direkonstruksi belakangan.
4. Nilai `pid 631` hanya konsisten dengan `auditctl -s`, **bukan** bukti identitas proses auditd (PID bisa didaur ulang setelah reboot).

---

## 3. Rumusan klaim — **diperlebar** (koreksi penting)

### 3.1 Klaim sempit (lama, tidak lagi dipakai sebagai klaim utama)

> "Kernel audit berstatus `enabled 0` pada 26 Nov 16:20:31–23:34."

Status: **didukung kuat** oleh Bagian 2 (O-1, O-2), tetapi **bukan** satu-satunya penjelasan atas hasil yang terukur.

### 3.2 Klaim yang dipertahankan (yang benar-benar diukur)

> **"Tidak ada record `type=EXECVE` selama jendela run T1059.004 (17:17:25–17:20:42), sehingga FN 10/10 pada teknik itu tidak dapat dibaca sebagai celah cakupan ruleset."**

Ini klaim **pengukuran**, bukan klaim sebab. Yang diukur adalah ketiadaan record; penyebabnya terpisah.

### 3.3 Penyebab — semuanya `OPEN`, **bukan fakta**

| ID | Kandidat penyebab | Bukti yang mendukung | Bukti yang melemahkan |
|---|---|---|---|
| P-a | **`enabled 0`** (kernel audit mati) | `auditctl -s` = `enabled 0` sebelum aktivasi (O-1); `enabled 1` sesudahnya (O-2) | `enabled 0` **tidak otomatis** berarti tidak ada rule; lihat P-b |
| P-b | **Tidak ada rule `execve` termuat** (`"No rules"`, O-3) | `"No rules"` pada `augenrules --load`; `grep key="T1059_bash"` kosong (O-4) | Dua berkas rules ada sejak 24 Okt; berkas mana yang "No rules" **belum diketahui** |
| P-c | **Keduanya** (audit mati **dan** ruleset tanpa `execve`) | Gabungan O-1 s.d. O-4 | Belum ada bukti langsung isi ruleset saat 26 Nov |
| P-d | Lain (mis. rule `execve` ada tetapi key/decoder berbeda; buffer penuh; `rate_limit`) | `[VERIFIKASI]` | — |

**Aturan mutlak:** jangan menulis "penyebabnya `enabled 0`" (atau P-b/P-c/P-d) sebagai fakta di dokumen mana pun sampai ada item `CLOSED` di `LEDGER.md`. Kalimat yang sah sekarang: *"tidak ada EXECVE; penyebab masih terbuka (P-a/P-b/P-c/P-d)"*.

### 3.4 Dampak P-b bila terbukti

Bila P-b benar, maka **`enabled 1` saja tidak memulihkan telemetri** — tanpa rule `execve`, EXECVE tetap tidak akan pernah tercatat. Konsekuensinya:
- FN 10/10 tetap `TERCEMAR-TELEMETRI` (tidak ada data untuk dinilai), **apa pun** penyebabnya.
- Pemulihan telemetri untuk ronde berikutnya **wajib** memverifikasi rule `execve` termuat, bukan hanya flag `enabled` (lihat Bagian 7.3).
- Klaim "celah cakupan ruleset Wazuh" (Tautan 3/4) tetap **laten** (dibuktikan `wazuh-logtest`), tidak berubah statusnya.

---

## 4. Prediksi P1–P4 (ditetapkan sebelum eksekusi)

| ID | Predikat | Ambang / ukuran | Sumber pengukuran |
|---|---|---|---|
| **P1** | Record **terakhir** sebelum celah adalah `type=AVC`, pada `epoch 1795681231` (16:20:31), `serial 20227` | cocok **persis** (tipe + epoch + serial); tidak ada record lain dengan epoch > `1795681231` dan < `1795681232` | semua `audit.log*` (`.gz` via `zcat`) |
| **P2** | **Tidak ada record** pada `16:20:32–23:33:59` (epoch **`1795681232`–`1795707239`**), kecuali **record transisi** | jumlah record aktivitas (SYSCALL/PATH/EXECVE/CWD/PROCTITLE/AVC) pada jendela = **0** | sama |
| **P3** | **Record pertama sesudah celah** (EXECVE) muncul dalam ≤ 10 menit dari 23:34 | **≤ 600 detik** → paling lambat **2026-11-26 23:44:00** | sama |
| **P4** | **Kontrol aktivitas:** host hidup dan menerima aktivitas autentikasi selama celah | **≥ 40 baris** `"Failed password"` pada **17:05:59–17:08:25** | `auth.log` (+ `.1`, `.gz`) |

### 4.1 Definisi operasional "record transisi" (P2)

Record yang **boleh** ada di dalam celah tanpa membatalkan P2, **asalkan dilaporkan satu per satu** (tipe, epoch, isi): `CONFIG_CHANGE`, `DAEMON_START`, `DAEMON_END`, `DAEMON_CONFIG`, `USER_CMD`, `USER_START`, `USER_END`, `LOGIN`, `SERVICE_START`, `SERVICE_STOP`. Semua tipe lain (khususnya `SYSCALL`, `PATH`, `EXECVE`, `CWD`, `PROCTITLE`, `AVC`) **membatalkan** P2 dan wajib dilaporkan.

### 4.2 Aturan evaluasi P3

- `LULUS` bila delta `(EXECVE pertama > 23:34:00) − 23:34:00` **≤ 600 detik**.
- `GAGAL` bila delta **> 600 detik**.
- **`TIDAK DAPAT DINILAI`** bila tidak ada EXECVE setelah 23:34:00 sama sekali. Ini **bukan** LULUS dan **bukan** GAGAL.
- **Syarat evaluabilitas (Amendemen A-2):** P3 hanya bermakna bila ruleset yang aktif **memuat rule `-S execve`**. Bila `auditctl -l` (saat verifikasi) dan isi `/etc/audit/rules.d/*` menunjukkan **tidak ada** rule `execve`, maka absennya EXECVE dijelaskan oleh P-b, bukan oleh kegagalan pemulihan → hasilnya **`TIDAK DAPAT DINILAI`**, bukan `GAGAL`.
- P3 menguji **pemulihan telemetri**, bukan kinerja deteksi. P3 `LULUS` **tidak** berarti T1059.004 terdeteksi pada run 26 Nov.

### 4.3 Aturan evaluasi P4

- P4 adalah **kontrol positif liveness**: bila ≥ 40 baris `"Failed password"` ada di jendela itu, host **jelas hidup dan aktif** saat audit tidak mencatat apa pun. Ini memperkuat tafsir "audit mati", bukan "host mati".
- P4 **tidak** membuktikan status audit. `auth.log` ditulis PAM/sshd, tidak bergantung pada kernel audit.
- Bila `auth.log` sudah terotasi, hitung dari `.1`/`.gz`; bila tetap < 40, hasilnya **`TIDAK DAPAT DINILAI`** (bukan GAGAL), dan sebutkan berkas mana yang diperiksa.

### 4.4 Larangan

P1–P4 **tidak boleh** diubah setelah data dilihat. Bila saat eksekusi ternyata ada predikat yang tidak dapat diukur, tulis "tidak dapat dinilai" beserta alasannya — jangan diganti predikat lain.

---

## 5. Hipotesis penyebab — semua `OPEN`

| ID | Hipotesis | Status | Bukti pembeda |
|---|---|---|---|
| H-A | VM **reboot**; auditd tidak start ulang atau rules tidak dimuat | `OPEN` | `journalctl --list-boots`, `uptime -s`, `last -x reboot shutdown`, `DAEMON_START`/`DAEMON_END` |
| H-B | auditd **di-restart/dihentikan** | `OPEN` | jejak `systemctl` di `auth.log`, `DAEMON_*` |
| H-C | **`auditctl -e 0`** dijalankan | `OPEN` | `CONFIG_CHANGE` dengan `audit_enabled=0`, jejak `COMMAND=…auditctl -e` di `auth.log` |
| H-D | ruleset **tidak pernah memuat rule `execve`** (bukan soal `enabled`) | `OPEN` | isi `/etc/audit/rules.d/*` + `/etc/audit/audit.rules`, `auditctl -l`, `augenrules --check` |
| H-E | `audit=0` pada kernel command line | `OPEN` | `cat /proc/cmdline` |
| H-F | **`-D` di `mitre-attack.rules` menghapus rule `execve`** yang dimuat lebih dulu dari `audit.rules` (lihat O-6) | `OPEN` | isi lengkap kedua berkas + `augenrules --check` + `auditctl -l` |

**Aturan mutlak:** kelima hipotesis **tidak boleh** ditulis sebagai penyebab sampai ada item `CLOSED` di `LEDGER.md`. Kemungkinan bahwa hipotesis **tidak dapat dibedakan** dengan bukti yang tersisa juga sah dan harus dilaporkan apa adanya.

---

## 6. Diagnostik penyebab — dijalankan **setelah** commit dokumen ini

Tujuan: memisahkan P-a/P-b/P-c/P-d dan H-A…H-E. Semua perintah **read-only** terhadap audit; tidak ada `auditctl -e`, `augenrules --load`, atau restart layanan.

```bash
# 1) apakah audit dimatikan lewat kernel command line
cat /proc/cmdline

# 2) status layanan (proses) — BUKAN status kernel audit
systemctl status auditd --no-pager -l

# 3) riwayat boot + log auditd
journalctl --list-boots
journalctl -u auditd -b --no-pager | tail -n 80      # boot SEKARANG (lihat catatan)

# 4) konsistensi ruleset
sudo augenrules --check

# 5) isi SELURUH rules (wildcard WAJIB di dalam bash -c; lihat O-5)
sudo bash -c 'ls -la /etc/audit/rules.d/ /etc/audit/audit.rules;
for f in /etc/audit/rules.d/*.rules /etc/audit/audit.rules; do
  [ -f "$f" ] || continue; echo "===== $f"; cat "$f";
done'

# 6) rule yang benar-benar termuat + status kernel
sudo auditctl -l
sudo auditctl -s
```

Catatan penting (temuan Pembimbing, sebelum eksekusi):

- **`journalctl -b` hanya mencakup boot sekarang.** Untuk 26 Nov, cari indeks boot-nya lewat `--list-boots` lalu pakai `-b <indeks>`. Bila journald tidak persisten, entri 26 Nov memang tidak ada — itu **netral**, bukan bantahan.
- **`systemctl status auditd` hanya membuktikan proses hidup**, bukan bahwa kernel audit `enabled 1` dan bukan bahwa rule `execve` termuat. Tiga hal berbeda; jangan disatukan.
- **`cat /proc/cmdline`** hanya berlaku untuk boot sekarang; bila VM sudah reboot sejak 26 Nov, hasil ini **tidak** menggambarkan cmdline saat itu → status `[VERIFIKASI]`.
- Perintah di atas menghasilkan EXECVE bertanggal **hari ini**, tidak memengaruhi jendela 26 Nov.

**Tidak ada skrip diagnostik terpisah** (keputusan Peneliti, A-5): blok perintah **read-only** di atas dijalankan apa adanya dan keluarannya ditambahkan ke berkas bukti yang sama. Semua perintah hanya **membaca**; tidak ada `auditctl -e`, `augenrules --load`, atau restart layanan.

---

## 7. Jam VM melenceng dan audit mati: keduanya pasca VM dinyalakan kembali

### 7.1 Yang tercatat

- **Jam melenceng:** `PROJECT_CANON.md` Bagian 3 — 90 dari 184 alert pra/post karena **jam manager belum sinkron**. Status: fakta terkunci.
- **Keterangan Peneliti:** jam VM melenceng **dan** audit mati **sama-sama** terjadi setelah VM dinyalakan kembali. Status: `KETERANGAN PENELITI` — **bukan** bukti kausal.

### 7.2 Peringatan interpretasi

Dua peristiwa yang muncul bersamaan **bukan** bukti sebab-akibat. Kesamaan waktu menaikkan prioritas pemeriksaan H-A, bukan menetapkan penyebab. Jangan menulis "reboot menyebabkan audit mati" sebelum H-A `CLOSED`.

### 7.3 Pre-flight skrip v3 — **gagal keras**, tiga syarat (bukan satu)

Setiap ronde yang mengikuti reboot/daur ulang VM **wajib** lulus ketiganya, dan **berhenti** (bukan memberi peringatan lalu lanjut) bila ada yang gagal:

| # | Syarat | Perintah | Gagal bila |
|---|---|---|---|
| 1 | **Jam sinkron** | bandingkan waktu manager ↔ target | selisih **≥ 2 detik** |
| 2 | **Kernel audit AKTIF** | `auditctl -s` | `enabled` **≠ 1** (`0` mati; `2` immutable — perlakukan khusus) |
| 3 | **Rule `execve` TERMUAT** | `auditctl -l` | **tidak ada** baris yang memuat `-S execve` (atau `-a always,exit … -S execve`) |
| 4 | **Uji asap EXECVE** | jalankan penanda (`sh -c 'id'` / `sh -c 'echo smoke_…'`), tunggu beberapa detik, cari record `type=EXECVE` baru | **tidak ada** record EXECVE baru dalam batas waktu |

**`enabled 1` saja tidak cukup** — inilah koreksi utama terhadap desain sebelumnya, dan alasan syarat 3 & 4 ditambahkan. Uji asap harus mencari **record EXECVE**, bukan sekadar "ada baris baru di audit.log".

**Akar masalah:** guard lama hanya memeriksa `systemctl is-active auditd` (proses hidup), bukan flag kernel, bukan isi ruleset, dan tidak menjadikan selisih EXECVE sebagai syarat gagal. Perbaikan ini masuk roadmap v3 (`PROJECT_CANON.md` Bagian 6 langkah 1); karena menyentuh Canon, **butuh konfirmasi Peneliti**.

---

## 8. Key rule: `exec_detection` vs `T1059_bash` — `OPEN`

| Sumber | Key yang disebut |
|---|---|
| Catatan Teknis (desain rule kustom) | `exec_detection` |
| Uji Peneliti (screenshot 23:35) | `T1059_bash` (grep `key="T1059_bash"`) |

**Status:** `OPEN` — belum ada bukti key sebenarnya. **Resolusi:** `sudo auditctl -l` dan isi seluruh `rules.d/*` (Bagian 6, langkah 5–6). Jangan menebak.

**Mengapa ini penting:**
1. Key adalah **field yang dipakai decoder/rule Wazuh** (`match`/`field`); key yang berbeda menghasilkan pencocokan berbeda.
2. Bila key sebenarnya `exec_detection`, maka **O-4** (grep `T1059_bash` kosong) **tidak** membuktikan apa pun tentang ada/tidaknya EXECVE — ia hanya membuktikan key-nya tidak cocok. Ini **alternatif penjelasan** yang harus dipertimbangkan sebelum menyimpulkan P-b.
3. Efek pada P3: bila key salah, uji asap v3 yang memakai key salah akan **selalu gagal** meski telemetri sehat → kriteria 4 Bagian 7.3 harus mencari `type=EXECVE` **tanpa** bergantung pada key, atau memakai key yang sudah diverifikasi.

---

## 9. Kriteria keputusan dan kondisi berhenti

- Kriteria naik/tetap/bantah: paket K-01 (kriteria 1–6) **plus** P1–P4 di Bagian 4.
- **Kondisi berhenti:** bila `E(00:00–16:20:31) = 0` (tidak ada record 26 Nov sama sekali pada berkas tersisa), **berhenti dan lapor ke Peneliti**. `gap = 0` tanpa record di sisi mana pun **tidak bermakna**.
- **K-01 tidak naik status** tanpa dua jalur: (i) keluaran mentah di `bukti/`, (ii) usulan penutupan di `catatan/review_*.md`. Baru setelah itu Pembimbing menulis `CLOSED` di `LEDGER.md`.
- Angka otoritatif untuk klaim celah: `skrip/tambalan_k01_audit.sh` (partisi jendela saling lepas), **bukan** `cnt()` di skrip v1 (batas inklusif di kedua sisi; galat terukur 2 record pada fixture dengan 2 record batas).
- **Baris matriks T1059.004 tetap `TERCEMAR-TELEMETRI`** terlepas dari hasil K-01; keputusan pemulihan ada di K-02 (opsi A/B).

---

## 10. Riwayat amendemen

| # | Tanggal | Perubahan | Alasan | Oleh |
|---|---|---|---|---|
| — | 1 Des 2026 | Versi awal (Bagian 1, 3, 4, 5) | Permintaan Peneliti sebelum commit | Pembimbing |
| A-1 | 1 Des 2026 | **Menggantikan** placeholder P1/P2/P4: predikat diisi sesuai masukan Reviewer (Bagian 4) | Reviewer via Peneliti memberikan definisi P1–P4 yang sebelumnya tidak ada di repo | Pembimbing |
| A-2 | 1 Des 2026 | **Ditambahkan** syarat evaluabilitas P3 (Bagian 4.2): `TIDAK DAPAT DINILAI` bila tidak ada rule `-S execve` | Tanpa syarat ini, `GAGAL` akan salah tafsir: absennya EXECVE bisa disebabkan ruleset tanpa rule `execve` (P-b) atau terhapus `-D` (O-6/H-F), bukan kegagalan pemulihan | Pembimbing; **DISETUJUI Peneliti 1 Des 2026, sebelum eksekusi** |
| A-3 | 1 Des 2026 | **Ditambahkan** Bagian 2 (bukti kontemporer) termasuk O-6 (`-D` di `mitre-attack.rules`), Bagian 8 (key `exec_detection` vs `T1059_bash`), hipotesis H-D/H-E/**H-F**, syarat pre-flight 3 & 4 | Masukan Reviewer + temuan Pembimbing dari pembacaan langsung screenshot | Pembimbing |
| **A-4** | 1 Des 2026 | **Koreksi R-K01-01:** batas atas P2 `1795736039` → **`1795707239`**; §1.2 diganti dengan penurunan dari basis tunggal + gerbang TZ; header v3 diperbaiki | Galat pasti 8 jam (`1795736039` = 27 Nov 07:33:59); galat itu sebelumnya salah dibaca sebagai bukti konsistensi | Pembimbing |
| **A-5** | 1 Des 2026 | **Ditarik:** draf amendemen A-5…A-9 (tabel keputusan, tabel kebenaran A-2, gerbang provenance, H-G clock step, blok ukur P1/P4, dll.) **tidak diterapkan** atas keputusan Peneliti | Peneliti memutuskan: hentikan penambahan desain; tunduk pada data. Draf lengkap tidak disimpan sebagai berkas terpisah; temuannya tetap terbaca di `catatan/review_2026-12-01_preregistrasi_K01.md` | Peneliti |
| **A-6** | 3 Des 2026 | **Koreksi PASCA-DATA atas titik mati:** P1 dan P2 dinyatakan **tidak menguji titik mati**; titik mati sebenarnya `1795643913.124` (26 Nov **05:58:33**), `serial 20223`, `CONFIG_CHANGE op=set audit_enabled=0 old=1`. Teks P1/P2 **tidak dihapus**; koreksi ditambahkan di §11 | Bukti mentah `bukti/K-01_pengamatan2b_2026-12-03.txt:130` + `bukti/K-01_journal_26nov_0558_2026-12-03.txt` + uji terkontrol `bukti/K-01_uji_restart_journald_2026-12-03.txt`. **Bukan** bagian pra-registrasi | Peneliti (data) + Pembimbing (dokumen) |

**Catatan amendemen:** semua amendemen A-1…A-3 ditulis **sebelum** commit dan **sebelum** keluaran K-01 ada. Bila dokumen ini di-*commit* setelah verifikasi dijalankan, seluruh pra-registrasi kehilangan nilainya dan harus dinyatakan demikian.

---

## 11. Koreksi pasca-data (3 Desember 2026) — **BUKAN pra-registrasi**

**Status:** ditambahkan **setelah** data 1 Des dan **setelah** pengamatan 3 Des. Tidak boleh dipakai untuk mengklaim bahwa pra-registrasi "sudah memperkirakan" hal ini.

### 11.1 Fakta baru (dari bukti mentah, bukan kesimpulan)

| Fakta | Bukti |
|---|---|
| `CONFIG_CHANGE op=set audit_enabled=0 old=1` pada `1795643913.124` = **26 Nov 05:58:33**, `serial 20223` | `bukti/K-01_pengamatan2b_2026-12-03.txt:130` |
| **Bertepatan** pada detik yang sama (bukan "pemicu"; lihat §11.5): `systemd-journald` **SIGABRT** (watchdog) lalu restart (`pid 19437`) | `bukti/K-01_journal_26nov_0558_2026-12-03.txt:1-27` |
| Uji terkontrol 3 Des 19:23: `restart journald` → `audit_enabled=0 old=1`, `serial 2497` | `bukti/K-01_uji_restart_journald_2026-12-03.txt:1-10` |
| Kejadian ketiga (3 Des 05:29:46, `serial 2364`) dengan tanda tangan sama | `bukti/K-01_pengamatan2b_2026-12-03.txt:59` |
| Tidak ada boot di dalam jeda | `bukti/K-01_2026-12-01.txt:163-194` |
| **Tidak ada** record `audit_enabled=1 old=0` pada 26 Nov; daftar `CONFIG_CHANGE` melompat dari `20223` (05:58:33) ke `serial 27` (29 Nov, `old=1`) | `bukti/K-01_pengamatan2b_2026-12-03.txt:130-146` |
| Tiga kejadian bertanda tangan sama, tetapi **hanya 1 uji bersih** (19:23); dua lainnya terjadi saat *freeze*/soft lockup. Prediksi uji ditulis di berkas yang sama dengan hasilnya (*self-attested*) | `bukti/K-01_pengamatan2b_2026-12-03.txt:59,63`; `bukti/K-01_uji_restart_journald_2026-12-03.txt:1-10` |

### 11.2 Koreksi terhadap P1 dan P2 — **teks asli tidak dihapus**

- **P1** memprediksi record terakhir sebelum celah = AVC `1795681231` serial `20227`. Record itu **ada** (`bukti/K-01_tambahan_2026-12-01.txt`), tetapi **bukan batas celah**. Batas sebenarnya `serial 20223` pada 05:58:33. Karena itu **P1 harus dibaca `TIDAK MENGUJI TITIK MATI`**, bukan `LULUS`.
- **P2** ("nol record pada 16:20:32–23:33:59") **tetap benar sebagai hasil ukur**, tetapi jendelanya **subset** dari jeda yang lebih panjang. **Batas yang terbukti:** `audit_enabled=0 old=1` tercatat 05:58:33 (`serial 20223`); nol record 16:20:32–23:33:59; record kembali teramati 23:35:07. **Ujung akhir bukan transisi flag**, melainkan titik pengamatan pertama sesudah aktivasi manual 23:34 (F-2/F-5): tulis "berakhir antara **23:34:00 dan 23:35:07**", dan durasi sebagai **rentang**, bukan angka tunggal.
- **K-01 tetap sah** untuk klaim yang sudah tertulis di `LEDGER.md` ("nol record EXECVE pada 16:20:32–23:33:59 dan pada jendela run"), karena klaim itu **subset** dari yang terukur.

### 11.3 Yang berubah untuk seluruh baseline

- **Keempat fase** (BENIGN 16:53:31–17:00:49; T1110.001 17:05:59–17:08:20; T1059.004 17:17:25–17:20:39; T1046 17:54:18–17:56:20) berada **di dalam** jeda yang dimulai 05:58:33 (batas akhir: antara 23:34:00 dan 23:35:07).
- Dari 384 alert baseline, **hanya 1** berasal dari decoder `auditd`: `rule 80730`, level 3. Waktunya **bukan** 05:25:27 — itu cap waktu **manager yang belum sinkron**; `full_log`-nya memuat `msg=audit(1795681231.802:20227)` = **16:20:31.802**, yaitu **di dalam** jeda (bukan "sebelum celah"). Tidak ada rule `807xx` lain. Kesimpulan "di bawah ambang 5, tidak dihitung" tetap benar.
- **Ini BUKAN bukti "tidak ada dampak".** Rule auditd pada ruleset default berhenti di **level 0**, jadi ketiadaan alert memang **diharapkan** dan tidak informatif. Yang tercemar adalah **telemetri mentah**, bukan daftar alert. Kalimat "tidak ada alert yang bergeser" hanya sah untuk pertanyaan *alert*, bukan untuk pertanyaan *data*.
- **Bukti positif yang terlewat:** alert BENIGN/T1110 ber-`"location":"journald"` (256 baris) — tidak ada satu pun alert ber-`location` `/var/log/auth.log`. Artinya transport journald **hidup** selama fase; yang mati adalah **audit kernel**, bukan journald. Karena itu alasan yang benar bukan "bersumber auth.log", melainkan "tidak ada alert-nya yang berasal dari decoder `auditd`".
- **T1046 tidak boleh disebut "tidak terdampak"**: tidak ada alert ber-`location` `/var/log/kern.log`, dan jalur input Wazuh untuk `IPT-SCAN-IN` belum dipastikan (**K-04 `OPEN`**). Klaim yang sah hanya "tidak ada alert T1046 dari decoder auditd".

### 11.4 Pertanyaan yang belum terjawab (jangan diisi dengan dugaan)

1. Mengapa `enabled 0` **tidak** menghentikan keempat `AVC` AppArmor itu? **Sudah dijawab "apa"-nya (3 Des 22:46, `bukti/K-01_k11b_2026-12-03.txt`):** `20224`–`20227` **semuanya** `type=AVC` `profile_replace` `snap-confine`, **tidak ada** `CONFIG_CHANGE` di antaranya; waktunya berbeda-beda — `20224` 05:58:34.360, `20225` 06:18:00.481, `20226` 09:50:04.496, `20227` 16:20:31.802. **"Mengapa" AVC lolos saat `enabled 0` belum dijawab** (mekanisme kernel). `[VERIFIKASI]`
2. Apakah `systemd-journald` memegang socket audit sehingga penutupannya mematikan auditing? **Hipotesis**, belum dibuktikan dari kode kernel maupun `auditctl -s` 26 Nov.
3. Mengapa tidak ada record `audit_enabled=1 old=0` pada 23:34, padahal flag kembali 1 dan record muncul 23:35:07?
4. Apakah kejadian 05:58:33 juga memotong **kernel log** yang dipakai T1046? Belum diuji; **K-04**.

### 11.5 Batas klaim (wajib dipakai apa adanya)

**Terbukti (ada keluaran mentah):**
1. `restart systemd-journald` pada VM ini menetapkan `audit_enabled=0` — **satu uji bersih** 3 Des 19:23, `serial 2497`; prediksi ditulis di berkas yang sama dengan hasilnya (*self-attested*, bukan berstempel waktu independen). `bukti/K-01_uji_restart_journald_2026-12-03.txt:1-10`.
2. Pada 26 Nov, restart `systemd-journald` (pid 19437) **bertepatan** dengan `CONFIG_CHANGE audit_enabled=0 old=1` pada 05:58:33 (`serial 20223`). `bukti/K-01_journal_26nov_0558_2026-12-03.txt:6-11`; `bukti/K-01_pengamatan2b_2026-12-03.txt:130`.
3. Tiga kejadian bertanda tangan identik: 26 Nov (`20223`), 3 Des 05:29:46 (`2364`), uji 3 Des (`2497`) — **bukan tiga replikasi independen**: dua terjadi saat *freeze*/soft lockup.
4. Nol record audit pada `1795681232–1795707239`; nol EXECVE pada jendela run.

**Belum terbukti — dilarang ditulis sebagai fakta:**
1. **Mengapa** journald mematikan audit. "Penyebab: journald" saja **tidak cukup** dan tidak boleh dipakai di dokumen.
2. Penyebab *freeze* 26 Nov. Uji 3 Des **tercampur pause VM oleh Peneliti** — itu fakta metode, **bukan** bukti tentang 26 Nov.
3. **Kesinambungan** `enabled 0` dari 05:58:33 sampai 23:34. Sudah dipastikan (3 Des 22:46): `20224`–`20227` **semuanya `type=AVC` AppArmor**, **tidak ada `CONFIG_CHANGE`** di antaranya, dan waktunya tersebar (**05:58:34.360; 06:18:00.481; 09:50:04.496; 16:20:31.802**) — jadi jendela 05:58:33–16:20:31 **bukan** kekosongan total. Karena itu: (a) dugaan bahwa salah satu record itu `CONFIG_CHANGE` pembalik **terbantah**; (b) penjelasan *clock step* **tidak cukup** — lompatan terukur 1085 dtk, sedangkan jarak ke `20227` 37.318 dtk. Yang belum dijawab: mengapa AVC tetap tercatat saat `enabled 0`. `[VERIFIKASI]`
4. Transisi pemulihan `0→1` pada 23:34: **tidak ada record** `audit_enabled=1 old=0`. Grep `audit_enabled` atas seluruh berkas `858272…` (26 Nov 00:21 → 29 Nov 18:20, termasuk 4.351 record sesudah 23:34) hanya menghasilkan **dua baris**: `20223` (`old=1`, 26 Nov) dan `serial 46` (**29 Nov 15:19:13**, `old=1` — bagian startup auditd, **bukan** transisi). F-2 **tetap terbuka**. Bukti tambahan dari screenshot: keempat blok `auditctl -s` mencetak `lost 0` dan `backlog 0`, jadi "record hilang karena antrean penuh" **tertutup**. Yang terbaca dari screenshot hanya **status** flag berubah 0→1; **perintah** penyebabnya tidak dapat dipastikan (`head -n 5` menghasilkan 4 blok 9 baris, `"No rules"` tak terjelaskan). Screenshot **tidak boleh** dipakai untuk menyimpulkan mekanisme.
5. Mekanisme kernel yang membuat keempat AVC itu masih tercatat setelah `enabled 0` — lihat butir 3.

**Semua pengamatan 1–3 Des 2026 adalah pasca-data** dan **bukan** bagian pra-registrasi.

### 11.6 Konsekuensi operasional

- Ronde v3 **ditunda** sampai (a) K-02 dieksekusi dan (b) mitigasi journald ditetapkan dan **sama untuk semua ronde**.
- Uji terkontrol 3 Des **mematikan audit lagi** di VM; `auditctl -e 1` dikembalikan **manual** oleh Peneliti dan `auditctl -s` teramati `enabled 1`. Ini **perubahan state** yang harus dicatat, bukan keadaan yang diasumsikan.

### 11.7 Keterbatasan metode 1 Des (diakui, bukan ditutupi)

1. **Record 05:58:33 sudah ada sejak 29 Nov.** Berkas `858272…` identik antara hash `audit.log.2` (1 Des) dan `audit.log.3` (cadangan 3 Des) — rotasi bergeser satu, isi sama. Jadi ini **bukan temuan baru**; ini bukti lama yang tidak disaring.
2. **Skrip 1 Des tidak pernah `grep CONFIG_CHANGE`/`audit_enabled`.** Ia menghitung per jendela, sehingga dapat membuktikan "nol di sini" tetapi tidak dapat menemukan **di mana** nol itu dimulai. Skrip v3 wajib memuat (i) histogram record per jam, (ii) `grep audit_enabled` atas seluruh berkas.
3. **Baris mentah `type=EXECVE msg=audit(1795707307…)` tidak pernah ada di `bukti/`.** Angka 23:35:07 hanya muncul sebagai keluaran skrip (`bukti/K-01_2026-12-01.txt:198`). Klaim itu bergantung pada kebenaran skrip beku, yang sendiri punya satu label salah (`execve_di_gap`).
4. **Screenshot tidak memetakan perintah → keluaran** (lihat §11.5 butir 4).
5. **Dua angka jendela run:** `markers.txt` berakhir 17:20:39; skrip verifikasi memakai batas `17:20:42` (hardcode, +3 dtk). Keduanya nol; sebutkan sumbernya bila memakai 17:20:42.
