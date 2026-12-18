# USULAN_PREFLIGHT_H0_2026-12-18.md

**Status:** **USULAN DIREVISI 18 Desember 2026 — BELUM DISETUJUI, BELUM DIJALANKAN.** Tidak ada VM yang disentuh dan tidak ada perintah di bawah ini yang dijalankan. Revisi mengikuti arahan Supervisor 18 Des 2026 butir 2–4; izin eksekusi belum ada.
**Tanggal:** 18 Desember 2026
**Sumber kewenangan:** `PROJECT_CANON.md` §4.4 amandemen bertanggal 17 Des 2026; keputusan Peneliti 18 Des 2026 (H0 = Fase 3 + BENIGN); arahan Supervisor 18 Des 2026.
**Sifat:** gate **manual** tambahan sebelum ronde H0. `skrip/ronde_v3.sh` **beku** — tidak diubah. Semua keluaran disimpan Peneliti sebagai berkas `bukti/` + sidecar `.sha256` dan diringkas di `bukti/preflight_H0_<tgl>_ringkas.tsv`.
**Rujukan:** `PRAREGISTRASI_H0_2026-12-18.md` (skor subset + urutan fase), `USULAN_RONDE_H0_2026-12-18.md` (paket perintah ronde).

---

## 0. Prinsip

1. **Gagal-keras:** setiap gate wajib lulus. Bila satu gate gagal/tidak bisa dibuktikan, ronde H0 **tidak boleh dimulai**; kejadian dicatat sebagai deviasi, bukan diteruskan. Jangan mengakali gate dengan menonaktifkan pemeriksaan.
2. **Tanpa pelanggaran Canon §7.8:** tidak ada `apt`/`snap` upgrade, tidak ada `restart`/`reload` `systemd-journald` atau `auditd`, tidak ada reboot/shutdown/pause.
3. **Urutan keseluruhan:** Manager M1–M5 → M6 (edit `ossec.conf` saja) → **M7 (hanya setelah persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan)** → M8–M11 → Target T1–T4, T7 → Kanari K1 → ronde (Fase 2 lalu Fase 3; lihat `USULAN_RONDE_H0_2026-12-18.md`).
4. **Keputusan Peneliti 18 Des 2026:** H0 = **hanya Fase 3 (T1059.004) + BENIGN**, sama dengan H1; **urutan: Fase 2 (BENIGN) lalu Fase 3**; skor subset dan urutan ditulis **sebelum** H0 di `PRAREGISTRASI_H0_2026-12-18.md`. T1110.001 dan T1046 **tidak dijalankan** pada H0/H1 (`TIDAK DIUKUR`, bukan 0).
5. **Restart manager M7 hanya setelah persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan.** Tanpa persetujuan itu: berhenti sebelum M7; jangan menjalankannya. Restart manager untuk *flush state* sebelum Fase 3 (bila disetujui; lihat paket ronde) juga memerlukan persetujuan tertulis pada hari pelaksanaan.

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

**M6 — perintah persis (BELUM DIJALANKAN):**

```bash
TS=$(date +%Y%m%dT%H%M%S)
sudo cp -a /var/ossec/etc/ossec.conf /home/wazuhadmin/ossec.conf.bak_H0_$TS
sudo sha256sum /var/ossec/etc/ossec.conf /home/wazuhadmin/ossec.conf.bak_H0_$TS
grep -n 'logall_json' /var/ossec/etc/ossec.conf
sudo cp -a /var/ossec/etc/ossec.conf /tmp/ossec.conf.H0.sebelum
sudo sed -i 's#<logall_json>no</logall_json>#<logall_json>yes</logall_json>#' /var/ossec/etc/ossec.conf
diff -u /tmp/ossec.conf.H0.sebelum /var/ossec/etc/ossec.conf || true
sudo /var/ossec/bin/wazuh-analysisd -t
sudo sha256sum /var/ossec/etc/ossec.conf
```

**Kriteria M6 (semua wajib):**

