# CATATAN_PEMBIMBING_2026-12-13_langkahB_paket.md

**Tanggal:** 13 Desember 2026
**Status:** **TERLAKSANA 13 Des 2026, 14:42–14:45+08:00** (commit bukti `846243c`) — **TANPA RESTART**. Hasil, verifikasi hash, dan dua deviasi: `CATATAN_PEMBIMBING_2026-12-13_langkahB_hasil.md`.
**Riwayat izin (DIKOREKSI 14 Des 2026):** izin yang dipakai saat eksekusi datang dari **Peneliti** melalui pesan yang diteruskan di kanal sesi agen pada **13 Des 2026** (pesan itu menyebut sumber "Supervisor", tetapi atribusi tersebut **tidak dikonfirmasi** dan pada **14 Des 2026 Supervisor menyatakan tidak memberi izin**). Karena itu pemberi izin yang sah dicatat sebagai **Peneliti (13 Des 2026, kanal sesi agen)**; tiga revisi wajib di dalamnya tetap dianggap instruksi yang harus dipatuhi. Hasil Langkah B **diterima** dan **tidak diulang**, tetapi statusnya **deviasi prosedural**: prosedur dijalankan atas izin yang salah diatribusikan.
**Koreksi bertanggal 17 Des 2026:** label tanggal "14 Des 2026" pada dokumen ini keliru; peristiwa yang dimaksud (termasuk bantahan Supervisor atas atribusi izin) bertanggal **17 Des 2026**. Teks lama dipertahankan sebagai catatan.

**Cacat yang terbukti saat eksekusi (deviasi D-01):** guard `[ -e "$LIVE" ]` di `restore()` berjalan tanpa `sudo` sehingga `mv` otomatis terlewat; pemulihan dilakukan manual `14:45:22` dengan hasil akhir benar. Perbaikan v2 (`sudo test -e`) tercatat di dokumen hasil §5 — **blok di bawah adalah versi yang dieksekusi (v1), sengaja tidak ditimpa**.
**Objek:** pemasangan `skrip/kandidat_e0b_local_rules.xml` (E0b-1) ke manager sebagai `local_rules.xml`, **hanya untuk `wazuh-analysisd -t` dan `wazuh-logtest`**; daemon manager **tidak** direstart dan **tidak** memuat aturan uji.
**Prinsip:** tanpa restart; tanpa menghapus; `local_rules.xml.disabled` tidak disentuh; setiap langkah dicatat sebagai **deviasi bertanggal**; pemulihan selalu dijalankan.

---

## 0. Nilai acuan (hash yang harus cocok)

| artefak | sha256 |
|---|---|
| `skrip/kandidat_e0b_local_rules.xml` (host) | `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` |
| `/var/ossec/etc/rules/local_rules.xml.disabled` | `6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db` |
| `/var/ossec/etc/ossec.conf` (manager) | `b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36` |
| `/var/ossec/bin/wazuh-analysisd` (versi) | `v4.14.11` (`rc2`) — `cek_manager_etc_20261212.txt` |

**Konteks yang belum dijelaskan (bukan bagian prosedur):** `/var/ossec/etc` mtime `2026-12-11 05:47:25`; `client.keys` mtime sama; login 05:47:09.

---

## 1. Revisi wajib yang sudah diterapkan

1. **§2 filter 16 baris:** pencarian memakai `find /tmp/e0b1 -type f -name 'audit.log*'`; baris disaring dari jendela **Iterasi 1 r2** `1797056680–1797056697` dengan `key="exec_detection"`, `success=yes`, `uid=1001`, `auid=1001`, dan `exe` interpreter shell. **Hasil terverifikasi: 16 baris** (bukan 8 baris acak; arsip awal memuat `uid=0`).
   - **Koreksi teknis:** regex literal `msg=audit(179705668[0-9]|179705669[0-7])` menghasilkan **0 baris** karena format sebenarnya `msg=audit(EPOCH.MILI:SERIAL)`. Regex final menambahkan `\.[0-9]+:[0-9]+` dan menghasilkan tepat 16.
   - Catatan: `179705669[0-7]` mencakup detik 6697, sedangkan `jendela.tsv` berakhir 6696; tidak ada baris pada 6697, jadi hitungan tetap 16.
2. **§3 tanpa restart:** seluruh opsi restart manager dihapus. `wazuh-analysisd -t` dan `wazuh-logtest` membaca `local_rules.xml` langsung dari disk; daemon manager yang aktif **tidak boleh** memuat aturan uji.
3. **§4 pemulihan:** `local_rules.xml` dipindahkan ke `/home/wazuhadmin/k01/local_rules.xml.e0b1_$(date +%Y%m%dT%H%M%S)` (di luar `/var/ossec/etc/rules/`), hash diverifikasi tetap `97f5ad18…c560`, lalu `wazuh-analysisd -t` dan `/var/ossec/etc/rules/` harus kembali hanya berisi `local_rules.xml.disabled` (`6f775df4…30db`).

