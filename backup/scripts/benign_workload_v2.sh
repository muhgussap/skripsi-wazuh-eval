#!/bin/bash
# benign_workload_v2.sh — jalankan DI TARGET SERVER
# Desain: 10 iterasi, tiga kategori aktivitas yang TERPISAH agar FP bisa
# diklasifikasi per kategori (sesuai taksonomi skripsi):
#   A. Kontrol normal        : ping, uptime, df, free, ps aux
#      (ps aux SENGAJA dipertahankan: pemicu FP rule 92604 — kategori
#       "ambiguitas semantik", target tuning fase berikutnya)
#   B. Near-miss autentikasi : user SAH salah password 2x lalu login sukses
#      (pemicu FP rule 5710/5760 level 5 — kategori near-miss)
#   C. Login sah             : ssh sukses
#      (rule 40112 hanya boleh menyala di sini bila memang ada state sisa —
#       karena tiap fase diawali restart wazuh-manager, ini jadi pengukuran bersih)
# Interval 35 detik antar iterasi: menjaga akumulasi failed login TETAP DI BAWAH
# ambang frequency rule 5712/40112 supaya kategori FP tidak tercampur.
# JANGAN menaikkan jumlah percobaan gagal per iterasi tanpa menghitung ulang.

MANAGER_IP="192.168.56.10"    # <GANTI> IP host-only Wazuh Manager (cek: ip -4 addr)
TARGET_USER="targetuser"
TARGET_PASS="User@170804"

for i in {1..10}; do
  echo "=========================================="
  echo "Iterasi Normal ke-$i"
  echo "=========================================="
  logger "BENIGN-iter$i-START"

  # A: kontrol normal
  ping -c 3 "$MANAGER_IP" > /dev/null 2>&1
  uptime > /dev/null
  df -h > /dev/null
  free -m > /dev/null
  ps aux > /dev/null

  # B: near-miss autentikasi (2 gagal — di bawah ambang frequency)
  for p in "SalahPass1" "SalahPass2"; do
    sshpass -p "$p" ssh -o StrictHostKeyChecking=no -o PubkeyAuthentication=no \
      "$TARGET_USER@127.0.0.1" "true" > /dev/null 2>&1
  done

  # C: login sah
  sshpass -p "$TARGET_PASS" ssh -o StrictHostKeyChecking=no \
    "$TARGET_USER@127.0.0.1" "whoami; hostname" > /dev/null 2>&1

  logger "BENIGN-iter$i-END"
  echo "Iterasi ke-$i selesai."
  sleep 35
done
