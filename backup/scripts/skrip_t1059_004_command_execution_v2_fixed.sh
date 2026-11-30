#!/bin/bash
# t1059_execution_v2.sh — jalankan DI TARGET SERVER
# Skenario T1059.004 (Command and Scripting Interpreter: Bash), 10 iterasi.
# Perbaikan:
#   - ART_TEST_NUM diisi "1,5,9,11" (sub-tes offline terverifikasi).
#   - Import-Module Invoke-AtomicRedTeam.psd1 diterapkan pada guard & eksekusi.
#   - Tes #1 dijalankan dengan -InputArgs @{'host'='127.0.0.1'} dan disertai -Cleanup.
#   - Jeda penutup `sleep 3` sebelum marker END.

MODE="${MODE:-art}"
ART_TEST_NUM="1,5,9,11"
ART_MODULE="$HOME/AtomicRedTeam/invoke-atomicredteam/Invoke-AtomicRedTeam.psd1"
ITER=10
LOGDIR="$HOME/hasil_eksperimen/t1059"

SUDO=""
command -v sudo >/dev/null 2>&1 && SUDO="sudo"

# --- guard 1: auditd (sumber telemetri execve) ---
if ! systemctl is-active --quiet auditd; then
  echo "[GAGAL] auditd tidak aktif — execve tidak dicatat sama sekali."
  echo "Perbaiki dulu: sudo systemctl enable --now auditd"
  exit 1
fi

# --- guard 2: Wazuh agent harus MEMBACA audit.log ---
if ! $SUDO grep -q "<location>/var/log/audit/audit.log" /var/ossec/etc/ossec.conf 2>/dev/null; then
  echo "[PERINGATAN PENTING] Wazuh agent TIDAK membaca /var/log/audit/audit.log."
  echo "Tambahkan di /var/ossec/etc/ossec.conf, sebelum </ossec_config>:"
  echo "  <localfile>"
  echo "    <log_format>audit</log_format>"
  echo "    <location>/var/log/audit/audit.log</location>"
  echo "  </localfile>"
  echo "lalu: sudo systemctl restart wazuh-agent"
  exit 1
fi

# --- guard 3: prasyarat sesuai mode ---
if [ "$MODE" = "art" ]; then
  if ! command -v pwsh >/dev/null 2>&1; then
    echo "[GAGAL] pwsh tidak terpasang. Fallback: MODE=manual $0"
    exit 1
  fi
  if [ -z "$ART_TEST_NUM" ]; then
    echo "[GAGAL] ART_TEST_NUM belum diisi."
    exit 1
  fi
  if [ ! -f "$ART_MODULE" ]; then
    echo "[GAGAL] File modul tidak ditemukan di $ART_MODULE"
    exit 1
  fi
  if ! pwsh -NoProfile -Command "Import-Module '$ART_MODULE'; if (-not (Get-Command Invoke-AtomicTest -ErrorAction SilentlyContinue)) { exit 1 }" >/dev/null 2>&1; then
    echo "[GAGAL] modul Invoke-AtomicTest gagal dimuat di pwsh."
    exit 1
  fi
else
  rm -f /tmp/t1059_marker_* 2>/dev/null
fi

mkdir -p "$LOGDIR"

# Baseline jumlah execve sebelum fase (untuk selisih di akhir)
EXECVE_START=$($SUDO grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo 0)

# --- satu iterasi serangan ---
run_attack_once() {
  local i="$1"
  if [ "$MODE" = "art" ]; then
    pwsh -NoProfile -Command "
      Import-Module '$ART_MODULE'
      Invoke-AtomicTest T1059.004 -TestNumbers 1 -InputArgs @{'host'='127.0.0.1'} -Confirm:\$false
      Invoke-AtomicTest T1059.004 -TestNumbers 5,9,11 -Confirm:\$false
      Invoke-AtomicTest T1059.004 -TestNumbers $ART_TEST_NUM -Cleanup -Confirm:\$false
    " > "$LOGDIR/iter$i.out" 2>&1
    return $?
  fi
  {
    sh -c "/usr/bin/id > /dev/null"
    sh -c "/usr/bin/whoami > /dev/null"
    bash -c "printf 'T1059.004-iter%s\n' '$i' > /tmp/t1059_marker_$i"
  } > "$LOGDIR/iter$i.out" 2>&1
  return $?
}

for i in $(seq 1 "$ITER"); do
  echo "=========================================="
  echo "Menjalankan T1059.004 Command Execution (Iterasi ke-$i) [mode=$MODE]"
  echo "=========================================="
  logger "TEST-T1059.004-iter$i-START"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i START" >> "$LOGDIR/eksekusi.log"

  run_attack_once "$i"
  RC=$?

  # Jeda penutup jendela agar alert penutup tidak jatuh di luar marker END
  sleep 3

  logger "TEST-T1059.004-iter$i-END"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i END rc=$RC" >> "$LOGDIR/eksekusi.log"
  if [ "$RC" -ne 0 ]; then
    echo "[PERINGATAN] iterasi $i rc=$RC — periksa $LOGDIR/iter$i.out"
  fi
  echo "Iterasi ke-$i selesai (rc=$RC)."
  sleep 5
done

# --- verifikasi cepat ---
EXECVE_END=$($SUDO grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo 0)
echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi       : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
echo "2) 'type=EXECVE' bertambah: $((EXECVE_END - EXECVE_START)) (ekspektasi >= $ITER)"
echo "3) Output per iterasi : $LOGDIR/iter*.out — pastikan TIDAK berisi error Invoke-AtomicTest"
echo "4) Marker run ini (ekspor resmi via journalctl):"
echo "   sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'TEST-T1059.004-iter'"