# INSTRUKSI_EKSEKUSI_K01.md — Perintah siap-tempel untuk verifikasi K-01

**Tanggal:** 1 Desember 2026 (dibuat **sebelum** ada data K-01).
**Dasar:** `PRAREGISTRASI_K01.md` v3 (commit `26200a8`).
**Pelaksana:** Peneliti, di `target-server-01` (192.168.56.20), user `targetuser`.
**Sifat:** mesin tidak punya akses VM. Semua perintah di sini **read-only** terhadap `/var/log/audit` dan `/etc/audit`.

---

## 0. Pembatas yang wajib dibaca dulu (jangan dilewati)

Keputusan Peneliti **A-5** (lihat `PRAREGISTRASI_K01.md` §10): dokumen pra-registrasi ini **tidak** memuat blok ukur untuk P1 dan P4, dan **tidak** memuat implementasi tabel kebenaran A-2. Karena itu:

> Keluaran K-01 **hanya sah** untuk pertanyaan *"apakah ada record audit di jendela 16:20:31–23:34 dan di jendela run T1059.004?"* —
> **bukan** untuk menilai P1/P2/P4 sebagaimana dirumuskan.

Bila nanti hasilnya dipakai mengusulkan `CLOSED`, kalimat di atas **wajib dikutip** di Bab IV.

---

## 1. Prasyarat (cek dulu, tanpa menyentuh apa pun)

Salin `skrip/verifikasi_k01_audit.sh` dan `skrip/tambalan_k01_audit.sh` ke `~/k01/` di target, lalu:

```bash
cd ~/k01
sha256sum verifikasi_k01_audit.sh tambalan_k01_audit.sh
```

**Harapan (beku, tidak boleh berbeda):**

| Berkas | sha256 |
|---|---|
| `verifikasi_k01_audit.sh` | `B91A5175E2159764BBFDC3AFC2F2076467A65C2E918C95409767195E76D415B1` |
| `tambalan_k01_audit.sh` | `5E33FCE49A8676536D88A5FDE1EB2A22DAA61E02A6DE5312EAAA259D4710909B` |

Bila berbeda → **berhenti**, jangan lanjut.

---

## 2. Langkah 1 — Gerbang zona waktu (gagal keras)

```bash
export LC_ALL=C
echo "zona  : $(date +%z)"
echo "epoch : $(date -d '2026-11-26 16:20:31' +%s)"
```

**Wajib:** `+0800` dan `1795681231`.

- Bila salah satu tidak cocok → **BERHENTI**. Semua batas jendela di pra-registrasi diturunkan dari basis `1795681231`; dengan zona lain, angka pembanding menjadi salah 8 jam (ini persis galat R-K01-01).

---

## 3. Langkah 2 — Buka berkas bukti + provenance

```bash
cd ~/k01
E="$PWD/K-01_2026-12-01.txt"
{
  echo "===== K-01 : BUKTI MENTAH ====="
  echo "waktu_mulai : $(date -Is)"
  echo "zona        : $(date +%z)"
  echo "hostname    : $(hostname)"
  echo "ip          : $(hostname -I)"
  echo "user        : $(id -un)"
  echo "uptime_sejak: $(uptime -s)"
  echo "kernel      : $(uname -sr)"
  echo "auditctl_v  : $(sudo auditctl -v 2>&1)"
  echo "--- sha256 skrip ---"
  sha256sum verifikasi_k01_audit.sh tambalan_k01_audit.sh
  echo "--- isi /var/log/audit (SEBELUM) ---"
  sudo ls -la /var/log/audit/
} 2>&1 | tee "$E"
```

---

## 4. Langkah 3 — Skrip beku v1 (jangan dimodifikasi)

```bash
sudo bash ~/k01/verifikasi_k01_audit.sh 2>&1 | sudo tee -a "$E"

sudo K01_LOG_DIR=/var/log/audit \
     K01_BACKUP_DIR="$HOME/hasil_eksperimen" \
     bash ~/k01/tambalan_k01_audit.sh 2>&1 | sudo tee -a "$E"
```

