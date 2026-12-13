# CATATAN_PEMBIMBING_2026-12-13_langkahB_paket.md

**Tanggal:** 13 Desember 2026
**Status:** **BELUM DIIZINKAN.** Dokumen ini adalah **paket perintah untuk diperiksa Supervisor**, bukan izin eksekusi. Jangan menjalankan satu pun perintah di sini sampai ada persetujuan tertulis.
**Objek:** pemasangan `skrip/kandidat_e0b_local_rules.xml` (E0b-1) ke manager sebagai `local_rules.xml`.
**Prinsip:** semua langkah dapat dibalik; tidak menghapus berkas; tidak menyentuh `local_rules.xml.disabled`; tidak ada restart tanpa persetujuan; setiap langkah dicatat sebagai **deviasi bertanggal**.

---

## 0. Nilai acuan (hash yang harus cocok)

| artefak | sha256 |
|---|---|
| `skrip/kandidat_e0b_local_rules.xml` (host) | `97f5ad185c7a8cb1d657e3ea1744859df042865378ed7845c4c6b2f69349c560` |
| `/var/ossec/etc/rules/local_rules.xml.disabled` | `6f775df46cbfd1adc63f1cc1e57f5e5fdadf1e7d5fb274b86f977995b82230db` |
| `/var/ossec/etc/ossec.conf` (manager) | `b1ec87f407e0de7ffaa92b5d89ca1d46fd06aeb6c673e08e92523550e5b98b36` |
| `/var/ossec/bin/wazuh-analysisd` (versi) | `v4.14.11` (`rc2`) — dari `cek_manager_etc_20261212.txt` |

Penanda waktu yang belum dijelaskan dan **tidak boleh diklaim berubah**: `/var/ossec/etc` mtime `2026-12-11 05:47:25`; `client.keys` mtime sama; login 05:47:09. Ini **konteks**, bukan bagian prosedur.

---

## 1. Pra-terbang (read-only, tanpa perubahan)

Dijalankan di **manager** (`wazuhadmin@192.168.56.10`):

```bash
sudo bash -c '
set -u
echo "=== PRE $(date -Is) ==="
ls -la /var/ossec/etc/rules/
sha256sum /var/ossec/etc/rules/local_rules.xml.disabled
sha256sum /var/ossec/etc/ossec.conf
if [ -e /var/ossec/etc/rules/local_rules.xml ]; then echo "ADA local_rules.xml — BATAL"; else echo "local_rules.xml TIDAK ADA (sesuai harapan)"; fi
/var/ossec/bin/wazuh-analysisd -t && echo "analysisd -t: OK (baseline)"
systemctl is-active wazuh-manager
'
```

**Gate:** `.disabled` = `6f775df4…`, `ossec.conf` = `b1ec87f4…`, `local_rules.xml` **tidak ada**, `analysisd -t` OK, manager `active`. Bila salah satu tidak cocok → **batal**, laporkan.

Simpan keluaran ke `bukti/langkahB_e0b1_20261213.txt` (Peneliti) + `.sha256`.

---

## 2. Transfer kandidat (host → manager)

Di host, verifikasi kandidat:

```bash
sha256sum skrip/kandidat_e0b_local_rules.xml
# harus 97f5ad18…c560
scp skrip/kandidat_e0b_local_rules.xml wazuhadmin@192.168.56.10:/tmp/kandidat_e0b_local_rules.xml
```

Di manager:

```bash
sha256sum /tmp/kandidat_e0b_local_rules.xml
# harus 97f5ad18…c560; bila beda -> BATAL
```

---

## 3. Pasang sebagai `local_rules.xml` (tanpa menyentuh `.disabled`)

```bash
sudo install -o root -g wazuh -m 0640 /tmp/kandidat_e0b_local_rules.xml /var/ossec/etc/rules/local_rules.xml
sudo sha256sum /var/ossec/etc/rules/local_rules.xml /var/ossec/etc/rules/local_rules.xml.disabled
# local_rules.xml harus 97f5ad18…c560
# .disabled harus TETAP 6f775df4…30db
```

**Gate:** bila `.disabled` berubah → **batal**, pulihkan dengan memindahkan `local_rules.xml` (bagian 7), laporkan sebagai insiden.

---

## 4. Validasi sintaks SEBELUM restart apa pun

```bash
sudo /var/ossec/bin/wazuh-analysisd -t
```

- **Lulus** → lanjut bagian 5, tetapi **restart tetap menunggu persetujuan**.
- **Gagal** → jalankan pemulihan bagian 7 (tanpa restart), catat keluaran, **batal**.

---

## 5. Logtest: ≥ 8 baris `SYSCALL`, disalin dari bukti (bukan diketik)

### 5.a Ekstraksi dari arsip audit (di mesin yang menyimpan tar)