---

## 2. Blok Host (siap-tempel)

Jalankan di host yang menyimpan repo + arsip audit (WSL/Git Bash; sesuaikan `REPO`).

```bash
set -euo pipefail
REPO="/mnt/g/PERKULIAHAN/SEMESTER 7/Skripsi"   # Git Bash: "/g/PERKULIAHAN/SEMESTER 7/Skripsi"
cd "$REPO"

# GATE 0 — kandidat tidak berubah
test "$(sha256sum skrip/kandidat_e0b_local_rules.xml | awk '{print $1}')" = \
     "97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560"

# 1) Ekstrak arsip audit r2 ke direktori bersih
rm -rf /tmp/e0b1 && mkdir -p /tmp/e0b1
tar -xzf bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz -C /tmp/e0b1

# 2) Ambil 16 SYSCALL asli Iterasi 1 r2 (bukan baris acak)
find /tmp/e0b1 -type f -name 'audit.log*' -print0 \
| while IFS= read -r -d '' f; do
    case "$f" in
      *.gz) zgrep -hE 'type=SYSCALL' "$f" || true ;;
      *)    grep  -hE 'type=SYSCALL' "$f" || true ;;
    esac
  done \
| grep -E 'msg=audit\((179705668[0-9]|179705669[0-7])\.[0-9]+:[0-9]+\)' \
| grep 'key="exec_detection"' \
| grep 'success=yes' \
| grep ' uid=1001 ' \
| grep ' auid=1001 ' \
| grep -E 'exe="(/usr/bin/dash|/usr/bin/bash|/bin/sh|/bin/bash|/opt/microsoft/powershell/7/pwsh)"' \
> /tmp/e0b1/e0b1_16syscall.txt

# GATE 1 — tepat 16 baris
test "$(wc -l < /tmp/e0b1/e0b1_16syscall.txt)" -eq 16
sha256sum /tmp/e0b1/e0b1_16syscall.txt
sha256sum /tmp/e0b1/e0b1_16syscall.txt | awk '{print $1}' > /tmp/e0b1/e0b1_16syscall.sha256

# 3) Kirim kandidat + baris uji + hash ke manager
scp skrip/kandidat_e0b_local_rules.xml wazuhadmin@192.168.56.10:/tmp/kandidat_e0b_local_rules.xml
scp /tmp/e0b1/e0b1_16syscall.txt        wazuhadmin@192.168.56.10:/tmp/e0b1_16syscall.txt
scp /tmp/e0b1/e0b1_16syscall.sha256     wazuhadmin@192.168.56.10:/tmp/e0b1_16syscall.sha256

echo "HOST OK: 16 baris + kandidat terkirim"
```

**Yang diharapkan:** 16 serial — `5556` `bash`, `5557` `pwsh`, `5563/5564/5565/5567` `sh`, `5575` `sh`, `5577` `bash`, `5582` `sh`, `5585` `bash`, `5591/5592/5599/5601/5603/5604` `sh`. Semua `success=yes`, `uid=1001`, `auid=1001`, `key="exec_detection"`.

---

## 3. Blok Manager VM (siap-tempel)

Jalankan di manager (`wazuhadmin@192.168.56.10`). **Tidak ada restart.**

