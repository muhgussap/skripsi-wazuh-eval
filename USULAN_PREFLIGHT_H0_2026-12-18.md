# USULAN_PREFLIGHT_H0_2026-12-18.md

**Status:** **USULAN DIREVISI 18 Desember 2026 — BELUM DISETUJUI, BELUM DIJALANKAN.** Tidak ada VM yang disentuh dan tidak ada perintah di bawah ini yang dijalankan. Revisi mengikuti arahan Supervisor 18 Des 2026 butir 2–4 (revisi kedua: `sudo` untuk M6 + kode keluar `diff`, kanari `sh -c ":$KANARI_ID"`, izin M7/flush hanya pada hari-H setelah M1–M6 ditempel); izin eksekusi belum ada.
**Tanggal:** 18 Desember 2026
**Amandemen bertanggal 20 Des 2026 (arahan Supervisor; GO penjadwalan H0', sebelum ronde dijadwalkan):** pada berkas ini: (1) **K1** — blok manager kini memuat contoh assignment `KANARI_ID` **tanpa kurung sudut**, cek tidak kosong (`: "${KANARI_ID:?kosong}"`) dan pola `KANARI_*` sebelum `grep -a -F -- "$KANARI_ID"` (karena `grep -F ""` cocok semua baris = lulus palsu), dan ID sama wajib tercetak di `kanari_H0_target.txt` & `kanari_H0_manager.txt` (dibandingkan sebelum marker START; pra-Fase 3 wajib ID unik BARU berbeda dari kanari Fase 2); (2) **M6** — nilai `$TS` disimpan ke `~/h0_ts_m6.txt` dan dibaca kembali di M8/pemulihan dengan cek `[ -n "$TS" ]` + keberadaan `~/ossec.conf.bak_H0_$TS`; (3) perkiraan durasi ronde di `USULAN_RONDE_H0_2026-12-18.md` §7 menjadi 2,5–3 jam. Bagian target **T1–T7** dan **§7** berkas ini **tidak diubah** (placeholder `<tgl>` di dalamnya dilaporkan, bukan disunting). Status tetap **BELUM DISETUJUI, BELUM DIJALANKAN**; izin ronde/restart hanya dari Peneliti pada hari-H.
**Sumber kewenangan:** `PROJECT_CANON.md` §4.4 amandemen bertanggal 17 Des 2026; keputusan Peneliti 18 Des 2026 (H0 = Fase 3 + BENIGN); arahan Supervisor 18 Des 2026.
**Sifat:** gate **manual** tambahan sebelum ronde H0. `skrip/ronde_v3.sh` **beku** — tidak diubah. Semua keluaran disimpan Peneliti sebagai berkas `bukti/` + sidecar `.sha256` dan diringkas di `bukti/preflight_H0_<tgl>_ringkas.tsv`.
**Rujukan:** `PRAREGISTRASI_H0_2026-12-18.md` (skor subset + urutan fase), `USULAN_RONDE_H0_2026-12-18.md` (paket perintah ronde).

---

## 0. Prinsip

1. **Gagal-keras:** setiap gate wajib lulus. Bila satu gate gagal/tidak bisa dibuktikan, ronde H0 **tidak boleh dimulai**; kejadian dicatat sebagai deviasi, bukan diteruskan. Jangan mengakali gate dengan menonaktifkan pemeriksaan.
2. **Tanpa pelanggaran Canon §7.8:** tidak ada `apt`/`snap` upgrade, tidak ada `restart`/`reload` `systemd-journald` atau `auditd`, tidak ada reboot/shutdown/pause.
3. **Urutan keseluruhan:** Manager M1–M5 → M6 (edit `ossec.conf` saja) → **M7 (hanya setelah izin tertulis Peneliti, setelah tinjauan Supervisor, pada hari pelaksanaan)** → M8–M11 → Target T1–T4, T7 → Kanari K1 → ronde (Fase 2 lalu Fase 3; lihat `USULAN_RONDE_H0_2026-12-18.md`).
4. **Keputusan Peneliti 18 Des 2026:** H0 = **hanya Fase 3 (T1059.004) + BENIGN**, sama dengan H1; **urutan: Fase 2 (BENIGN) lalu Fase 3**; skor subset dan urutan ditulis **sebelum** H0 di `PRAREGISTRASI_H0_2026-12-18.md`. T1110.001 dan T1046 **tidak dijalankan** pada H0/H1 (`TIDAK DIUKUR`, bukan 0).
5. **Restart manager M7 hanya setelah izin tertulis Peneliti (setelah tinjauan Supervisor) pada hari-H, diberikan setelah hasil M1–M6 ditempelkan** (belum diberikan sekarang). Tanpa izin itu: berhenti sebelum M7; jangan menjalankannya. Restart manager untuk *flush state* sebelum Fase 3 (bila disetujui; lihat paket ronde) mengikuti mekanisme izin yang sama.

---

## 1. Gate manager (sebelum `logall_json`)

| # | Perintah (oleh Peneliti, user `wazuhadmin`) | Kriteria lulus | Bukti |
|---|---|---|---|
| M1 | `date -Is; df -h / /var/ossec; df -B1 --output=avail /var/ossec` | **Ambang ditetapkan sebelum melihat hasil:** baris angka terakhir (byte) yang memuat `/var/ossec` **≥ 2 GiB (`2147483648` byte)** → LULUS; `<` → FAIL/berhenti. Angka dicatat apa adanya. | `bukti/preflight_H0_<tgl>_manager.txt` (+ `.sha256`) |
| M2 | `sudo sha256sum /var/ossec/etc/ossec.conf` | Hash **harus sama dengan** `b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36` (acuan 13 Des). **Beda → STOP** (jangan lanjut M3/M6, jangan ronde). | sama |
| M3 | `sudo bash -c 'sha256sum /var/ossec/ruleset/rules/*.xml'` | Daftar hash ruleset default pra-ronde tercatat dan disimpan; daftar tidak kosong. Ini bukti pra-ronde yang belum ada di K-02a (hash sebelumnya post-hoc); status item tidak berubah. | `bukti/preflight_H0_<tgl>_ruleset.txt` + `.sha256` |
| M4 | `sudo bash -c 'ls -la /var/ossec/etc/rules/; if [ -e /var/ossec/etc/rules/local_rules.xml ]; then echo local_rules_ADA; else echo local_rules_TIDAK_ADA; fi'` | Harus `local_rules_TIDAK_ADA`; bila ada `.disabled`, nama + hash dicatat (informasi). Bila `local_rules_ADA` → FAIL/berhenti. | `bukti/preflight_H0_<tgl>_ruleset.txt` |
| M5 | `sudo /var/ossec/bin/wazuh-analysisd -t` | Kode keluar 0 (konfigurasi valid). | `bukti/preflight_H0_<tgl>_manager.txt` |

---

## 2. Aktivasi `logall_json` (sekali untuk H0+H1)

**M6 — perintah persis (BELUM DIJALANKAN).** `ossec.conf` milik `root:wazuh` mode 640 → **semua** `grep`/`diff` memakai `sudo`; kode keluar `diff` dicatat (bukan `|| true`).

```bash
TS=$(date +%Y%m%dT%H%M%S)
printf '%s\n' "$TS" > ~/h0_ts_m6.txt && echo "TS_M6=$TS (tersimpan di ~/h0_ts_m6.txt)"
sudo cp -a /var/ossec/etc/ossec.conf /home/wazuhadmin/ossec.conf.bak_H0_$TS
sudo sha256sum /var/ossec/etc/ossec.conf /home/wazuhadmin/ossec.conf.bak_H0_$TS
sudo grep -n 'logall_json' /var/ossec/etc/ossec.conf
sudo cp -a /var/ossec/etc/ossec.conf /tmp/ossec.conf.H0.sebelum
sudo sed -i 's#<logall_json>no</logall_json>#<logall_json>yes</logall_json>#' /var/ossec/etc/ossec.conf
sudo diff -u /tmp/ossec.conf.H0.sebelum /var/ossec/etc/ossec.conf; RC_DIFF=$?; echo "RC_DIFF=$RC_DIFF"
sudo /var/ossec/bin/wazuh-analysisd -t; RC_ANALYSISD=$?; echo "RC_ANALYSISD=$RC_ANALYSISD"
sudo sha256sum /var/ossec/etc/ossec.conf
```

**Kriteria M6 (semua wajib):**

1. Berkas cadangan `/home/wazuhadmin/ossec.conf.bak_H0_$TS` ada; hash cadangan = hash M2; nilai `$TS` tersimpan di `~/h0_ts_m6.txt` (dibaca kembali di M8 dan blok pemulihan dengan `[ -n "$TS" ]` + cek keberadaan berkas cadangan).
2. `sudo grep -n 'logall_json'` menunjukkan **tepat 1 baris**, dan baris itu `<logall_json>no</logall_json>`. Bila tidak → STOP sebelum mengedit.
3. `sudo diff -u` dengan **`RC_DIFF` harus `1`** (1 = ada beda; `0` = tidak ada perubahan → `sed` gagal → STOP; `2` = galat diff → STOP). Isi diff hanya **tepat satu baris berubah** (satu baris `-` dan satu baris `+` untuk baris yang sama: `no` → `yes`), tanpa hunk lain. Bila tidak → pulihkan dari cadangan (`sudo cp -a /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf`), lalu STOP dan lapor.
4. `sudo /var/ossec/bin/wazuh-analysisd -t` dengan **`RC_ANALYSISD=0`**. Bila gagal → pulihkan cadangan, STOP, lapor.
5. Hash `ossec.conf` sesudah edit dicatat sebagai **pembanding baru** (berbeda dari M2 hanya karena satu baris `logall_json`).

| # | Perintah | Kriteria lulus | Bukti |
|---|---|---|---|
| M7 | `sudo systemctl restart wazuh-manager` | **Hanya setelah izin tertulis Peneliti (setelah tinjauan Supervisor) pada hari-H, setelah hasil M1–M6 ditempelkan** (belum diberikan sekarang); tanpa izin: STOP dan **pulihkan** (lihat di bawah). Dijalankan **sekali** sebelum H0; waktu (UTC+8) dicatat; bersama M6 dicatat sebagai **deviasi bertanggal** (perubahan konfigurasi + restart). | `bukti/preflight_H0_<tgl>_manager.txt` |
| M8 | `TS=$(cat ~/h0_ts_m6.txt 2>/dev/null); [ -n "$TS" ] && [ -f /home/wazuhadmin/ossec.conf.bak_H0_$TS ] || { echo "TS/CADANGAN HILANG — STOP"; }; sudo sha256sum /var/ossec/etc/ossec.conf; sudo diff -u /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf; echo "RC_DIFF=$?"` | Hash sesudah restart sama dengan hash hasil M6 (dan berbeda dari M2); `RC_DIFF=1` dan diff terhadap cadangan tepat satu baris. Dicatat sebagai pembanding baru. | sama |

**Bila izin M7 TIDAK diberikan setelah M6 (18 Des 2026):** pulihkan `ossec.conf` dari cadangan dan catat hash kembali ke `b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36` **sebelum menutup sesi**; tanpa M7 proses manager belum memuat perubahan (keadaan disk = keadaan berjalan) — [VERIFIKASI] setelah pemulihan.

```bash
TS=$(cat ~/h0_ts_m6.txt 2>/dev/null)
[ -n "$TS" ] && [ -f /home/wazuhadmin/ossec.conf.bak_H0_$TS ] || { echo "TS/CADANGAN HILANG — STOP (jangan menutup sesi)"; }
sudo cp -a /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf
sudo sha256sum /var/ossec/etc/ossec.conf   # harus b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36
sudo diff -u /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf; echo "RC_DIFF=$?"   # harus 0
```

- Simpan keluaran pemulihan di `bukti/preflight_H0_<tgl>_manager.txt` + sidecar `.sha256`; catat sebagai **M6 dibatalkan** (deviasi prosedural), bukan ronde.
- Bila hash hasil pemulihan **tidak** `b1ec87f4…8b36` → STOP, jangan menutup sesi, laporkan ke Supervisor.
- Sesi ditutup tanpa ronde; H0 dijadwalkan ulang.

---

## 3. Gate pasca-restart manager (sebelum ronde)

| # | Perintah | Kriteria lulus | Bukti |
|---|---|---|---|
| M9 | `systemctl is-active wazuh-manager` | `active` | `bukti/preflight_H0_<tgl>_manager.txt` |
| M10 | `sudo /var/ossec/bin/agent_control -l` | agent `001` berstatus **Active** (bukan `Disconnected`/`Never connected`) | sama |
| M11 | `pgrep -af wazuh-analysisd`; periksa `ossec.log` sejak restart untuk `ERROR`/`CRITICAL` | Proses `analysisd` berjalan; tidak ada `ERROR`/`CRITICAL` yang belum dijelaskan sejak restart | sama |

**Catatan:** M9–M11 diulang **setelah setiap restart manager** (termasuk H1 dan *flush state* sebelum Fase 3 bila disetujui). Tunggu sampai ketiganya lulus sebelum ronde; jangan mengandalkan jeda waktu saja.

---

## 4. Gate target (cek awal sesi VM target)

**Perubahan 18 Des 2026 — T5/T6 DIHAPUS.** Tidak ada bukti di repo bahwa agen target memiliki `/var/ossec/ruleset/rules` atau `/var/ossec/etc/rules`; bukti yang ada (mis. `bukti/wazuh_logtest_r2_20261212.txt`) adalah path **manager**. Dugaan Supervisor didukung; T5/T6 tidak dapat dijadikan gate. Bila diinginkan, `ls -ld` kedua path boleh dicatat sebagai **informasi**, bukan kriteria lulus/gagal.

| # | Perintah (oleh Peneliti, user `targetuser`) | Kriteria lulus | Bukti |
|---|---|---|---|
| T1 | `date -Is; sudo auditctl -s` | `enabled` = `1`; `lost` = `0`; `pid` dicatat. Skrip juga memeriksa ini gagal-keras di preflight P4. | `bukti/preflight_H0_<tgl>_target.txt` |
| T2 | `timedatectl; timedatectl timesync-status; date +%s.%N` | Keluaran dicatat (`System clock synchronized`, status NTP). **Bukan gate selisih jam.** Perbandingan `date` manual di kedua VM hanya **informasi**. Selisih jam diukur gate `jam_manager` di preflight skrip (metode M1 ssh `date +%s.%N` ke manager; wajib ≤ 2000 ms, RTT ≤ 4000 ms; gagal = ronde tidak mulai). | sama |
| T3 | `journalctl -b --no-pager -p warning`; `dmesg -T \| grep -iE 'watchdog\|soft lockup\|hard lockup\|lockup'` | Tidak ada watchdog/lockup yang belum dijelaskan; keluaran kosong/kasus dijelaskan dan dicatat | sama |
| T4 | `systemctl is-active auditd wazuh-agent` | `active` keduanya | sama |
| T7 | `df -h / /var/log /var/log/audit` | Ruang cukup; angka dicatat (ambang manual tidak ditetapkan di sini; lihat M1 untuk manager) | sama |

---

## 5. Kanari ingest (baru; setelah M11, sebelum marker START)

**Tujuan:** membuktikan rantai hulu→hilir nyata (`audit.log` → agen → manager `archives.json`) sebelum jendela ukur, di luar jendela ukur. Ini juga menutup celah bukti per-baris yang tidak dapat direkonstruksi pasca-ronde.

**K1 — di target (sebagai `targetuser` atau `sudo`; read-only setelah perintah kanari):**

```bash
T0=$(date +%s)
KANARI_ID="KANARI_H0_$(date -u +%Y%m%dT%H%M%SZ)"
date -Is
echo "$KANARI_ID"
logger -t kanari_H0 "$KANARI_ID"
sh -c ":$KANARI_ID"
echo "KANARI_ID=$KANARI_ID T0=$T0"
```

**Perubahan 18 Des 2026:** perintah shell kanari diganti `sh -c ":$KANARI_ID"` (tanpa spasi) — argumen yang memuat spasi dicatat auditd dalam bentuk heksadesimal, sehingga tidak cocok dengan `grep` string biasa. `:` adalah *builtin* shell, jadi yang terekam adalah EXECVE `sh -c ":KANARI_..."` (a3 memuat `KANARI_ID` apa adanya).

**Kriteria lulus (terlihat di manager `archives.json` dalam ≤ 60 dtk dari `T0`) — status [VERIFIKASI] sampai teramati:**

0. **ID valid & sama di kedua berkas:** `KANARI_ID` tidak kosong dan berpola `KANARI_*`, sama persis dengan yang tercetak di `bukti/kanari_H0_target.txt` dan `bukti/kanari_H0_manager.txt`; **kedua berkas dibandingkan sebelum marker START**. Untuk kanari **pra-Fase 3** wajib **ID unik BARU** yang berbeda dari ID kanari Fase 2. ID kosong/salah pola → **FAIL** (jangan pakai `grep -F ""`: cocok semua baris = lulus palsu).
1. **Satu** `grep -a -F -- "$KANARI_ID"` pada `/var/ossec/logs/archives/archives.json` memuat **kedua** jenis baris: **(a) baris logger** (`kanari_H0` + `KANARI_ID`), dan **(b) record EXECVE** hasil `sh -c ":$KANARI_ID"` (argumen memuat `:$KANARI_ID`); keduanya bertimestamp ≥ `T0`; dan
2. Ada record **SYSCALL baru dengan `key` = `exec_detection`** (epoch ≥ `T0`) yang sampai ke manager (`archives.json` memuat `exec_detection`).

Pemeriksaan yang dicatat (read-only):

```bash
# manager — satu pencarian memuat baris logger DAN record EXECVE.
# KANARI_ID diisi dari keluaran target (kanari_H0_target.txt), TANPA kurung sudut.
KANARI_ID="GANTI_ID_DARI_TARGET"
: "${KANARI_ID:?kosong}"
case "$KANARI_ID" in
  KANARI_*) ;;
  *) echo "KANARI_ID INVALID"; false ;;
esac
# Lanjut HANYA bila kedua cek di atas lulus: `grep -F ""` cocok semua baris = lulus palsu.
sudo grep -a -F -- "$KANARI_ID" /var/ossec/logs/archives/archives.json | tail -n 10
# manager — SYSCALL exec_detection dengan epoch >= T0 (periksa manual epoch pada baris)
sudo grep -a -F 'exec_detection' /var/ossec/logs/archives/archives.json | tail -n 10
# target (korroborasi; argumen kanari)
sudo grep -aF -- "$KANARI_ID" /var/log/audit/audit.log | tail -n 5
```

- Waktu target `T0` dan waktu pertama kali terlihat di manager dicatat; selisih harus **≤ 60 dtk**.
- Bila salah satu tidak muncul dalam 60 dtk → **gate FAIL; ronde H0 tidak dimulai**; laporkan (jangan mulai dengan asumsi kanal hidup).
- **Status [VERIFIKASI]:** apakah `logger -t` (syslog) benar-benar dikumpulkan agen target ke manager belum terbukti di repo (bukti `ossec.conf` target yang ada hanya menunjukkan `localfile` audit). Bila baris logger tidak muncul tetapi EXECVE muncul, gate tetap **FAIL** dan dilaporkan sebagai temuan (kanal syslog tidak terbukti) — bukan diabaikan.
- **Berkas bukti ID:** `bukti/kanari_H0_target.txt` (dari target; memuat `KANARI_ID` dan `T0`) dan `bukti/kanari_H0_manager.txt` (dari manager); **ID keduanya wajib sama dan dibandingkan sebelum marker START**. Kanari pra-Fase 3: **ID unik BARU**, berbeda dari ID kanari Fase 2.
- Simpan keluaran sebagai `bukti/kanari_H0_<tgl>.txt` + sidecar `.sha256`; catat `KANARI_ID`, serial SYSCALL/EXECVE, waktu.
- Kanari dilakukan **sebelum marker START** ronde; karena berada di luar jendela ukur (skrip menghitung dari `mulai_epoch`/marker tiap fase), kanari tidak dihitung ke metrik. Bila ada restart manager sebelum Fase 3 (bila disetujui), kanari diulang setelah M9–M11 dengan **ID unik baru** yang berbeda dari kanari Fase 2, dan perbandingan ID target–manager diulang sebelum marker START.

---

## 6. Pencatatan dan penutupan gate

- Semua berkas hasil gate disimpan di `bukti/` + sidecar `.sha256`; ringkasan status tiap gate (lulus/gagal, waktu, berkas) ditulis di `bukti/preflight_H0_<tgl>_ringkas.tsv`.
- Hash ruleset default pra-ronde (M3) dan ketiadaan `local_rules.xml` aktif (M4) adalah bukti pra-ronde untuk **menutup celah (a)** K-02a; ini **tidak mengubah** status K-02a/K-02b.
- Bila ada gate gagal: ronde **tidak dimulai**; laporkan ke Supervisor sebelum tindakan lain.

---

## 7. Pasca-H0 — ukuran `archives.json` (wajib sebelum H1)

Setelah Fase 3 H0 selesai, catat ukuran `archives.json` dan kondisi ruang (read-only):

```bash
sudo stat -c '%s %n' /var/ossec/logs/archives/archives.json
sudo ls -l /var/ossec/logs/archives/
df -h / /var/ossec
sudo sha256sum /var/ossec/etc/ossec.conf
```

- Simpan sebagai `bukti/pasca_H0_<tgl>_archives.txt` + sidecar `.sha256`; ukuran dicatat apa adanya (tanpa angka rekaan).
- Hash `ossec.conf` harus sama dengan M8.
- Bila sisa ruang filesystem manager **< 2 GiB**, laporkan sebelum H1; jangan `truncate`/menghapus log tanpa persetujuan tertulis.

---

## 8. Yang belum diputuskan

1. **M7:** izin tertulis Peneliti (setelah tinjauan Supervisor) **pada hari-H setelah hasil M1–M6 ditempelkan**; belum diberikan sekarang. Tanpa itu: STOP sebelum M7 dan pulihkan `ossec.conf` (hash kembali `b1ec87f4…8b36`) sebelum menutup sesi (§2).
2. **Flush state sebelum Fase 3:** Canon §3 menyebut *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase. Ini restart manager kedua di luar M7; izinnya mengikuti mekanisme yang sama (tertulis, hari-H, setelah M1–M6; belum sekarang). Bila tidak disetujui, Fase 3 tidak boleh dijalankan dan H0 tidak lengkap; jangan mengganti diam-diam dengan jeda yang tidak diputuskan tertulis.