```bash
mkdir -p /tmp/e0b1
tar -xzf bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz -C /tmp/e0b1
for f in /tmp/e0b1/audit/audit.log*; do
  case "$f" in
    *.gz) zgrep -h 'type=SYSCALL' "$f" ;;
    *)    grep  -h 'type=SYSCALL' "$f" ;;
  esac
done | grep 'key="exec_detection"' | head -8 > /tmp/e0b1/e0b1_8syscall.txt
wc -l /tmp/e0b1/e0b1_8syscall.txt        # GATE: harus 8
sha256sum /tmp/e0b1/e0b1_8syscall.txt
```

**Gate:** tepat **8** baris `SYSCALL`; tidak ada baris yang diketik manual. Bila kurang dari 8 → tambah dari berkas arsip yang sama, jangan mengarang.

### 5.b Transfer ke manager

```bash
scp /tmp/e0b1/e0b1_8syscall.txt wazuhadmin@192.168.56.10:/tmp/e0b1_8syscall.txt
# di manager:
sha256sum /tmp/e0b1_8syscall.txt   # cocokkan dengan 5.a
```

### 5.c Jalankan logtest (setelah rule terpasang, sebelum/sesudah restart boleh)

```bash
sudo /var/ossec/bin/wazuh-logtest < /tmp/e0b1_8syscall.txt 2>&1 | tee /tmp/e0b1_logtest_out.txt
```

Yang dicari:
- **100310** pada setiap baris `SYSCALL` yang memenuhi syarat (level 3).
- **100311** (level 8) **hanya bila** mekanisme `frequency` aktif di sesi logtest. **Bila tidak menyala, jangan ubah ambang**; catat “tidak dapat diuji di logtest” dan lanjutkan.

Salin keluaran ke `bukti/e0b1_logtest_20261213.txt` + `.sha256`. Jangan mengetik ulang baris masukan.

---

## 6. Restart manager — HANYA dengan persetujuan tertulis

```bash
# JANGAN jalankan tanpa persetujuan Supervisor.
sudo systemctl restart wazuh-manager
sleep 5
systemctl is-active wazuh-manager
sudo /var/ossec/bin/wazuh-analysisd -t
```

Sesudah restart: ulangi logtest 5.c (opsional) dan catat alert baru. Bila manager gagal aktif → pemulihan bagian 7 **segera**, lalu restart pemulihan **hanya dengan persetujuan**.

---

## 7. Pemulihan ke default (memindahkan, bukan menghapus)

```bash
sudo mv /var/ossec/etc/rules/local_rules.xml \
        /var/ossec/etc/rules/local_rules.xml.e0b1_$(date +%Y%m%dT%H%M%S)
sudo sha256sum /var/ossec/etc/rules/local_rules.xml.e0b1_* /var/ossec/etc/rules/local_rules.xml.disabled
# backup .e0b1_* harus 97f5ad18…c560
# .disabled harus TETAP 6f775df4…30db
sudo /var/ossec/bin/wazuh-analysisd -t
```

Restart untuk benar-benar kembali ke default **hanya dengan persetujuan**:

```bash
# JANGAN jalankan tanpa persetujuan.
sudo systemctl restart wazuh-manager
sleep 5
systemctl is-active wazuh-manager
```

**Larangan:** `rm` pada `local_rules.xml`, `.disabled`, atau backup; menimpa `.disabled`; `truncate` log.

---

## 8. Catatan deviasi bertanggal (wajib diisi)

Simpan di `bukti/langkahB_e0b1_20261213.txt` dan laporkan ke Pembimbing:

```
### Deviasi 2026-12-13 — Langkah B E0b-1
- Persetujuan Supervisor: <waktu, kanal, isi izin>
- PRE: local_rules.xml TIDAK ADA; .disabled=6f775df4…30db; ossec.conf=b1ec87f4…8b36; analysisd -t=OK; manager=active
- Transfer: sha256=97f5ad18…c560 (host) = <hash di manager>
- Install: local_rules.xml sha256=97f5ad18…c560; .disabled tetap 6f775df4…30db
- analysisd -t (sebelum restart): <OK/GAGAL + keluaran>
- Logtest: input 8 baris SYSCALL sha256=<...>; 100310=<n>/8; 100311=<menyala/tidak, alasan>
- Restart: <waktu>; status=<active/gagal>
- POST: local_rules.xml=97f5ad18…c560; .disabled=6f775df4…30db; ossec.conf=b1ec87f4…8b36
- Pemulihan: mv -> local_rules.xml.e0b1_<ts> (sha256=97f5ad18…c560); analysisd -t=OK; restart <waktu>
- Status akhir: default (local_rules.xml tidak ada); tidak ada perubahan permanen; .disabled tidak tersentuh
```

---

## 9. Kondisi batal otomatis

1. Hash mana pun tidak cocok dengan §0.
2. `analysisd -t` gagal.
3. `local_rules.xml.disabled` berubah (hash/mtime).
4. Butuh restart tetapi persetujuan belum ada.
5. Logtest memaksa penyesuaian ambang agar “cocok” — **dilarang**; catat sebagai hasil negatif.

Bila batal: jalankan §7, catat, dan **jangan** melanjutkan ke ronde apa pun.
