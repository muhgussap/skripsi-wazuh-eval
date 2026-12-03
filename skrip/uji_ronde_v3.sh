#!/usr/bin/env bash
# =====================================================================
#  uji_ronde_v3.sh — v1.1 (2026-12-03)
#  Uji FUNGSIONAL skrip/ronde_v3.sh memakai fixture sintetis.
#  TIDAK menyentuh /var/log/audit, /var/ossec, iptables, atau systemd:
#  semua alat istimewa diganti binari palsu di direktori sementara.
#
#  Pakai:  bash skrip/uji_ronde_v3.sh
#  Exit 0 = semua kasus LULUS; exit 1 = ada kasus GAGAL.
#
#  Kasus wajib (sesuai instruksi): enabled 0, tanpa rule '-S execve',
#  dan delta EXECVE < jumlah iterasi. Ditambah kasus lain: TZ/gerbang
#  epoch, selisih jam, lost>0, iptables salah, agen mati, uji asap
#  gagal, urutan provenance/preflight/ambang, integritas label,
#  pengecualian record uji asap dari metrik fase, --art-manifest,
#  gerbang ruleset manager, dan hash artefak saat abort.
# =====================================================================
set -u
LC_ALL=C
export LC_ALL

HERE=$(cd "$(dirname "$0")" && pwd)
SCRIPT="$HERE/ronde_v3.sh"
[ -f "$SCRIPT" ] || { echo "GAGAL: $SCRIPT tidak ditemukan"; exit 1; }

ROOT=$(mktemp -d /tmp/rv3uji.XXXXXX) || { echo "GAGAL mktemp"; exit 1; }
if [ "${RV3_UJI_KEEP:-0}" = "1" ]; then
  echo "FIXTURE DIPERTAHANKAN DI: $ROOT"
else
  trap 'rm -rf "$ROOT"' EXIT
fi
BIN="$ROOT/bin"; mkdir -p "$BIN" "$ROOT/home" "$ROOT/tmp"
export PATH="$BIN:$PATH"
export TMPDIR="$ROOT/tmp"

# ------------------------------------------------------------------ binari palsu
cat > "$BIN/auditctl" <<'SH'
#!/bin/sh
d="${FX_STATE:?FX_STATE belum diset}"
case "$1" in
  -s) printf 'enabled %s\nfailure 1\npid 111\nrate_limit 0\nbacklog_limit 8192\nlost %s\nbacklog 0\nbacklog_wait_time 15000\nloginuid_immutable 0 unlocked\n' \
        "$(cat "$d/enabled" 2>/dev/null || echo 1)" "$(cat "$d/lost" 2>/dev/null || echo 0)" ;;
  -l) cat "$d/rules" 2>/dev/null ;;
  *) exit 0 ;;
