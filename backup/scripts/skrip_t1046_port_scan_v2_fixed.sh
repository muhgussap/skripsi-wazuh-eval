#!/bin/bash
# t1046_portscan_v2.sh — jalankan DI TARGET SERVER
# Skenario T1046 (Network Service Scanning, MITRE ATT&CK), 10 iterasi.
# Perbaikan:
#   - Import-Module Invoke-AtomicRedTeam.psd1 diterapkan pada guard & eksekusi.
#   - Tes #12 dijalankan dengan -InputArgs @{'host'='192.168.56.20'; 'port_range'='1-1024'}.
#   - Jeda penutup `sleep 3` sebelum marker END.

MODE="${MODE:-art}"
ART_TEST_NUM="12"
ART_MODULE="$HOME/AtomicRedTeam/invoke-atomicredteam/Invoke-AtomicRedTeam.psd1"
ITER=10
TARGET_IP="192.168.56.20"
PORTS="1-1024"
LOGDIR="$HOME/hasil_eksperimen/t1046"

SUDO=""
command -v sudo >/dev/null 2>&1 && SUDO="sudo"

# --- guard 1: nmap ---
if ! command -v nmap >/dev/null 2>&1; then
  echo "[GAGAL] nmap tidak terpasang. Jalankan: sudo apt install -y nmap"; exit 1
fi

# --- guard 2: rule telemetri iptables harus ADA dan TIDAK DUPLIKAT ---
RULE_COUNT=$($SUDO iptables-save 2>/dev/null | grep -c "IPT-SCAN-IN")
if [ "$RULE_COUNT" -ne 1 ]; then
  echo "[GAGAL] rule LOG 'IPT-SCAN-IN' ditemukan $RULE_COUNT kali (harus tepat 1)."
  exit 1
fi

# --- guard 3: prasyarat mode art ---
if [ "$MODE" = "art" ]; then
  if ! command -v pwsh >/dev/null 2>&1; then
    echo "[GAGAL] pwsh tidak terpasang. Fallback: MODE=manual $0"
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
fi

mkdir -p "$LOGDIR"

SCAN_START=$($SUDO grep -c "IPT-SCAN-IN" /var/log/kern.log 2>/dev/null \
  || $SUDO journalctl -k --since "7 days ago" 2>/dev/null | grep -c "IPT-SCAN-IN" \
  || echo 0)

# --- satu iterasi serangan ---
run_attack_once() {
  local i="$1"
  if [ "$MODE" = "art" ]; then
    pwsh -NoProfile -Command "
      Import-Module '$ART_MODULE'
      Invoke-AtomicTest T1046 -TestNumbers $ART_TEST_NUM -InputArgs @{'host'='$TARGET_IP'; 'port_range'='$PORTS'} -Confirm:\$false
    " > "$LOGDIR/iter$i.out" 2>&1
    return $?
  fi
  nmap -sT -p "$PORTS" "$TARGET_IP" > "$LOGDIR/iter$i.out" 2>&1
  return $?
}

for i in $(seq 1 "$ITER"); do
  echo "=========================================="
  echo "Menjalankan T1046 Port Scan (Iterasi ke-$i) [mode=$MODE]"
  echo "=========================================="
  logger "TEST-T1046-iter$i-START"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i START" >> "$LOGDIR/eksekusi.log"

  run_attack_once "$i"
  RC=$?

  # Jeda penutup jendela: paket terakhir + pemrosesan log kernel dapat tercatat
  # 1-2 detik setelah nmap/ART selesai; konsisten dengan 3 fase lain.
  sleep 3

  logger "TEST-T1046-iter$i-END"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i END rc=$RC" >> "$LOGDIR/eksekusi.log"
  if [ "$RC" -ne 0 ]; then
    echo "[PERINGATAN] iterasi $i rc=$RC — periksa $LOGDIR/iter$i.out"
  fi
  echo "Iterasi ke-$i selesai (rc=$RC)."
  sleep 5
done

SCAN_END=$($SUDO grep -c "IPT-SCAN-IN" /var/log/kern.log 2>/dev/null \
  || $SUDO journalctl -k --since "7 days ago" 2>/dev/null | grep -c "IPT-SCAN-IN" \
  || echo 0)
echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi       : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
echo "2) 'IPT-SCAN-IN' bertambah: $((SCAN_END - SCAN_START))"
echo "3) Output per iterasi : $LOGDIR/iter*.out — pastikan targetnya $TARGET_IP"
echo "4) Marker run ini (ekspor resmi via journalctl):"
echo "   sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'TEST-T1046-iter'"