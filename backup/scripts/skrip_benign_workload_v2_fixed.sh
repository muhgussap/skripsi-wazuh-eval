#!/bin/bash
# benign_workload_v2.sh — jalankan DI TARGET SERVER
# Skenario BENIGN (Aktivitas Administrator Normal + Near-Miss Autentikasi), 10 iterasi.
# Perbaikan:
#   - Jeda penutup `sleep 3` tepat sebelum marker END agar konsisten dengan ketiga fase serangan
#     dan mencegah alert penutup jatuh di luar jendela iterasi.

ITER=10
LOGDIR="$HOME/hasil_eksperimen/benign"
SSH_TARGET="127.0.0.1"
ADMIN_USER="$USER"

if ! command -v logger >/dev/null 2>&1; then
  echo "[GAGAL] perintah logger tidak tersedia (paket bsdutils)."; exit 1
fi
if ! command -v sshpass >/dev/null 2>&1; then
  echo "[INFO] sshpass tidak terpasang; simulasi near-miss menggunakan ssh BatchMode/expect fallback."
fi

mkdir -p "$LOGDIR"

run_benign_once() {
  local i="$1"
  {
    # 1. Aktivitas pemantauan sistem rutin oleh administrator
    uname -a
    uptime
    df -h
    free -m
    ps aux | head -n 20
    ls -la /var/log /etc/ssh

    # 2. Simulasi near-miss autentikasi sah (2x salah ketik password sebelum login normal)
    if command -v sshpass >/dev/null 2>&1; then
      sshpass -p "salah_ketik_1" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 "$ADMIN_USER@$SSH_TARGET" "exit" 2>/dev/null || true
      sleep 2
      sshpass -p "salah_ketik_2" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 "$ADMIN_USER@$SSH_TARGET" "exit" 2>/dev/null || true
      sleep 2
    else
      ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o ConnectTimeout=5 "invalid_typo_user@$SSH_TARGET" "exit" 2>/dev/null || true
      sleep 2
      ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o ConnectTimeout=5 "invalid_typo_user@$SSH_TARGET" "exit" 2>/dev/null || true
      sleep 2
    fi

    # 3. Aktivitas baca berkas konfigurasi & pengecekan layanan
    systemctl is-active ssh || systemctl is-active sshd || true
    cat /etc/os-release
  } > "$LOGDIR/iter$i.out" 2>&1
}

for i in $(seq 1 "$ITER"); do
  echo "=========================================="
  echo "Menjalankan BENIGN Workload (Iterasi ke-$i)"
  echo "=========================================="
  logger "BENIGN-iter$i-START"
  echo "$(date --iso-8601=seconds) iter=$i START" >> "$LOGDIR/eksekusi.log"

  run_benign_once "$i"

  # Jeda penutup jendela agar alert pemrosesan terakhir tercatat di dalam marker END
  sleep 3

  logger "BENIGN-iter$i-END"
  echo "$(date --iso-8601=seconds) iter=$i END" >> "$LOGDIR/eksekusi.log"
  echo "Iterasi Benign ke-$i selesai."
  sleep 35
done

echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
echo "2) Marker run   : sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'BENIGN-iter'"