esac
SH
cat > "$BIN/iptables-save" <<'SH'
#!/bin/sh
cat "${FX_STATE:?}/iptables" 2>/dev/null
SH
cat > "$BIN/systemctl" <<'SH'
#!/bin/sh
d="${FX_STATE:?}"
n=$(cat "$d/agent_calls" 2>/dev/null || echo 0); n=$(( n + 1 )); echo "$n" > "$d/agent_calls"
lim=$(cat "$d/agent_limit" 2>/dev/null || echo 999999)
if [ "$n" -gt "$lim" ]; then echo inactive; exit 3; fi
cat "$d/agent" 2>/dev/null
SH
cat > "$BIN/journalctl" <<'SH'
#!/bin/sh
exit 0
SH
cat > "$BIN/logger" <<'SH'
#!/bin/sh
exit 0
SH
cat > "$BIN/timeout" <<'SH'
#!/bin/sh
shift
exec "$@" 2>/dev/null || exit 0
SH
cat > "$BIN/runuser" <<'SH'
#!/bin/sh
exit 0
SH
cat > "$BIN/wazuh-control" <<'SH'
#!/bin/sh
echo 'WAZUH_VERSION="v4.14.10-rc2"'
SH
cat > "$BIN/hydra" <<'SH'
#!/bin/sh
exit 0
SH
cat > "$BIN/nmap" <<'SH'
#!/bin/sh
exit 0
SH
chmod +x "$BIN"/*

# ------------------------------------------------------------------ fixture
siapkan() { # $1 = direktori kasus
  local kd="$1"
  mkdir -p "$kd/logs" "$kd/state"
  printf '1\n' > "$kd/state/enabled"
  printf '0\n' > "$kd/state/lost"
  printf 'active\n' > "$kd/state/agent"
  : > "$kd/logs/audit.log"
  printf '<ossec_config><localfile/></ossec_config>\n' > "$kd/ossec.conf"
  {
    printf '%s\n' '-a always,exit -F arch=b64 -S execve -F key=exec_detection'
    printf '%s\n' '-a always,exit -F arch=b64 -S execve -F exe=/bin/bash -F key=T1059_bash'
  } > "$kd/state/rules"
  {
    printf '%s\n' '*filter'
    printf '%s\n' ':INPUT ACCEPT [0:0]'
    printf '%s\n' '-A INPUT -p tcp -m conntrack --ctstate NEW -m multiport --dports 1:21,23:1024 -m limit --limit 1/sec --limit-burst 120 -j LOG --log-prefix "IPT-SCAN-IN "'
    printf '%s\n' 'COMMIT'
  } > "$kd/state/iptables"
}

jalankan_ronde() { # $1=kd $2=outfile, sisanya argumen skrip
  local kd="$1" out="$2"
  shift 2
  FX_STATE="$kd/state" AUDIT_LOG_DIR="$kd/logs" OSSEC_CONF="$kd/ossec.conf" \
  AUDITCTL="$BIN/auditctl" IPTABLES_SAVE="$BIN/iptables-save" \
  SYSTEMCTL="$BIN/systemctl" JOURNALCTL="$BIN/journalctl" \
  WAZUH_CONTROL="$BIN/wazuh-control" \
  RONDE_V3_UJI=1 RONDE_V3_EKSEK_UID="${K_UID:-1000}" RONDE_V3_EKSEK_USER=targetuser \
  RONDE_V3_UJI_SKEW="${K_SKEW:-0}" RONDE_V3_UJI_TZ_OFFSET="${K_TZ:-+0800}" \
  RONDE_V3_UJI_EPOCH_GATE="${K_EP:-1795681231}" \
  RONDE_V3_UJI_SMOKE_GAGAL="${K_SMOKE0:-0}" \
  RONDE_V3_UJI_EXECVE_PER_ITER="${K_PERITER:-1}" \
  RONDE_V3_HARAP_RULES_SHA="${K_HARAP:-}" \
  RONDE_MANAGER_RULES_CMD="${K_RCMD:-}" \
  RONDE_V3_UJI_JEDA_MIN=0 HOME="$ROOT/home" \
  bash "$SCRIPT" --bukti "$kd/bukti.txt" --out "$kd/out" "$@" > "$out" 2>&1
  printf '%s\n' "$?"
}

# ------------------------------------------------------------------ parser
ambil() { # $1 tag awal baris, $2 kunci, $3 berkas
  awk -v T="$1" -v K="$2" 'index($0,T)==1 {
    for (i=1;i<=NF;i++) { n=split($i,a,"="); if (a[1]==K) { print a[2]; exit } } }' "$3"
}
jml() { # $1 tag, $2 status yang dicari, $3 berkas
  awk -v T="$1" -v S="$2" '$1==T && $3==S {c++} END{print c+0}' "$3"
}
jml_tag() { awk -v T="$1" '$1==T {c++} END{print c+0}' "$2"; }
nomor() { grep -n -- "$1" "$2" 2>/dev/null | head -1 | cut -d: -f1; }

NLULUS=0; NGAGAL=0
kasus() { KASUS_NAMA="$1"; KASUS_OK=1; KASUS_CAT=""; }
cek() { # $1 label, $2 harap, $3 hasil
  if [ "$2" = "$3" ]; then return 0; fi
  KASUS_OK=0
  KASUS_CAT="$KASUS_CAT | $1: harap='$2' dapat='$3'"
}
tutup_kasus() {
  if [ "$KASUS_OK" = "1" ]; then
    printf '%-50s %s\n' "$KASUS_NAMA" "LULUS"; NLULUS=$(( NLULUS + 1 ))
  else
    printf '%-50s %s\n' "$KASUS_NAMA" "GAGAL"; NGAGAL=$(( NGAGAL + 1 ))
    printf '    %s\n' "${KASUS_CAT# | }"
  fi
}

echo "=================================================================="
echo " UJI FUNGSIONAL ronde_v3.sh — fixture sintetis"
echo " skrip  : $SCRIPT"
echo " sha256 : $(sha256sum "$SCRIPT" | awk '{print $1}')"
echo " baris  : $(wc -l < "$SCRIPT" | tr -d ' ')"
echo " bash -n: $(bash -n "$SCRIPT" && echo OK || echo GAGAL)"
echo " root   : $ROOT"
echo "=================================================================="
printf '%-50s %s\n' "KASUS" "STATUS"

# ------------------------------------------------------------------ K0 sintaks
kasus "K0 sintaks (bash -n dua skrip)"
cek "ronde_v3" "OK" "$(bash -n "$SCRIPT" && echo OK || echo GAGAL)"
cek "uji_ronde_v3" "OK" "$(bash -n "$0" && echo OK || echo GAGAL)"
tutup_kasus

# ------------------------------------------------------------------ K1 jalur normal
K1="$ROOT/k1"; siapkan "$K1"
rc=$(jalankan_ronde "$K1" "$ROOT/k1.out" --fase 3 --iterasi 2 --jeda 0)
O="$ROOT/k1.out"
kasus "K1 jalur normal fase 3 (2 iterasi)"
cek "exit" "0" "$rc"
cek "ambang hasil" "LULUS" "$(ambil '[AMBANG-V3]' hasil "$O")"
cek "execve_kerja_serial" "2" "$(ambil '[AMBANG-V3]' execve_kerja_serial "$O")"
cek "syarat_min" "2" "$(ambil '[AMBANG-V3]' syarat_min "$O")"
cek "preflight FAIL" "0" "$(jml '[PREFLIGHT]' FAIL "$O")"
cek "preflight OK (>=12 gate)" "1" "$( [ "$(jml '[PREFLIGHT]' OK "$O")" -ge 12 ] && echo 1 || echo 0 )"
cek "marker START" "2" "$(awk -F'\t' '$4=="START"' "$K1/out/markers_v3.tsv" | wc -l | tr -d ' ')"
cek "marker END" "2" "$(awk -F'\t' '$4=="END"' "$K1/out/markers_v3.tsv" | wc -l | tr -d ' ')"
cek "baris jendela" "2" "$(wc -l < "$K1/out/jendela.tsv" | tr -d ' ')"
cek "status semua OK" "0" "$(awk -F'\t' '$7!="OK"{c++} END{print c+0}' "$K1/out/jendela.tsv")"
cek "wordlist baru 12 entri" "12" "$(wc -l < "$K1/out/ronde/wordlist_fase3.txt" | tr -d ' ')"
cek "hanya fase 3 dijalankan" "0" "$(awk '$1=="[FASE]" && $2=="fase=1"{c++} END{print c+0}' "$O")"
tutup_kasus

# ------------------------------------------------------------------ K2 urutan & provenance
lp=$(nomor '^\[PROV\] sha256_skrip=' "$O")
lf=$(nomor '^\[PREFLIGHT\] root ' "$O")
lg=$(nomor '^\[FASE\] fase=3' "$O")
la=$(nomor '^\[AMBANG-V3\]' "$O")
kasus "K2 urutan provenance-preflight-fase-ambang"
cek "keempat blok ada" "1" "$( [ -n "$lp" ] && [ -n "$lf" ] && [ -n "$lg" ] && [ -n "$la" ] && echo 1 || echo 0 )"
cek "provenance < preflight" "1" "$( [ -n "$lp" ] && [ -n "$lf" ] && [ "$lp" -lt "$lf" ] && echo 1 || echo 0 )"
cek "preflight < fase" "1" "$( [ -n "$lf" ] && [ -n "$lg" ] && [ "$lf" -lt "$lg" ] && echo 1 || echo 0 )"
cek "fase < ambang" "1" "$( [ -n "$lg" ] && [ -n "$la" ] && [ "$lg" -lt "$la" ] && echo 1 || echo 0 )"
cek "baris [PROV] >= 12" "1" "$( [ "$(grep -c '^\[PROV\] ' "$O")" -ge 12 ] && echo 1 || echo 0 )"
cek "sha256 skrip tercatat" "1" "$(grep -c '^\[INTEGRITAS\] sha256 skrip ini' "$O")"
tutup_kasus

# ------------------------------------------------------------------ K3 enabled 0
K3="$ROOT/k3"; siapkan "$K3"; printf '0\n' > "$K3/state/enabled"
rc=$(jalankan_ronde "$K3" "$ROOT/k3.out" --fase 3 --iterasi 2 --jeda 0)
O3="$ROOT/k3.out"
kasus "K3 gagal-keras: auditctl -s enabled 0"
cek "exit" "2" "$rc"
cek "gate audit_enabled FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="audit_enabled" && $3=="FAIL"{c++} END{print c+0}' "$O3")"
cek "tanpa blok fase" "0" "$(jml_tag '[FASE]' "$O3")"
cek "tanpa blok ambang" "0" "$(jml_tag '[AMBANG-V3]' "$O3")"
cek "abort kode=2" "1" "$(grep -c 'kode=2' "$O3")"
isi3=$(ls -1 "$K3/out/ronde" 2>/dev/null | tr '\n' ',')
cek "data ronde tidak ditulis (isi='${isi3}')" "0" "$(ls -1 "$K3/out/ronde" 2>/dev/null | wc -l | tr -d ' ')"
tutup_kasus

# ------------------------------------------------------------------ K4 lost>0
K4="$ROOT/k4"; siapkan "$K4"; printf '3\n' > "$K4/state/lost"
rc=$(jalankan_ronde "$K4" "$ROOT/k4.out" --fase 3 --iterasi 2 --jeda 0)
kasus "K4 gagal-keras: auditctl -s lost 3"
cek "exit" "2" "$rc"
cek "gate audit_lost FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="audit_lost" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k4.out")"
tutup_kasus

# ------------------------------------------------------------------ K5 tanpa rule execve
K5="$ROOT/k5"; siapkan "$K5"
printf '%s\n' '-w /etc/shadow -p wa -k privilege_escalation' > "$K5/state/rules"
rc=$(jalankan_ronde "$K5" "$ROOT/k5.out" --fase 3 --iterasi 2 --jeda 0)
kasus "K5 gagal-keras: auditctl -l tanpa '-S execve'"
cek "exit" "2" "$rc"
cek "gate audit_rule_execve FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="audit_rule_execve" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k5.out")"
cek "tanpa blok fase" "0" "$(jml_tag '[FASE]' "$ROOT/k5.out")"
tutup_kasus

# ------------------------------------------------------------------ K6 uji asap gagal
K6="$ROOT/k6"; siapkan "$K6"
rc=$(K_SMOKE0=1 jalankan_ronde "$K6" "$ROOT/k6.out" --fase 3 --iterasi 2 --jeda 0 --tunggu-asap 2)
kasus "K6 gagal-keras: uji asap EXECVE tidak muncul"
cek "exit" "2" "$rc"
cek "gate uji_asap_execve FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="uji_asap_execve" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k6.out")"
tutup_kasus

# ------------------------------------------------------------------ K7 delta < iterasi
K7="$ROOT/k7"; siapkan "$K7"
rc=$(K_PERITER=0 jalankan_ronde "$K7" "$ROOT/k7.out" --fase 3 --iterasi 2 --jeda 0)
O7="$ROOT/k7.out"
kasus "K7 telemtri runtuh: delta EXECVE < jumlah iterasi"
cek "exit" "3" "$rc"
cek "status KOSONG tercatat" "1" "$(awk '$1=="[TELEMETRI]" && $0 ~ /status=KOSONG/{c++} END{print c+0}' "$O7")"
cek "abort kode=3" "1" "$(grep -c 'kode=3' "$O7")"
cek "tanpa blok ambang" "0" "$(jml_tag '[AMBANG-V3]' "$O7")"
tutup_kasus

# ------------------------------------------------------------------ K8/K9 zona waktu
K8="$ROOT/k8"; siapkan "$K8"
rc=$(K_TZ="-0700" jalankan_ronde "$K8" "$ROOT/k8.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K8 gagal-keras: zona waktu bukan +0800"
cek "exit" "2" "$rc"
cek "gate tz_offset FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="tz_offset" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k8.out")"
tutup_kasus

K9="$ROOT/k9"; siapkan "$K9"
rc=$(K_EP="1795652431" jalankan_ronde "$K9" "$ROOT/k9.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K9 gagal-keras: gerbang epoch K-01 tidak cocok"
cek "exit" "2" "$rc"
cek "gate tz_epoch_gerbang FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="tz_epoch_gerbang" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k9.out")"
tutup_kasus

# ------------------------------------------------------------------ K10 selisih jam
K10="$ROOT/k10"; siapkan "$K10"
rc=$(K_SKEW="5000" jalankan_ronde "$K10" "$ROOT/k10.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K10 gagal-keras: selisih jam 5000 ms"
cek "exit" "2" "$rc"
cek "gate jam_manager FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="jam_manager" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k10.out")"
cek "selisih tercatat" "1" "$(grep -c 'selisih=5000ms' "$ROOT/k10.out")"
tutup_kasus

K11="$ROOT/k11"; siapkan "$K11"
rc=$(K_SKEW="1500" jalankan_ronde "$K11" "$ROOT/k11.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K11 selisih jam 1500 ms masih LULUS (< 2 dtk)"
cek "exit" "0" "$rc"
cek "gate jam_manager OK" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="jam_manager" && $3=="OK"{c++} END{print c+0}' "$ROOT/k11.out")"
tutup_kasus

# ------------------------------------------------------------------ K12 iptables
K12="$ROOT/k12"; siapkan "$K12"
printf '%s\n' '*filter' '-A INPUT -j ACCEPT' 'COMMIT' > "$K12/state/iptables"
rc=$(jalankan_ronde "$K12" "$ROOT/k12.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K12 gagal-keras: aturan log IPT-SCAN-IN tidak ada"
cek "exit" "2" "$rc"
cek "gate iptables_rule FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="iptables_rule" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k12.out")"
tutup_kasus

K12b="$ROOT/k12b"; siapkan "$K12b"
{
  cat "$K12b/state/iptables"
  printf '%s\n' '-A INPUT -p tcp -m limit --limit 1/sec -j LOG --log-prefix "IPT-SCAN-IN "'
} > "$K12b/state/iptables.tmp" && mv "$K12b/state/iptables.tmp" "$K12b/state/iptables"
rc=$(jalankan_ronde "$K12b" "$ROOT/k12b.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K12b gagal-keras: aturan log ganda (jumlah 2)"
cek "exit" "2" "$rc"
cek "gate iptables_rule FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="iptables_rule" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k12b.out")"
tutup_kasus

# ------------------------------------------------------------------ K13 agen mati
K13="$ROOT/k13"; siapkan "$K13"; printf 'inactive\n' > "$K13/state/agent"
rc=$(jalankan_ronde "$K13" "$ROOT/k13.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K13 gagal-keras: agen Wazuh tidak active"
cek "exit" "2" "$rc"
cek "gate agen_wazuh FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="agen_wazuh" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k13.out")"
tutup_kasus

# ------------------------------------------------------------------ K14 integritas label
K14="$ROOT/k14"; siapkan "$K14"
ep14=$(date +%s)
{
  printf 'type=CONFIG_CHANGE msg=audit(%s.100:501): op=add_rule key="x"\n' "$ep14"
  printf 'type=SYSCALL msg=audit(%s.101:502): arch=c000003e syscall=59 uid=1000 key="exec_detection"\n' "$ep14"
  printf 'type=SYSCALL msg=audit(%s.102:503): arch=c000003e syscall=59 uid=1000 key="exec_detection"\n' "$ep14"
  printf 'type=EXECVE msg=audit(%s.102:503): argc=1 a0="x"\n' "$ep14"
  printf 'type=SYSCALL msg=audit(%s.103:504): arch=c000003e syscall=59 uid=0 key="exec_detection"\n' "$ep14"
  printf 'type=EXECVE msg=audit(%s.103:504): argc=1 a0="root_only"\n' "$ep14"
} > "$K14/logs/audit.log"
FX_STATE="$K14/state" AUDIT_LOG_DIR="$K14/logs" RONDE_V3_EKSEK_UID=1000 \
  bash "$SCRIPT" --hitung-jendela 0 9999999999 > "$ROOT/k14.out" 2>&1
rc=$?
O14="$ROOT/k14.out"
kasus "K14 label = isi (hanya EXECVE milik uid eksekusi yang dihitung)"
cek "exit" "0" "$rc"
cek "execve_kerja_serial" "1" "$(ambil '[HITUNG]' execve_kerja_serial "$O14")"
cek "execve_serial_total" "2" "$(ambil '[HITUNG]' execve_serial_total "$O14")"
cek "execdet_serial" "3" "$(ambil '[HITUNG]' execdet_serial "$O14")"
tutup_kasus

# ------------------------------------------------------------------ K15 bukti lama ditolak
K15="$ROOT/k15"; siapkan "$K15"
printf 'sisa percobaan sebelumnya\n' > "$K15/bukti.txt"
rc=$(jalankan_ronde "$K15" "$ROOT/k15.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K15 menolak menambah ke berkas bukti yang sudah ada"
cek "exit" "1" "$rc"
cek "pesan penolakan" "1" "$(grep -c 'BERKAS BUKTI SUDAH ADA' "$ROOT/k15.out")"
cek "bukti lama tidak berubah" "1" "$(grep -c 'sisa percobaan sebelumnya' "$K15/bukti.txt")"
tutup_kasus

# ------------------------------------------------------------------ K16 jeda < 250 (produksi)
K16="$ROOT/k16"; siapkan "$K16"
FX_STATE="$K16/state" AUDIT_LOG_DIR="$K16/logs" OSSEC_CONF="$K16/ossec.conf" \
AUDITCTL="$BIN/auditctl" IPTABLES_SAVE="$BIN/iptables-save" SYSTEMCTL="$BIN/systemctl" \
JOURNALCTL="$BIN/journalctl" WAZUH_CONTROL="$BIN/wazuh-control" RONDE_V3_UJI=0 \
bash "$SCRIPT" --fase 3 --iterasi 1 --jeda 20 --out "$K16/out" --bukti "$K16/b.txt" \
  > "$ROOT/k16.out" 2>&1
rc=$?
kasus "K16 menolak jeda < 250 dtk di mode produksi"
cek "exit" "1" "$rc"
cek "pesan batas jeda" "1" "$(grep -c 'DI BAWAH BATAS 250' "$ROOT/k16.out")"
tutup_kasus

# ------------------------------------------------------------------ K17 wordlist < 12
K17="$ROOT/k17"; siapkan "$K17"
rc=$(jalankan_ronde "$K17" "$ROOT/k17.out" --fase 3 --iterasi 1 --jeda 0 --wordlist 8)
kasus "K17 menolak wordlist < 12 entri (Canon v3)"
cek "exit" "1" "$rc"
cek "pesan wordlist" "1" "$(grep -c 'WORDLIST harus >=12' "$ROOT/k17.out")"
tutup_kasus

# ------------------------------------------------------------------ K18 restart manager tanpa perintah
K18="$ROOT/k18"; siapkan "$K18"
rc=$(jalankan_ronde "$K18" "$ROOT/k18.out" --fase 3 --iterasi 1 --jeda 0 --restart-manager)
kasus "K18 --restart-manager tanpa RONDE_MANAGER_RESTART_CMD ditolak"
cek "exit" "1" "$rc"
cek "pesan restart" "1" "$(grep -c 'membutuhkan RONDE_MANAGER_RESTART_CMD' "$ROOT/k18.out")"
tutup_kasus

# ------------------------------------------------------------------ K19 mode uji vs log asli
K19="$ROOT/k19"; siapkan "$K19"
FX_STATE="$K19/state" AUDIT_LOG_DIR="/var/log/audit" OSSEC_CONF="$K19/ossec.conf" \
AUDITCTL="$BIN/auditctl" IPTABLES_SAVE="$BIN/iptables-save" SYSTEMCTL="$BIN/systemctl" \
JOURNALCTL="$BIN/journalctl" WAZUH_CONTROL="$BIN/wazuh-control" RONDE_V3_UJI=1 \
RONDE_V3_EKSEK_UID=1000 RONDE_V3_EKSEK_USER=targetuser \
bash "$SCRIPT" --fase 3 --iterasi 1 --jeda 0 --out "$ROOT/k19out" --bukti "$ROOT/k19out/b.txt" \
  > "$ROOT/k19.out" 2>&1
rc=$?
kasus "K19 mode uji menolak AUDIT_LOG_DIR=/var/log/audit"
cek "exit" "1" "$rc"
cek "pesan penolakan" "1" "$(grep -c 'DITOLAK' "$ROOT/k19.out")"
tutup_kasus

# ------------------------------------------------------------------ K21 parser realistis
K21="$ROOT/k21"; siapkan "$K21"
ep21=1796000000
{
  printf 'node=target-server-01 type=SYSCALL msg=audit(%s.123:900): arch=c000003e syscall=59 success=yes exit=0 a0=7f items=2 ppid=1 pid=2 auid=1000 uid=1000 gid=1000 euid=1000 comm="sh" exe="/usr/bin/sh" key="exec_detection"\n' "$ep21"
  printf 'node=target-server-01 type=EXECVE msg=audit(%s.123:900): argc=3 a0="sh" a1="-c" a2="id"\n' "$ep21"
  printf 'node=target-server-01 type=PROCTITLE msg=audit(%s.123:900): proctitle=7368002D63006964\n' "$ep21"
  printf 'type=SYSCALL msg=audit(%s.124:901): arch=c000003e syscall=59 success=yes exit=0 auid=1000 uid=0 gid=0 euid=0 comm="sudo" exe="/usr/bin/sudo" key="T1059_bash"\n' "$ep21"
  printf 'type=EXECVE msg=audit(%s.124:901): argc=1 a0="sudo"\n' "$ep21"
  printf 'baris sampah yang tidak boleh dihitung\n'
} > "$K21/logs/audit.log"
FX_STATE="$K21/state" AUDIT_LOG_DIR="$K21/logs" RONDE_V3_EKSEK_UID=1000 \
  bash "$SCRIPT" --hitung-jendela 0 9999999999 > "$ROOT/k21.out" 2>&1
rc=$?
kasus "K21 parser: node=, auid!=uid, PROCTITLE & sampah diabaikan"
cek "exit" "0" "$rc"
cek "execve_kerja_serial" "1" "$(ambil '[HITUNG]' execve_kerja_serial "$ROOT/k21.out")"
cek "execve_serial_total" "2" "$(ambil '[HITUNG]' execve_serial_total "$ROOT/k21.out")"
cek "execdet_serial" "1" "$(ambil '[HITUNG]' execdet_serial "$ROOT/k21.out")"
tutup_kasus

# ------------------------------------------------------------------ K22 dry-run
K22="$ROOT/k22"; siapkan "$K22"
rc=$(jalankan_ronde "$K22" "$ROOT/k22.out" --fase 3 --iterasi 2 --jeda 0 --dry-run)
kasus "K22 --dry-run: preflight jalan, iterasi tidak"
cek "exit" "0" "$rc"
cek "preflight ada" "1" "$( [ "$(jml_tag '[PREFLIGHT]' "$ROOT/k22.out")" -ge 10 ] && echo 1 || echo 0 )"
cek "tanpa blok fase" "0" "$(jml_tag '[FASE]' "$ROOT/k22.out")"
cek "penanda dry-run" "1" "$( [ "$(jml_tag '[DRY-RUN]' "$ROOT/k22.out")" -ge 1 ] && echo 1 || echo 0 )"
tutup_kasus

# ------------------------------------------------------------------ K23 fase all
K23="$ROOT/k23"; siapkan "$K23"
rc=$(jalankan_ronde "$K23" "$ROOT/k23.out" --fase all --iterasi 1 --jeda 0)
kasus "K23 --fase all: 4 fase, 4 preflight, tanpa tabrakan berkas"
cek "exit" "0" "$rc"
cek "jumlah AMBANG-V3" "4" "$(jml_tag '[AMBANG-V3]' "$ROOT/k23.out")"
cek "jumlah baris jendela" "4" "$(wc -l < "$K23/out/jendela.tsv" | tr -d ' ')"
cek "preflight-ringkas 4 fase" "4" "$(wc -l < "$K23/out/preflight_ringkas.tsv" | tr -d ' ')"
cek "berkas per fase unik" "4" "$(ls -1 "$K23/out/ronde" | grep -c '^f[1-4]_iter1.out$')"
tutup_kasus

# ------------------------------------------------------------------ K20 fixture benar-benar dipakai
kasus "K20 fixture audit.log bertambah, bukan log asli"
cek "record fixture" "1" "$( [ "$(wc -l < "$K1/logs/audit.log" | tr -d ' ')" -ge 4 ] && echo 1 || echo 0 )"
cek "tidak ada jejak di /var/log/audit" "0" "$(ls -1 /var/log/audit 2>/dev/null | wc -l | tr -d ' ')"
tutup_kasus

# ------------------------------------------------------------------ K24 label sub-tes jujur
K24="$ROOT/k24"; siapkan "$K24"
rc=$(jalankan_ronde "$K24" "$ROOT/k24.out" --fase 3 --iterasi 2 --jeda 0)
O24="$ROOT/k24.out"
kasus "K24 label sub-tes default = bukan ART (jujur)"
cek "exit" "0" "$rc"
cek "sumber di bukti" "1" "$(grep -c 'subtes_sumber=daftar_lokal_bukan_art' "$O24")"
cek "sumber di berkas iterasi" "daftar_lokal_bukan_art" "$(awk '{for(i=1;i<=NF;i++){n=split($i,a,"="); if(a[1]=="sumber"){print a[2]; exit}}}' "$K24/out/ronde/f3_iter1.out")"
cek "catatan BUKAN ART" "1" "$(grep -c 'BUKAN Atomic Red Team' "$O24")"
tutup_kasus

# ------------------------------------------------------------------ K25 art-manifest
K25="$ROOT/k25"; siapkan "$K25"
{
  printf '# manifest uji sintetis\n'
  printf 'bash -c "printf art1"\n'
  printf 'sh -c "printf art2"\n'
} > "$K25/manifest.txt"
rc=$(jalankan_ronde "$K25" "$ROOT/k25.out" --fase 3 --iterasi 2 --jeda 0 --art-manifest "$K25/manifest.txt")
O25="$ROOT/k25.out"
kasus "K25 --art-manifest: 2 perintah dipakai bergiliran"
cek "exit" "0" "$rc"
cek "sumber manifest" "1" "$(grep -c 'subtes_sumber=art_manifest' "$O25")"
cek "sha manifest dicatat" "1" "$(grep -c "sha256=$(sha256sum "$K25/manifest.txt" | awk '{print $1}')" "$O25")"
cek "iter1 = perintah 1" "1" "$(grep -c 'printf art1' "$K25/out/ronde/f3_iter1.cmd")"
cek "iter2 = perintah 2" "1" "$(grep -c 'printf art2' "$K25/out/ronde/f3_iter2.cmd")"
tutup_kasus

# ------------------------------------------------------------------ K26 manifest kosong
K26="$ROOT/k26"; siapkan "$K26"
printf '# hanya komentar\n\n' > "$K26/manifest.txt"
rc=$(jalankan_ronde "$K26" "$ROOT/k26.out" --fase 3 --iterasi 1 --jeda 0 --art-manifest "$K26/manifest.txt")
kasus "K26 tolak --art-manifest tanpa perintah"
cek "exit" "1" "$rc"
cek "pesan manifest kosong" "1" "$(grep -c 'ART-MANIFEST kosong' "$ROOT/k26.out")"
tutup_kasus

# ------------------------------------------------------------------ K27 ruleset manager
K27="$ROOT/k27"; siapkan "$K27"
rc=$(K_HARAP="deadbeef" K_RCMD='echo deadbeef  /var/ossec/etc/rules/local_rules.xml' \
     jalankan_ronde "$K27" "$ROOT/k27.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K27 gerbang ruleset_manager (harap cocok)"
cek "exit" "0" "$rc"
cek "gate OK" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="ruleset_manager" && $3=="OK"{c++} END{print c+0}' "$ROOT/k27.out")"
tutup_kasus

K27b="$ROOT/k27b"; siapkan "$K27b"
rc=$(K_HARAP="deadbeef" K_RCMD='echo cafe1234  /var/ossec/etc/rules/local_rules.xml' \
     jalankan_ronde "$K27b" "$ROOT/k27b.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K27b gerbang ruleset_manager (tidak cocok -> gagal keras)"
cek "exit" "2" "$rc"
cek "gate FAIL" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="ruleset_manager" && $3=="FAIL"{c++} END{print c+0}' "$ROOT/k27b.out")"
cek "sha manager tercatat" "1" "$(grep -c 'sha256_manager=cafe1234' "$ROOT/k27b.out")"
tutup_kasus

K27c="$ROOT/k27c"; siapkan "$K27c"
rc=$(jalankan_ronde "$K27c" "$ROOT/k27c.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K27c gerbang ruleset_manager tanpa variabel = LEWAT (jujur)"
cek "exit" "0" "$rc"
cek "gate LEWAT" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="ruleset_manager" && $3=="LEWAT"{c++} END{print c+0}' "$ROOT/k27c.out")"
cek "kata TIDAK_DIVERIFIKASI" "1" "$(grep -c 'TIDAK_DIVERIFIKASI' "$ROOT/k27c.out")"
tutup_kasus

# ------------------------------------------------------------------ K28 uji asap tidak ikut dihitung
K28="$ROOT/k28"; siapkan "$K28"
rc=$(jalankan_ronde "$K28" "$ROOT/k28.out" --fase 3 --iterasi 1 --jeda 0)
kasus "K28 record uji asap dikecualikan (delta iter1 = 1)"
cek "exit" "0" "$rc"
cek "delta iter1" "1" "$(ambil '[TELEMETRI]' execve_kerja_delta "$ROOT/k28.out")"
cek "serial dikecualikan tercatat" "1" "$(grep -c 'uji_asap_serial_dikecualikan=1' "$ROOT/k28.out")"
cek "kum fase" "1" "$(ambil '[AMBANG-V3]' execve_kerja_serial "$ROOT/k28.out")"
tutup_kasus

# ------------------------------------------------------------------ K29 hash saat abort
kasus "K29 abort kode 3 tetap menulis SHA256SUMS.txt"
cek "SHA256SUMS ada" "1" "$( [ -s "$K7/out/SHA256SUMS.txt" ] && echo 1 || echo 0 )"
cek "jendela.tsv ikut di-hash" "1" "$(grep -c 'jendela.tsv' "$K7/out/SHA256SUMS.txt" 2>/dev/null)"
cek "penanda abort" "1" "$(grep -c 'kode_akhir=3' "$ROOT/k7.out")"
tutup_kasus

# ------------------------------------------------------------------ K30 override hanya di mode uji
K30="$ROOT/k30"; siapkan "$K30"
FX_STATE="$K30/state" AUDIT_LOG_DIR="$K30/logs" OSSEC_CONF="$K30/ossec.conf" \
AUDITCTL="$BIN/auditctl" IPTABLES_SAVE="$BIN/iptables-save" SYSTEMCTL="$BIN/systemctl" \
JOURNALCTL="$BIN/journalctl" WAZUH_CONTROL="$BIN/wazuh-control" RONDE_V3_UJI=0 \
RONDE_V3_UJI_EPOCH_GATE="1795652431" RONDE_V3_UJI_TZ_OFFSET="-0700" \
bash "$SCRIPT" --fase 3 --iterasi 1 --jeda 250 --out "$K30/out" --bukti "$K30/b.txt" \
  > "$ROOT/k30.out" 2>&1
rc=$?
kasus "K30 override uji diabaikan di mode produksi (gerbang dihitung nyata)"
cek "exit" "2" "$rc"
cek "epoch dihitung nyata" "1" "$(awk '$1=="[PREFLIGHT]" && $2=="tz_epoch_gerbang" && $3=="OK"{c++} END{print c+0}' "$ROOT/k30.out")"
cek "sumber date -d" "1" "$(grep -c 'sumber=date -d' "$ROOT/k30.out")"
tutup_kasus

# ------------------------------------------------------------------ K31 agen mati di tengah ronde
K31="$ROOT/k31"; siapkan "$K31"
printf '1\n' > "$K31/state/agent_limit"
rc=$(jalankan_ronde "$K31" "$ROOT/k31.out" --fase 3 --iterasi 3 --jeda 0)
kasus "K31 agen mati di tengah ronde -> abort kode 3"
cek "exit" "3" "$rc"
cek "status AGEN_MATI" "1" "$(awk -F'\t' '$7=="AGEN_MATI"{c++} END{print c+0}' "$K31/out/jendela.tsv")"
cek "sebab dicatat" "1" "$(grep -c 'sebab=agen_wazuh_inactive' "$ROOT/k31.out")"
cek "tanpa blok ambang" "0" "$(jml_tag '[AMBANG-V3]' "$ROOT/k31.out")"
tutup_kasus

echo "=================================================================="
printf 'TOTAL: %d kasus, %d LULUS, %d GAGAL\n' "$(( NLULUS + NGAGAL ))" "$NLULUS" "$NGAGAL"
if [ "$NGAGAL" -eq 0 ]; then
  echo "HASIL: SEMUA KASUS LULUS"
  echo "=================================================================="
  exit 0
else
  echo "HASIL: ADA $NGAGAL KASUS GAGAL — skrip perlu diperbaiki"
  echo "=================================================================="
  exit 1
fi
