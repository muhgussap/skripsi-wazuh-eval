#!/bin/bash
# t1110_bruteforce_v2.sh — jalankan DI TARGET SERVER
# Skenario T1110.001 (SSH Brute Force, MITRE ATT&CK), 10 iterasi x 5 kredensial.
# Konsisten dengan benign_workload_v2.sh:
#   - Marker per iterasi "TEST-T1110.001-iter<i>-START/END" via logger —
#     inilah ground truth yang dibaca analyze_wazuh_eval.py untuk atribusi jendela.
#   - Log eksekusi per iterasi (dengan timestamp ISO 8601) ke $LOGDIR —
#     bukti eksekusi untuk jurnal eksperimen & lampiran skripsi.
#   - Guard sederhana: berhenti dini bila prasyarat tidak terpenuhi.
# Aturan main (Runbook Bagian E):
#   - Jalankan SETELAH `sudo systemctl restart wazuh-manager` + jeda 60 detik
#     (flush state frequency), TIDAK bersamaan fase lain.
#   - Desain beban: 5 password x 10 iterasi = ±50 percobaan gagal — cukup
#     memicu rule per-event (5503/5760) DAN rule frequency (5551/5763).
#     JANGAN mengubah jumlah kredensial/iterasi tanpa mencatat alasannya:
#     itu mengubah distribusi kejadian per jendela waktu (dampak ke ambang).

WORDLIST="/tmp/passwords.txt"
LOGDIR="$HOME/hasil_eksperimen/t1110"
ITER=10
HYDRA_TARGET="ssh://127.0.0.1"
HYDRA_USER="root"
HYDRA_THREADS="4"

# --- guard ---
if ! command -v hydra >/dev/null 2>&1; then
  echo "[GAGAL] hydra tidak terpasang. Jalankan: sudo apt install -y hydra"; exit 1
fi
if ! command -v logger >/dev/null 2>&1; then
  echo "[GAGAL] perintah logger tidak tersedia (paket bsdutils)."; exit 1
fi
mkdir -p "$LOGDIR"

# Wordlist FIXED — sama persis setiap run (reprodusibilitas)
printf "admin\n123456\npassword\nroot\nqwerty\n" > "$WORDLIST"

# Baseline jumlah kejadian gagal sebelum fase (untuk selisih di akhir)
FAILED_START=$(sudo -n grep -c "Failed password" /var/log/auth.log 2>/dev/null || echo 0)

for i in $(seq 1 "$ITER"); do
  echo "=========================================="
  echo "Menjalankan T1110.001 Brute Force (Iterasi ke-$i)"
  echo "=========================================="
  logger "TEST-T1110.001-iter$i-START"
  echo "$(date --iso-8601=seconds) iter=$i START" >> "$LOGDIR/eksekusi.log"

  # -I : abaikan file restore hydra ; -t 4 : 4 thread paralel (sama dgn desain awal)
  hydra -l "$HYDRA_USER" -P "$WORDLIST" "$HYDRA_TARGET" -I -t "$HYDRA_THREADS" \
    > "$LOGDIR/iter$i.out" 2>&1

  # Jeda penutup jendela: event sisa thread paralel hydra + penutupan sesi SSH
  # dapat terlog 1-2 detik SETELAH perintah terakhir; tanpa jeda ini alert
  # penutup jatuh di luar jendela -> "tak teratribusi". (Hasil gladi bersih.)
  sleep 3

  logger "TEST-T1110.001-iter$i-END"
  echo "$(date --iso-8601=seconds) iter=$i END" >> "$LOGDIR/eksekusi.log"
  echo "Iterasi ke-$i selesai."
  sleep 5
done

# --- verifikasi cepat (tanda berhasil) ---
FAILED_END=$(sudo -n grep -c "Failed password" /var/log/auth.log 2>/dev/null || echo "?")
echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi per iterasi : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
echo "2) 'Failed password' bertambah: $((FAILED_END - FAILED_START))  (ekspektasi ≈ 50)"
echo "3) Output hydra per iterasi : $LOGDIR/iter*.out (semua harus berisi kegagalan, tanpa 'valid')"
echo "4) Marker run ini (ekspor resmi via journalctl, lihat Runbook E-6):"
echo "   sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'TEST-T1110.001-iter'"
echo
echo "Jika (2) jauh di bawah ekspektasi: cek sshd mengizinkan password auth utk root,"
echo "dan cek hydra tidak diblokir (lihat iter*.out)."
echo "Setelah selesai: snapshot alerts + markers sesuai Runbook Bagian E langkah 6."