1. Berkas cadangan ada; hash cadangan = hash M2.
2. `grep -n 'logall_json'` menunjukkan **tepat 1 baris**, dan baris itu `<logall_json>no</logall_json>`. Bila tidak → STOP sebelum mengedit.
3. `diff -u` hanya memuat **tepat satu baris berubah** (satu baris `-` dan satu baris `+` untuk baris yang sama: `no` → `yes`), tanpa hunk lain. Bila tidak → pulihkan dari cadangan (`sudo cp -a /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf`), lalu STOP dan lapor.
4. `wazuh-analysisd -t` kode keluar 0. Bila gagal → pulihkan cadangan, STOP, lapor.
5. Hash `ossec.conf` sesudah edit dicatat sebagai **pembanding baru** (berbeda dari M2 hanya karena satu baris `logall_json`).

| # | Perintah | Kriteria lulus | Bukti |
|---|---|---|---|
| M7 | `sudo systemctl restart wazuh-manager` | **Hanya setelah persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan.** Dijalankan **sekali** sebelum H0; waktu (UTC+8) dicatat; bersama M6 dicatat sebagai **deviasi bertanggal** (perubahan konfigurasi + restart). Tanpa persetujuan tertulis: STOP. | `bukti/preflight_H0_<tgl>_manager.txt` |
| M8 | `sudo sha256sum /var/ossec/etc/ossec.conf; sudo diff -u /home/wazuhadmin/ossec.conf.bak_H0_$TS /var/ossec/etc/ossec.conf \|\| true` | Hash sesudah restart sama dengan hash hasil M6 (dan berbeda dari M2); diff terhadap cadangan tepat satu baris. Dicatat sebagai pembanding baru. | sama |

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
sh -c "echo $KANARI_ID"
echo "KANARI_ID=$KANARI_ID T0=$T0"
```

**Kriteria lulus (keduanya terlihat di manager `archives.json` dalam ≤ 60 dtk dari `T0`):**

1. Ada record **SYSCALL baru (timestamp ≥ `T0`) dengan `key` = `exec_detection`** (hasil salah satu perintah di atas) yang sampai ke manager (`archives.json` memuat `exec_detection`/`audit.key`); dan
2. Ada **baris `logger -t kanari_H0` baru** (memuat `kanari_H0`/`KANARI_ID`) di `/var/ossec/logs/archives/archives.json` manager.

Pemeriksaan yang dicatat (read-only; contoh):

```bash
# manager
sudo grep -a -E 'kanari_H0|KANARI_H0' /var/ossec/logs/archives/archives.json | tail -n 5
sudo grep -a -E 'exec_detection|KANARI_H0' /var/ossec/logs/archives/archives.json | tail -n 5
# target (korroborasi)
sudo grep -aE 'type=SYSCALL.*key="exec_detection"' /var/log/audit/audit.log | tail -n 5
```

- Waktu target `T0` dan waktu pertama kali terlihat di manager dicatat; selisih harus **≤ 60 dtk**.
- Bila salah satu tidak muncul dalam 60 dtk → **gate FAIL; ronde H0 tidak dimulai**; laporkan (jangan mulai dengan asumsi kanal hidup).
- Simpan keluaran sebagai `bukti/kanari_H0_<tgl>.txt` + sidecar `.sha256`; catat `KANARI_ID`, serial SYSCALL/EXECVE, waktu.
- Kanari dilakukan **sebelum marker START** ronde; karena berada di luar jendela ukur (skrip menghitung dari `mulai_epoch`/marker tiap fase), kanari tidak dihitung ke metrik. Bila ada restart manager sebelum Fase 3 (bila disetujui), kanari diulang setelah M9–M11.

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

1. **M7:** persetujuan tertulis Supervisor/Peneliti pada hari pelaksanaan (syarat mutlak; belum ada).
2. **Flush state sebelum Fase 3:** Canon §3 menyebut *flush state* (`restart wazuh-manager` + 60 dtk) sebelum tiap fase. Ini adalah restart manager kedua di luar M7; paket ronde memasukkannya sebagai langkah yang juga menunggu persetujuan tertulis hari-H. Bila tidak disetujui, Fase 3 tidak boleh dijalankan dan H0 tidak lengkap; jangan mengganti diam-diam dengan jeda yang tidak diputuskan tertulis.
