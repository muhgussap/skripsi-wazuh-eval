#!/bin/bash
# t1059_exec_v2.sh — jalankan DI TARGET SERVER (target-server-01)
# Skenario T1059.004 (Command and Scripting Interpreter: Unix Shell), 10 iterasi.
# Menggunakan Atomic Red Team (Test #1, #5, #9, #11 — offline & non-root)
# agar menghasilkan jejak auditd (type=EXECVE) yang konsisten di tiap iterasi.

LOGDIR="$HOME/hasil_eksperimen/t1059"
ITER=10
ART_MODULE="$HOME/AtomicRedTeam/invoke-atomicredteam/Invoke-AtomicRedTeam.psd1"

# --- guard ---
if ! command -v pwsh >/dev/null 2>&1; then
  echo "[GAGAL] pwsh (PowerShell) tidak terpasang."; exit 1
fi
if [ ! -f "$ART_MODULE" ]; then
  echo "[GAGAL] Modul AtomicRedTeam tidak ditemukan di $ART_MODULE"; exit 1
fi
if ! command -v logger >/dev/null 2>&1; then
  echo "[GAGAL] perintah logger tidak tersedia."; exit 1
fi
mkdir -p "$LOGDIR"

EXECVE_START=$(sudo grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo 0)

for i in $(seq 1 "$ITER"); do
  echo "=========================================="
  echo "Menjalankan T1059.004 Unix Shell (Iterasi ke-$i)"
  echo "=========================================="
  logger "TEST-T1059.004-iter$i-START"
  echo "$(date --iso-8601=seconds) iter=$i START" >> "$LOGDIR/eksekusi.log"

  # Jalankan Test #1 (override host ke 127.0.0.1 agar offline), #5, #9, dan #11 lalu cleanup
  pwsh -NoProfile -Command "
    Import-Module '$ART_MODULE'
    Invoke-AtomicTest T1059.004 -TestNumbers 1 -InputArgs @{'host'='127.0.0.1'} -Confirm:\$false
    Invoke-AtomicTest T1059.004 -TestNumbers 5,9,11 -Confirm:\$false
    Invoke-AtomicTest T1059.004 -TestNumbers 1,5,9,11 -Cleanup -Confirm:\$false
  " > "$LOGDIR/iter$i.out" 2>&1

  logger "TEST-T1059.004-iter$i-END"
  echo "$(date --iso-8601=seconds) iter=$i END" >> "$LOGDIR/eksekusi.log"
  echo "Iterasi ke-$i selesai."
  sleep 5
done

EXECVE_END=$(sudo grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo 0)

echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi per iterasi : $LOGDIR/eksekusi.log ($(wc -l < "$LOGDIR/eksekusi.log") baris, harus 20)"
echo "2) 'type=EXECVE' bertambah  : $((EXECVE_END - EXECVE_START)) event baru di /var/log/audit/audit.log"
echo "3) Output ART per iterasi   : cek $LOGDIR/iter*.out (pastikan tidak ada error modul)"