Dua catatan penting:

- `verifikasi_k01_audit.sh` dijalankan lebih dulu agar EXECVE hari ini (efek pengamat) tetap terpisah dari jendela 26 Nov.
- `tambalan_k01_audit.sh` memakai `BACKUP_DIR="${K01_BACKUP_DIR:-$HOME/hasil_eksperimen}"`. Di bawah `sudo`, `$HOME` bisa menjadi `/root` sehingga pembandingan cadangan akan melaporkan "hilang" secara **palsu**. Karena itu `K01_BACKUP_DIR` **wajib** diberikan eksplisit (sesuaikan bila letak cadangan bukan `~/hasil_eksperimen`).

---

## 5. Langkah 4 — Diagnostik penyebab (read-only, `PRAREGISTRASI_K01.md` §6)

```bash
{
  echo "===== BAGIAN 6 : DIAGNOSTIK PENYEBAB (read-only) ====="
  echo "--- 1) /proc/cmdline ---";            cat /proc/cmdline
  echo "--- 2) systemctl status auditd ---";  systemctl status auditd --no-pager -l
  echo "--- 3) journalctl --list-boots ---";  sudo journalctl --list-boots
  echo "--- 3b) auditd, boot sekarang ---";   sudo journalctl -u auditd -b --no-pager | tail -n 80
  echo "--- 4) augenrules --check ---";       sudo augenrules --check
  echo "--- 5) isi SELURUH rules ---"
  sudo bash -c 'ls -la /etc/audit/rules.d/ /etc/audit/audit.rules;
  for f in /etc/audit/rules.d/*.rules /etc/audit/audit.rules; do
    [ -f "$f" ] || continue; echo "===== $f"; cat "$f";
  done'
  echo "--- 6) auditctl -l ---";              sudo auditctl -l
  echo "--- 6b) auditctl -s (SESUDAH) ---";   sudo auditctl -s
} 2>&1 | sudo tee -a "$E"
```

Catatan: `journalctl -b` mencakup **boot sekarang**, bukan 26 Nov. Bila `--list-boots` menunjukkan boot 26 Nov, ulangi dengan `-b <indeks>`; bila journald tidak persisten, ketiadaan entri itu **netral**, bukan bantahan.

---

## 6. Langkah 5 — Tutup berkas + hash

```bash
{
  echo "waktu_selesai: $(date -Is)"
  echo "===== SELESAI ====="
} 2>&1 | sudo tee -a "$E"

sudo sha256sum "$E" | tee "$E.sha256"
sudo chown "$(id -un)" "$E" "$E.sha256"
```

Salin **kedua** berkas ke repo: `bukti/K-01_2026-12-01.txt` dan `bukti/K-01_2026-12-01.txt.sha256`.

---

## 7. Larangan selama eksekusi

1. **Jangan** `auditctl -e 0` / `auditctl -e 1` / `auditctl -e 2`.
2. **Jangan** `augenrules --load`, `systemctl restart auditd`, atau reboot VM di antara langkah 2–5 — itu mengubah state yang sedang diukur.
3. **Jangan** `truncate`, `rm`, `service auditd stop`.
4. **Jangan** menjalankan ulang skrip dengan `K01_LOG_DIR` diarahkan ke log asli yang berbeda.
5. **Jangan** menyunting keluaran. Bila ada baris aneh, biarkan; jelaskan di catatan terpisah.

---

## 8. Setelah data ada (bukan tugas Peneliti)

| Langkah | Pemilik | Berkas |
|---|---|---|
| Uji validitas atas data mentah | Reviewer | `catatan/review_<tgl>_k01_data.md` |
| Usul penutupan K-01 | Reviewer | berkas yang sama |
| Naik status di ledger | Pembimbing | `LEDGER.md` |

K-01 **tidak** naik status tanpa **kedua** jalur itu.
