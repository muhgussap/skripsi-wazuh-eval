#!/bin/bash
# t1059_execution_v2.sh — jalankan DI TARGET SERVER
# Skenario T1059.004 (Command and Scripting Interpreter: Bash), 10 iterasi.
#
# Dua mode (pilih lewat variabel MODE):
#   MODE=art    (default) : via Invoke-AtomicTest (pwsh) — konsisten dengan
#                           metodologi Atomic Red Team di dokumentasi Anda.
#                           WAJIB isi ART_TEST_NUM di bawah dulu.
#   MODE=manual           : fallback deterministik tanpa ART (bash langsung,
#                           3 execve per iterasi). Bila terpaksa dipakai,
#                           CATAT di jurnal: alasan, durasi, dan perintahnya.
#
# Aturan main (Runbook Bagian E):
#   - Jalankan SETELAH `sudo systemctl restart wazuh-manager` + jeda 60 detik
#     (flush state frequency), TIDAK bersamaan fase lain.
#   - Setelah selesai: restart manager lagi sebelum Fase 4 (T1046).
#   - Ekspektasi BASELINE (ruleset default): 0 alert >= level 5 → FN 10/10.
#     Itu TEMUAN sah (celah coverage), bukan kegagalan skrip — jangan menambah
#     custom rule apa pun di fase ini.
#   - Marker: TEST-T1059.004-iter<i>-START/END via logger (ground truth utk
#     analyze_wazuh_eval.py). Log eksekusi ISO 8601 + output per iterasi
#     disimpan di LOGDIR sebagai bukti eksekusi.

MODE="${MODE:-art}"
ART_TEST_NUM=""    # <WAJIB diisi untuk MODE=art> nomor test hasil -ShowDetails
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
# KRITIS: journald TIDAK mengandung pesan audit (auditd mengonsumsinya ke file).
# Tanpa blok ini, FN T1059 Anda adalah artefak telemetri yang hilang,
# BUKAN celah ruleset — dan baseline Anda tidak bisa mengklaim itu.
if ! $SUDO grep -q "<location>/var/log/audit/audit.log" /var/ossec/etc/ossec.conf 2>/dev/null; then
  echo "[PERINGATAN PENTING] Wazuh agent TIDAK membaca /var/log/audit/audit.log."
  echo "Tambahkan di /var/ossec/etc/ossec.conf, sebelum </ossec_config>:"
  echo "  <localfile>"
  echo "    <log_format>audit</log_format>"
  echo "    <location>/var/log/audit/audit.log</location>"
  echo "  </localfile>"
  echo "lalu: sudo systemctl restart wazuh-agent"
  echo "Ini instrumen lab (setara iptables LOG di Bagian C) — ruleset tidak"
  echo "berubah, klaim 'baseline default murni' tetap berlaku."
  exit 1
fi

# --- guard 3: prasyarat sesuai mode ---
if [ "$MODE" = "art" ]; then
  if ! command -v pwsh >/dev/null 2>&1; then
    echo "[GAGAL] pwsh tidak terpasang. Fallback: MODE=manual $0"
    exit 1
  fi
  if [ -z "$ART_TEST_NUM" ]; then
    echo "[GAGAL] ART_TEST_NUM belum diisi. Lihat daftar test yang tersedia:"
    echo '  pwsh -Command "Invoke-AtomicTest T1059.004 -ShowDetails"'
    echo "Pilih test yang mengeksekusi bash/sh, lalu isi ART_TEST_NUM di atas."
    exit 1
  fi
  if ! pwsh -Command "if (-not (Get-Command Invoke-AtomicTest -ErrorAction SilentlyContinue)) { exit 1 }" >/dev/null 2>&1; then
    echo "[GAGAL] modul Invoke-AtomicTest tidak termuat di pwsh."
    echo "Import modulnya dulu (Import-Module InvokeAtomicTest), atau fallback:"
    echo "  MODE=manual $0"
    exit 1
  fi
else
  # bersihkan sisa marker manual dari run sebelumnya
  rm -f /tmp/t1059_marker_* 2>/dev/null
fi

mkdir -p "$LOGDIR"

# Baseline jumlah execve sebelum fase (untuk selisih di akhir)
EXECVE_START=$($SUDO grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo 0)

# --- satu iterasi serangan ---
run_attack_once() {
  local i="$1"
  if [ "$MODE" = "art" ]; then
    pwsh -Command "Invoke-AtomicTest T1059.004 -TestNumbers $ART_TEST_NUM" \
      > "$LOGDIR/iter$i.out" 2>&1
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

  # Jeda penutup jendela: alert hasil pemrosesan event terakhir (atau sisa
  # proses ART) dapat tercatat 1-2 detik setelah perintah terakhir; tanpa
  # jeda ini alert penutup jatuh di luar jendela -> "tak teratribusi".
  # Konsisten dengan jeda penutup di benign_workload & t1110 (gladi bersih).
  sleep 3

  logger "TEST-T1059.004-iter$i-END"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i END rc=$RC" >> "$LOGDIR/eksekusi.log"
  if [ "$RC" -ne 0 ]; then
    echo "[PERINGATAN] iterasi $i rc=$RC — periksa $LOGDIR/iter$i.out"
  fi
  echo "Iterasi ke-$i selesai (rc=$RC)."
  sleep 5
done

# --- verifikasi cepat (tanda berhasil) ---
EXECVE_END=$($SUDO grep -c "type=EXECVE" /var/log/audit/audit.log 2>/dev/null || echo "?")
echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi       : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
if [ "$EXECVE_END" = "?" ]; then
  echo "2) EXECVE di audit.log: tidak terbaca (jalankan ulang dengan hak sudo)"
else
  echo "2) 'type=EXECVE' bertambah: $((EXECVE_END - EXECVE_START))"
  if [ "$MODE" = "manual" ]; then
  echo "   (ekspektasi >= 30 — 3 execve x 10 iterasi)"
  else
  echo "   (ekspektasi >= $ITER — minimal 1 per iterasi, tergantung isi test;"
  echo "    angka besar wajar karena satu atomic test bisa memanggil banyak perintah)"
  fi
fi
echo "3) Output per iterasi : $LOGDIR/iter*.out — mode=art: pastikan TIDAK berisi"
echo "   error/exception Invoke-AtomicTest; mode=manual: harus kosong/tnp error."
echo "4) Marker run ini (ekspor resmi via journalctl, Runbook E-6):"
echo "   sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'TEST-T1059.004-iter'"
echo
echo "Ingat: ekspektasi baseline = FN (temuan coverage gap). Custom rule T1059"
echo "hanya dibuat di FASE TUNING, setelah angka baseline terkunci."
echo "Setelah fase ini: restart wazuh-manager, lalu lanjut Fase 4 (T1046)."
