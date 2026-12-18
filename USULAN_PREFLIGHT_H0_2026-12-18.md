# USULAN_PREFLIGHT_H0_2026-12-18.md

**Status:** **USULAN — BELUM DIJALANKAN.** Menunggu persetujuan Supervisor/Peneliti. Tidak ada VM yang disentuh; tidak ada perintah yang dijalankan untuk menyusun berkas ini.
**Tanggal:** 18 Desember 2026
**Sumber kewenangan:** `PROJECT_CANON.md` §4.4 amandemen bertanggal 17 Des 2026 (syarat `df -h` manager lebih dulu + hash `ossec.conf` sebelum/sesudah sebagai pembanding baru; cakupan H1 Opsi 1 dengan syarat (a)-(c)); arahan Supervisor 18 Des 2026 butir 5.
**Sifat:** gate **manual** tambahan sebelum ronde H0. `skrip/ronde_v3.sh` **beku** — tidak diubah. Semua keluaran disimpan Peneliti sebagai berkas `bukti/` + `.sha256` dan dicatat di `preflight_ringkas.tsv`.

---

## 0. Prinsip

1. **Gagal-keras:** setiap gate di bawah wajib lulus. Bila satu gate gagal/tidak bisa dibuktikan, ronde H0 **tidak boleh dimulai**; kejadian dicatat sebagai deviasi, bukan diteruskan.
2. **Tanpa larangan Canon §7.8:** tidak ada `apt`/`snap`, tidak ada `restart`/`reload` `systemd-journald` atau `auditd`, tidak ada reboot/shutdown/pause.
3. Urutan: Manager (ruang disk → hash → `logall_json` → restart → agent Active + analysisd sehat) → Target (cek awal sesi → ruleset default pra-ronde) → baru ronde.
4. Cakupan H0 (hanya Fase 3 + BENIGN vs semua fase) **masih ditanyakan** ke Peneliti; usulan ini tidak mengandaikan salah satu.

---

## 1. Gate manager (sebelum `logall_json`)

| # | Perintah (oleh Peneliti, user `wazuhadmin`) | Kriteria lulus | Bukti |
|---|---|---|---|
| M1 | `date -Is; df -h / /var/ossec` | Ruang cukup untuk pertumbuhan `archives.json` selama H0+H1; angka dicatat apa adanya, keputusan "cukup" oleh Peneliti/Supervisor | `bukti/preflight_H0_<tgl>_manager.txt` |
| M2 | `sha256sum /var/ossec/etc/ossec.conf` | Hash **sebelum** tercatat | sama |
| M3 | `sudo bash -c 'sha256sum /var/ossec/ruleset/rules/*.xml'` | Daftar hash ruleset default tercatat (pra-ronde) | `bukti/preflight_H0_<tgl>_ruleset.txt` + `.sha256` |
| M4 | `sudo test -e /var/ossec/etc/rules/local_rules.xml; echo $?` | Keluaran `1` (berkas **TIDAK ADA**); `ls -la /var/ossec/etc/rules/` dicatat | `bukti/preflight_H0_<tgl>_ruleset.txt` |
| M5 | `sudo /var/ossec/bin/wazuh-analysisd -t` | Lulus (konfigurasi valid) | `bukti/preflight_H0_<tgl>_manager.txt` |

## 2. Aktivasi `logall_json` (sekali untuk H0+H1)

| # | Perintah | Kriteria lulus | Bukti |
|---|---|---|---|
| M6 | Ubah `logall_json` menjadi `yes` di `/var/ossec/etc/ossec.conf` (hanya opsi ini; **tanpa** perubahan lain); `sudo /var/ossec/bin/wazuh-analysisd -t` | Lulus | `bukti/preflight_H0_<tgl>_manager.txt` |
| M7 | `sudo systemctl restart wazuh-manager` | Dijalankan **sekali** sebelum H0; dicatat sebagai **deviasi bertanggal** (waktu, hash `ossec.conf` sebelum/sesudah) | sama |
| M8 | `sha256sum /var/ossec/etc/ossec.conf` | Hash **sesudah** tercatat dan berbeda dari M2 hanya karena `logall_json`; dicatat sebagai pembanding baru | sama |

