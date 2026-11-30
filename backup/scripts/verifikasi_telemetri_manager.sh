#!/bin/bash
# verifikasi_telemetri_manager.sh — jalankan DI WAZUH MANAGER
# TUJUAN: menutup celah bukti pada dua klaim FN baseline Anda.
#
# Celah bukti yang ditemukan saat review:
#   Kedua "Cek A/B" Anda menghitung event di SISI TARGET (kern.log, audit.log) —
#   itu membuktikan koleksi di target, TAPI TIDAK membuktikan event sampai
#   ke manager. Pada audit CSV manager TIDAK ADA satu pun baris rule firewall
#   (grup 4100) maupun audit/execve (grup 80700-an) — di jendela T1046/T1059
#   nol baris, dan di 184 PRA/POST pun hanya ada 1 baris 80730.
#   Padahal alerts.json hanya memuat event yang DITERIMA & MENEMBUS DECODER.
#   Jadi ada dua kemungkinan yang belum terpisahkan:
#     (a) event sampai ke manager tapi ditulis ke archives.log saja
#         (level di bawah ambang alerting) -> FN = celah RULESET (klaim Anda sah)
#     (b) event tidak pernah sampai / gagal decode di manager
#         -> FN = celah KOLEKSI (klaim Anda gugur, baseline harus dikoreksi)
#   Skrip ini membedakan (a) vs (b) secara definitif dari sisi manager.

LOGTEST_LINE1='Nov 26 17:50:00 target-server-01 kernel: IPT-SCAN-IN IN=eth0 OUT= MAC=08:00:27:aa:bb:cc SRC=192.168.56.20 DST=192.168.56.20 LEN=44 TOS=0x00 PREC=0x00 TTL=64 ID=1 DF PROTO=TCP SPT=54321 DPT=80 WINDOW=65535 SYN'
LOGTEST_LINE2='type=EXECVE msg=audit(1780050000.123:456): argc=3 a0="/bin/sh" a1="-c" a2="id"'

echo "=============================================================="
echo "CEK 1: apakah archives.log aktif (sumber bukti utama)?"
echo "=============================================================="
sudo grep -A3 "<logall_json>yes</logall_json>" /var/ossec/etc/ossec.conf \
  && echo "-> logall_json AKTIF: archives.json tersedia" \
  || echo "-> logall_json NONAKTIF: archives.json TIDAK ADA."
echo "Lokasi arsip:"
sudo ls -lh /var/ossec/logs/archives/ 2>/dev/null || echo "  (folder tidak ada)"

echo
echo "=============================================================="
echo "CEK 2: BUKTI ARSIP — event T1046 sampai manager?"
echo "=============================================================="
if sudo test -f /var/ossec/logs/archives/archives.json; then
  N=$(sudo grep -c "IPT-SCAN-IN" /var/ossec/logs/archives/archives.json)
  echo "archives.json: 'IPT-SCAN-IN' muncul $N kali"
  [ "$N" -gt 0 ] && sudo grep "IPT-SCAN-IN" /var/ossec/logs/archives/archives.json | head -2
  echo "  -> $N > 0 : event SAMPAI manager, ditulis arsip level-rendah =>"
  echo "     klaim 'coverage gap ruleset' terbukti SAH."
  echo "     $N = 0 : LANJUT ke CEK 3."
else
  echo "archives.json tidak ada — lanjut CEK 3 (logtest)."
fi

echo
echo "=============================================================="
echo "CEK 3: DECODER VIA wazuh-logtest (uji fungsi, bukan histori)"
echo "=============================================================="
echo "3a. Log kernel iptables (harus didecode oleh 'iptables' / match rule 4100):"
echo "$LOGTEST_LINE1" | sudo /var/ossec/bin/wazuh-logtest 2>/dev/null | \
  grep -E "decoder|Rule|level" | head -6
echo
echo "3b. Log audit execve (harus didecode oleh 'auditd', rule grup 807xx):"
echo "$LOGTEST_LINE2" | sudo /var/ossec/bin/wazuh-logtest 2>/dev/null | \
  grep -E "decoder|Rule|level" | head -6
echo
echo "Interpretasi:"
echo "  - Kalau decoder ter-recognition tapi level < 5: jalur hidup, FN=celah ruleset."
echo "  - Kalau decoder TIDAK dikenali (mis. '**No decoder matched**'):"
echo "    event tidak akan pernah jadi alert apa pun => FN = celah koleksi/decode,"
echo "    baseline harus dikoreksi SEBELUM angka dipakai di skripsi."

echo
echo "=============================================================="
echo "CEK 4: konfigurasi agent target — kirimkan audit.log?"
echo "=============================================================="
echo "Jalankan di TARGET (bukan di sini):"
echo "  sudo grep -A3 'audit' /var/ossec/etc/ossec.conf | head -12"
echo "  sudo /var/ossec/bin/wazuh-logtest   # tidak tersedia di agent; cek via manager saja"
echo "Dan cek koneksi agent (di manager):"
sudo /var/ossec/bin/agent_control -l 2>/dev/null | head -8

echo
echo "=============================================================="
echo "CEK 5: statistik cepat — 120 event IPT-SCAN-IN yang dulu"
echo "=============================================================="
echo "Klaim Anda: 120 event IPT-SCAN-IN 'masuk melalui decoder kernel'."
echo "Cek konsistensi periode: event tsb di alert mana? jalankan:"
echo "  sudo grep \"IPT-SCAN-IN IN=\" /var/ossec/logs/alerts/alerts.json | head -3"
echo "Kalau hanya muncul di alerts lama (sebelum --since eksperimen resmi),"
echo "maka itu dari sesi gladi bersih — bukan bukti run resmi."
