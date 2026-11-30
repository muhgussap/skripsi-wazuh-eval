#!/bin/bash
# t1046_portscan_v2.sh — jalankan DI TARGET SERVER
# Skenario T1046 (Network Service Scanning, MITRE ATT&CK), 10 iterasi.
#
# Dua mode (pilih lewat variabel MODE):
#   MODE=art      (default) : via Invoke-AtomicTest (pwsh) — konsisten dengan
#                             gladi bersih Anda (ART T1046, test #12).
#   MODE=manual             : fallback deterministik tanpa ART (nmap langsung,
#                             -sT -p 1-1024 ke IP sendiri). Bila terpaksa
#                             dipakai, CATAT di jurnal: alasan & parameternya.
#
# Aturan main (Runbook Bagian E):
#   - Jalankan SETELAH `sudo systemctl restart wazuh-manager` + jeda 60 detik.
#   - Fase TERAKHIR dalam sehari (benign -> T1110 -> T1059 -> T1046).
#   - local_rules.xml TETAP .disabled saat baseline: ekspektasi FN 10/10
#     (event IPT-SCAN-IN terkumpul di level rendah, ruleset default tidak
#     mengangkatnya -> celah coverage). Deteksi custom (100211) = fase tuning.
#   - Target scan: IP HOST-ONLY TARGET SENDIRI (192.168.56.20), bukan manager —
#     agar paket terlihat di chain INPUT target tempat rule LOG terpasang.
#   - Marker: TEST-T1046-iter<i>-START/END via logger (ground truth untuk
#     analyze_wazuh_eval.py; tanpa sub-teknik — kompatibel --strict-mitre).

MODE="${MODE:-art}"
ART_TEST_NUM="12"   # nomor test ART (konfirmasi via -ShowDetails; #12 dipakai gladi bersih)
ITER=10
TARGET_IP="192.168.56.20"   # IP host-only target sendiri (cek: ip -4 addr)
PORTS="1-1024"              # HARUS mencakup rentang rule iptables (1:21,23:1024)
LOGDIR="$HOME/hasil_eksperimen/t1046"

# --- guard 1: nmap (dipakai mode manual & verifikasi) ---
if ! command -v nmap >/dev/null 2>&1; then
  echo "[GAGAL] nmap tidak terpasang. Jalankan: sudo apt install -y nmap"; exit 1
fi

# --- guard 2: rule telemetri iptables harus ADA dan TIDAK DUPLIKAT ---
RULE_COUNT=$(sudo iptables-save 2>/dev/null | grep -c "IPT-SCAN-IN")
if [ "$RULE_COUNT" -ne 1 ]; then
  echo "[GAGAL] rule LOG 'IPT-SCAN-IN' ditemukan $RULE_COUNT kali (harus tepat 1)."
  echo "Perbaiki: sudo iptables -L INPUT --line-numbers -n | grep IPT-SCAN-IN"
  echo "hapus duplikat (iptables -D INPUT <nomor>), lalu sudo netfilter-persistent save"
  exit 1
fi

# --- guard 3: prasyarat mode art ---
if [ "$MODE" = "art" ]; then
  if ! command -v pwsh >/dev/null 2>&1; then
    echo "[GAGAL] pwsh tidak terpasang. Fallback: MODE=manual $0"
    exit 1
  fi
  if ! pwsh -Command "if (-not (Get-Command Invoke-AtomicTest -ErrorAction SilentlyContinue)) { exit 1 }" >/dev/null 2>&1; then
    echo "[GAGAL] modul Invoke-AtomicTest tidak termuat di pwsh."
    echo "Import modulnya dulu, atau fallback: MODE=manual $0"
    exit 1
  fi
fi

mkdir -p "$LOGDIR"

# Baseline jumlah event IPT-SCAN-IN sebelum fase (untuk selisih di akhir)
SCAN_START=$(sudo -n grep -c "IPT-SCAN-IN" /var/log/kern.log 2>/dev/null \
  || sudo -n journalctl -k --since "7 days ago" 2>/dev/null | grep -c "IPT-SCAN-IN" \
  || echo 0)

# --- satu iterasi serangan ---
run_attack_once() {
  local i="$1"
  if [ "$MODE" = "art" ]; then
    pwsh -Command "Invoke-AtomicTest T1046 -TestNumbers $ART_TEST_NUM" \
      > "$LOGDIR/iter$i.out" 2>&1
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
  # 1-2 detik setelah nmap/ART selesai; konsisten dengan 3 fase lain (gladi bersih).
  sleep 3

  logger "TEST-T1046-iter$i-END"
  echo "$(date --iso-8601=seconds) mode=$MODE iter=$i END rc=$RC" >> "$LOGDIR/eksekusi.log"
  if [ "$RC" -ne 0 ]; then
    echo "[PERINGATAN] iterasi $i rc=$RC — periksa $LOGDIR/iter$i.out"
  fi
  echo "Iterasi ke-$i selesai (rc=$RC)."
  sleep 5
done

# --- verifikasi cepat (tanda berhasil) ---
SCAN_END=$(sudo -n grep -c "IPT-SCAN-IN" /var/log/kern.log 2>/dev/null \
  || sudo -n journalctl -k --since "7 days ago" 2>/dev/null | grep -c "IPT-SCAN-IN" \
  || echo "?")
echo
echo "=== VERIFIKASI ==="
echo "1) Log eksekusi       : $LOGDIR/eksekusi.log (harus 20 baris START/END)"
if [ "$SCAN_END" = "?" ]; then
  echo "2) IPT-SCAN-IN        : tidak terbaca (jalankan ulang dengan hak sudo)"
else
  echo "2) 'IPT-SCAN-IN' bertambah: $((SCAN_END - SCAN_START))"
  echo "   (ekspektasi > 500 per run penuh; jauh lebih kecil = scan tidak"
  echo "    mengenai chain INPUT target — cek TARGET_IP & PORTS)"
fi
echo "3) Output per iterasi : $LOGDIR/iter*.out — mode=art: pastikan TIDAK berisi"
echo "   error Invoke-AtomicTest dan targetnya $TARGET_IP (bukan IP manager);"
echo "   mode=manual: tiap file berisi ringkasan 'N ports scanned'/'closed'."
echo "4) Verifikasi sisi MANAGER (Cek A, WAJIB sebelum run resmi):"
echo "   grep -c 'IPT-SCAN-IN' <alerts.json run ini>   # harus > 0 (level rendah = normal)"
echo "   -> bukti telemetri terkumpul; FN T1046 = celah coverage ruleset, bukan"
echo "      artefak koleksi. Catat angkanya di jurnal."
echo "5) Marker run ini (ekspor resmi via journalctl, Runbook E-6):"
echo "   sudo journalctl -o short --since '<jam mulai fase ini>' | grep -c 'TEST-T1046-iter'"
echo
echo "Ingat: ekspektasi baseline = FN 10/10 (temuan coverage gap; rule 100211"
echo "masih .disabled). Custom rule diaktifkan hanya di FASE TUNING."
echo "Setelah fase ini: snapshot alerts + markers (Runbook E langkah 6), lalu analisis H."