## 3. Gate pasca-restart manager (sebelum ronde)

| # | Perintah | Kriteria lulus | Bukti |
|---|---|---|---|
| M9 | `systemctl is-active wazuh-manager` | `active` | `bukti/preflight_H0_<tgl>_manager.txt` |
| M10 | `sudo /var/ossec/bin/agent_control -l` | agent `001` berstatus **Active** (bukan `Disconnected`/`Never connected`) | sama |
| M11 | `pgrep -af wazuh-analysisd`; periksa `ossec.log` sejak restart untuk `ERROR`/`CRITICAL` | Proses `analysisd` berjalan; tidak ada error kritis yang belum dijelaskan | sama |

**Catatan:** `agent_control -l` dijalankan **setelah setiap restart manager** (gate ini juga berlaku untuk H1). Tunggu sampai M9–M11 lulus sebelum mulai; jangan mengandalkan jeda waktu saja.

## 4. Gate target (cek awal sesi VM target)

| # | Perintah (oleh Peneliti, user `targetuser`) | Kriteria lulus | Bukti |
|---|---|---|---|
| T1 | `date -Is; sudo auditctl -s` | `enabled` = `1` (bukan 0/2); `pid` auditd wajar | `bukti/preflight_H0_<tgl>_target.txt` |
| T2 | `timedatectl; chronyc tracking` (dan `date +%s.%N` di kedua VM) | Jam target–manager selisih **< 2 dtk** (protokol); status sinkron tercatat | sama |
| T3 | `journalctl -b --no-pager -p warning`; `dmesg -T \| grep -iE 'watchdog\|soft lockup\|hard lockup\|lockup'` | Tidak ada watchdog/lockup yang belum dijelaskan; keluaran kosong/kasus dijelaskan dan dicatat | sama |
| T4 | `systemctl is-active auditd wazuh-agent` | `active` keduanya | sama |
| T5 | `sudo bash -c 'sha256sum /var/ossec/ruleset/rules/*.xml'` | Daftar hash ruleset default target tercatat (pra-ronde) | `bukti/preflight_H0_<tgl>_target_ruleset.txt` + `.sha256` |
| T6 | `ls -la /var/ossec/etc/rules/`; `sudo test -e /var/ossec/etc/rules/local_rules.xml; echo $?` | `local_rules.xml` **TIDAK ADA** (`1`); hanya `.disabled` (bila ada) | sama |
| T7 | `df -h / /var/log /var/log/audit` | Ruang cukup; angka dicatat | `bukti/preflight_H0_<tgl>_target.txt` |

## 5. Pencatatan dan penutupan gate

- Semua berkas di atas disimpan di `bukti/` + sidecar `.sha256`; ringkasan setiap gate (lulus/gagal, waktu, berkas) ditulis di `preflight_ringkas.tsv`.
- Hash ruleset default pra-ronde (M3, T5) dan ketiadaan `local_rules.xml` (M4, T6) adalah bukti baru untuk **menutup celah (a)** K-02a (hash ruleset pra-ronde yang sebelumnya hanya post-hoc); ini **tidak** mengubah status K-02a/K-02b.
- Bila ada gate gagal: ronde **tidak dimulai**; laporkan ke Supervisor sebelum tindakan lain. Jangan mengakali gate dengan menonaktifkan pemeriksaan.

## 6. Yang belum diputuskan

- **Cakupan H0:** hanya Fase 3 + BENIGN (usulan Pembimbing) atau semua fase lalu diskor ulang pada subset. Menunggu jawaban Peneliti; gate di atas tidak bergantung pada pilihan ini, tetapi jadwal fase mengikuti keputusan tersebut.