```bash
set -eu
TS="$(date +%Y%m%dT%H%M%S)"
KAND="/tmp/kandidat_e0b_local_rules.xml"
IN="/tmp/e0b1_16syscall.txt"
INSHA="/tmp/e0b1_16syscall.sha256"
LIVE="/var/ossec/etc/rules/local_rules.xml"
DIS="/var/ossec/etc/rules/local_rules.xml.disabled"
BAK="/home/wazuhadmin/k01/local_rules.xml.e0b1_${TS}"
INSTALLED=0

restore() {
  if [ "$INSTALLED" -eq 1 ] && [ -e "$LIVE" ]; then
    sudo mkdir -p /home/wazuhadmin/k01
    sudo mv "$LIVE" "$BAK"
    echo "=== RECOVERY: dipindahkan ke $BAK ==="
    sudo sha256sum "$BAK" "$DIS"
    test "$(sudo sha256sum "$DIS" | awk '{print $1}')" = "6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db" \
      && echo ".disabled OK" || echo "PERINGATAN: .disabled berubah"
  fi
  sudo /var/ossec/bin/wazuh-analysisd -t && echo "analysisd -t (pasca-pemulihan): OK"
  echo "=== ISI /var/ossec/etc/rules ==="
  sudo ls -la /var/ossec/etc/rules/
  test "$(sudo find /var/ossec/etc/rules -maxdepth 1 -type f | wc -l)" -eq 1 \
    && echo "ISI RULES OK (hanya 1 berkas)" || echo "PERINGATAN: isi rules != 1"
  sudo test ! -e "$LIVE" && echo "local_rules.xml tidak ada" || echo "PERINGATAN: local_rules.xml masih ada"
}
trap restore EXIT

echo "=== PRE $(date -Is) ==="
sudo ls -la /var/ossec/etc/rules/
sudo sha256sum "$DIS" /var/ossec/etc/ossec.conf
sudo test ! -e "$LIVE" || { echo "BATAL: local_rules.xml sudah ada"; exit 1; }
test "$(sudo sha256sum "$DIS" | awk '{print $1}')" = "6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db"
test "$(sudo sha256sum /var/ossec/etc/ossec.conf | awk '{print $1}')" = "b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36"
test "$(sha256sum "$KAND" | awk '{print $1}')" = "97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560"
test "$(sha256sum "$IN" | awk '{print $1}')" = "$(cat "$INSHA")"
test "$(wc -l < "$IN")" -eq 16
sudo /var/ossec/bin/wazuh-analysisd -t || { echo "BATAL: analysisd -t baseline gagal"; exit 1; }

# 1) Pasang (tanpa menyentuh .disabled)
sudo install -o root -g wazuh -m 0640 "$KAND" "$LIVE" || { echo "BATAL: install gagal"; exit 1; }
INSTALLED=1
test "$(sudo sha256sum "$LIVE" | awk '{print $1}')" = "97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560"
test "$(sudo sha256sum "$DIS" | awk '{print $1}')" = "6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db"

# 2) Validasi sintaks + logtest (TANPA RESTART)
if sudo /var/ossec/bin/wazuh-analysisd -t; then
  sudo /var/ossec/bin/wazuh-logtest < "$IN" 2>&1 | tee /tmp/e0b1_logtest_out.txt
  echo "100310=$(grep -c "id: '100310'" /tmp/e0b1_logtest_out.txt || true)"
  echo "100311=$(grep -c "id: '100311'" /tmp/e0b1_logtest_out.txt || true)"
else
  echo "analysisd -t GAGAL: logtest dilewati, langsung pemulihan"
fi

echo "=== SELESAI: menjalankan pemulihan ==="
restore
trap - EXIT
```

**Gate hasil:**
- `100310` diharapkan **16/16** baris.
- `100311` **mungkin** tidak menyala karena state `frequency` di logtest. **Jangan ubah ambang**; catat “tidak dapat diuji di logtest” dan lanjutkan.
- Bila `100310` = 0 padahal rule ada di disk, **jangan restart**; hentikan, catat sebagai temuan (kemungkinan logtest memakai ruleset daemon), dan laporkan.
- Setelah blok selesai, `/var/ossec/etc/rules/` **hanya** berisi `local_rules.xml.disabled`; backup ada di `/home/wazuhadmin/k01/` dengan hash `97f5ad18…c560`.

---

## 4. Catatan deviasi bertanggal (wajib diisi)

Simpan di `bukti/langkahB_e0b1_20261213.txt` + `.sha256`; salin `logtest` ke `bukti/e0b1_logtest_20261213.txt` + `.sha256`.

```
### Deviasi 2026-12-13 — Langkah B E0b-1 (TANPA RESTART)
- Pemberi izin: **Peneliti** (13 Des 2026, kanal sesi agen) - atribusi "Supervisor" dibantah 14 Des 2026 (koreksi bertanggal 17 Des 2026: label "14 Des" keliru, tanggal sebenarnya 17 Des 2026); lihat riwayat izin di kepala dokumen
- PRE: local_rules.xml TIDAK ADA; .disabled=6f775df4…30db; ossec.conf=b1ec87f4…8b36; analysisd -t=OK; manager=active
- Transfer: kandidat=97f5ad18…c560; input 16 baris sha256=<hash>
- Install: local_rules.xml=97f5ad18…c560; .disabled tetap 6f775df4…30db
- analysisd -t (sebelum logtest): <OK/GAGAL>
- Logtest: input 16 baris; 100310=<n>/16; 100311=<n, alasan bila 0>
- Pemulihan: mv -> /home/wazuhadmin/k01/local_rules.xml.e0b1_<ts> (sha256=97f5ad18…c560)
- Pasca: /var/ossec/etc/rules hanya local_rules.xml.disabled (6f775df4…30db); analysisd -t=OK
- Restart: TIDAK ADA (sesuai izin)
- Status akhir: default; tidak ada perubahan permanen; .disabled tidak tersentuh
```

---

## 5. Kondisi batal otomatis

1. Hash mana pun tidak cocok dengan §0.
2. Jumlah baris input bukan 16.
3. `analysisd -t` gagal.
4. `local_rules.xml.disabled` berubah (hash/mtime).
5. Ada upaya restart manager — **dilarang total** di Langkah B.
6. Logtest memaksa penyesuaian ambang agar “cocok” — **dilarang**; catat sebagai hasil negatif.

Bila batal: blok Manager tetap menjalankan pemulihan lewat `trap`; catat, dan **jangan** melanjutkan ke ronde apa pun.
