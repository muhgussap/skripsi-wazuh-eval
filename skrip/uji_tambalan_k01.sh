#!/usr/bin/env bash
# =====================================================================
# uji_tambalan_k01.sh — v1 (2026-12-01)
# Uji FUNGSIONAL skrip/tambalan_k01_audit.sh terhadap log audit PALSU.
# Tidak menyentuh /var/log/audit. Semua fixture dibuat di direktori
# sementara (mktemp -d) dan dihapus otomatis.
#
# Pakai:  bash skrip/uji_tambalan_k01.sh
# Exit 0 = semua baris uji COCOK; exit 1 = ada selisih.
# =====================================================================
set -u
LC_ALL=C; export LC_ALL

HERE=$(cd "$(dirname "$0")" && pwd)
SCRIPT="$HERE/tambalan_k01_audit.sh"
[ -f "$SCRIPT" ] || { echo "GAGAL: $SCRIPT tidak ditemukan"; exit 1; }

ROOT=$(mktemp -d /tmp/k01uji.XXXXXX) || { echo "GAGAL mktemp"; exit 1; }
if [ "${K01_UJI_KEEP:-0}" = "1" ]; then
  echo "FIXTURE DIPERTAHANKAN DI: $ROOT"
else
  trap 'rm -rf "$ROOT"' EXIT
fi

mkrec() { # $1=file $2=tipe $3=waktu lokal $4=serial
  ep=$(date -d "$3" +%s) || return 1
  printf 'type=%s msg=audit(%s.123:%s): test=fixture\n' "$2" "$ep" "$4" >> "$1"
}

# ------------------------------------------------------------------ A
A="$ROOT/A"; L="$A/logs"; B="$A/backup/audit_backup_20261201"
mkdir -p "$L" "$B"

# audit.log: melewati celah (3 sebelum, 0 di celah, 2 sesudah)
mkrec "$L/audit.log" EXECVE  "2026-11-26 10:00:00" 1
mkrec "$L/audit.log" EXECVE  "2026-11-26 12:00:00" 2
mkrec "$L/audit.log" EXECVE  "2026-11-26 16:20:30" 3
mkrec "$L/audit.log" EXECVE  "2026-11-26 23:40:00" 4
mkrec "$L/audit.log" SYSCALL "2026-11-26 23:50:00" 5

# audit.log.1: hanya sebelum celah
mkrec "$L/audit.log.1" EXECVE  "2026-11-26 08:00:00" 6
mkrec "$L/audit.log.1" SYSCALL "2026-11-26 09:00:00" 7

# audit.log.2.gz: hanya sesudah celah (+1 record di luar jendela)
mkrec "$ROOT/gzsrc" EXECVE     "2026-11-26 23:35:00" 8
mkrec "$ROOT/gzsrc" USER_LOGIN "2026-11-26 23:36:00" 9
mkrec "$ROOT/gzsrc" EXECVE     "2026-11-27 00:10:00" 10
gzip -c "$ROOT/gzsrc" > "$L/audit.log.2.gz"

# audit.log.3: record TEPAT di detik batas
mkrec "$L/audit.log.3" CONFIG_CHANGE "2026-11-26 16:20:31" 11
mkrec "$L/audit.log.3" CONFIG_CHANGE "2026-11-26 23:34:00" 12

# audit.log.4: tidak menyentuh 26 Nov
mkrec "$L/audit.log.4" EXECVE "2026-11-25 00:30:00" 13
mkrec "$L/audit.log.4" EXECVE "2026-11-27 01:00:00" 14

# cadangan: 1 SAMA, 1 BEDA, 2 HILANG, plus salinan audit.log aktif + tarball
cp "$L/audit.log.1" "$B/audit.log.1"
cp "$L/audit.log.3" "$B/audit.log.3"
mkrec "$B/audit.log.3" EXECVE "2026-11-26 20:00:00" 99
cp "$L/audit.log"   "$B/audit.log"
tar czf "$A/backup/audit_tarball.tar.gz" -C "$L" audit.log.1 2>/dev/null || true

# ------------------------------------------------------------------ B/C
# Variant B: EXECVE pertama setelah 23:34 terlalu lambat (23:55) -> GAGAL
VB="$ROOT/VB/logs"; mkdir -p "$VB"
mkrec "$VB/audit.log" EXECVE "2026-11-26 23:55:00" 20
# Variant C: tidak ada EXECVE setelah 23:34 sama sekali -> TIDAK DAPAT DINILAI
VC="$ROOT/VC/logs"; mkdir -p "$VC"
mkrec "$VC/audit.log" SYSCALL "2026-11-26 23:40:00" 21

# ------------------------------------------------------------------ RUN
OUT="$ROOT/out_A.txt"
K01_LOG_DIR="$L" K01_BACKUP_DIR="$A/backup" bash "$SCRIPT" > "$OUT" 2>&1
rcA=$?
OUT_B="$ROOT/out_B.txt"; K01_LOG_DIR="$VB" K01_BACKUP_DIR="$A/backup" bash "$SCRIPT" > "$OUT_B" 2>&1
OUT_C="$ROOT/out_C.txt"; K01_LOG_DIR="$VC" K01_BACKUP_DIR="$A/backup" bash "$SCRIPT" > "$OUT_C" 2>&1

# ------------------------------------------------------------------ PARSE
rk() { # $1=file $2=field
  awk -v f="$1" -v k="$2" '$1=="[RINGKAS]" && $2=="file="f {
    for(i=3;i<=NF;i++){ n=split($i,a,"="); if(a[1]==k){ print a[2]; exit } } }' "$OUT"
}
tg() { awk -v k="$1" '$1=="[TOTAL]" { for(i=2;i<=NF;i++){ n=split($i,a,"="); if(a[1]==k){ print a[2]; exit } } }' "$OUT"; }
sp() { awk '$1=="[SPANS]" { for(i=2;i<=NF;i++){ n=split($i,a,"="); if(a[1]=="jumlah_berkas_melewati_kedua_batas"){ print a[2]; exit } } }' "$OUT"; }
am() { # $1=field, $2=berkas keluaran
  awk -v k="$1" '$1=="[AMBANG4B]" { for(i=2;i<=NF;i++){ n=split($i,a,"="); if(a[1]==k){ print a[2]; exit } } }' "$2"; }
hs() { awk -v f="$1" '$1=="[HASH]" && $2==f { print $3; exit }' "$OUT"; }

NG=0
chk() { # $1=label $2=harap $3=hasil
  if [ "$2" = "$3" ]; then st=COCOK; else st="SELISIH"; NG=$((NG+1)); fi
  printf '%-46s | %-26s | %-26s | %s\n' "$1" "$2" "$3" "$st"
}

echo "=================================================================="
echo " UJI FUNGSIONAL tambalan_k01_audit.sh — fixture sintetis"
echo " skrip diuji : $SCRIPT"
echo " sha256      : $(sha256sum "$SCRIPT" | awk '{print $1}')"
echo " bash -n     : $(bash -n "$SCRIPT" && echo OK || echo GAGAL)"
echo " exit run A  : $rcA"
echo "=================================================================="
printf '%-46s | %-26s | %-26s | %s\n' "BARIS UJI" "DIHARAPKAN" "DIHASILKAN" "STATUS"
printf '%-46s-+-%-26s-+-%-26s-+-%s\n' "----------------------------------------------" "--------------------------" "--------------------------" "------"

# --- cakupan per berkas
chk "audit.log pre"                 "3"  "$(rk audit.log pre)"
chk "audit.log gap"                 "0"  "$(rk audit.log gap)"
chk "audit.log post"                "2"  "$(rk audit.log post)"
chk "audit.log flag"                "MEMUAT_KEDUA_SISI_CELAH" "$(rk audit.log flag)"

chk "audit.log.1 pre"               "2"  "$(rk audit.log.1 pre)"
chk "audit.log.1 gap"               "0"  "$(rk audit.log.1 gap)"
chk "audit.log.1 post"              "0"  "$(rk audit.log.1 post)"
chk "audit.log.1 flag"              "hanya_sebelum" "$(rk audit.log.1 flag)"

chk "audit.log.2.gz pre (jalur zcat)" "0" "$(rk audit.log.2.gz pre)"
chk "audit.log.2.gz gap"            "0"  "$(rk audit.log.2.gz gap)"
chk "audit.log.2.gz post"           "2"  "$(rk audit.log.2.gz post)"
chk "audit.log.2.gz flag"           "hanya_sesudah" "$(rk audit.log.2.gz flag)"

chk "audit.log.3 pre (batas 16:20:31)" "0" "$(rk audit.log.3 pre)"
chk "audit.log.3 gap (kedua batas)" "2"  "$(rk audit.log.3 gap)"
chk "audit.log.3 post (batas 23:34)" "0" "$(rk audit.log.3 post)"
chk "audit.log.3 flag"              "di_dalam_celah" "$(rk audit.log.3 flag)"

chk "audit.log.4 flag"              "tidak_menyentuh_26_Nov" "$(rk audit.log.4 flag)"
chk "audit.log.4 gap"               "0"  "$(rk audit.log.4 gap)"
chk "audit.log.4 d26 (bracketing, 0 record 26Nov)" "0" "$(rk audit.log.4 d26)"
chk "audit.log d26 (semua record 26Nov)" "5" "$(rk audit.log d26)"

# --- total & kontinuitas
chk "TOTAL pre"                     "5"  "$(tg pre)"
chk "TOTAL gap"                     "2"  "$(tg gap)"
chk "TOTAL post"                    "4"  "$(tg post)"
chk "berkas melewati kedua batas"   "2"  "$(sp)"

# --- ambang 4b
chk "AMBANG4B delta_detik (A)"      "60"   "$(am delta_detik "$OUT")"
chk "AMBANG4B hasil (A)"            "LULUS" "$(am hasil "$OUT")"
chk "AMBANG4B hasil (B: 23:55)"     "GAGAL" "$(am hasil "$OUT_B")"
chk "AMBANG4B hasil (C: tanpa EXECVE)" "TIDAK_DAPAT_DINILAI" "$(am hasil "$OUT_C")"

# --- banding hash
chk "HASH audit.log.1"              "SAMA"   "$(hs audit.log.1)"
chk "HASH audit.log.2.gz"           "HILANG" "$(hs audit.log.2.gz)"
chk "HASH audit.log.3"              "BEDA"   "$(hs audit.log.3)"
chk "HASH audit.log.4"              "HILANG" "$(hs audit.log.4)"

# --- pengukuran keterbatasan batas (v1-style, tertutup di kedua sisi)
EP_PRE_B=$(date -d '2026-11-26 16:20:31' +%s)
EP_GAP_B=$(date -d '2026-11-26 23:34:00' +%s)
EP_D0=$(date -d '2026-11-26 00:00:00' +%s)
EP_POST_B=$(date -d '2026-11-27 00:00:00' +%s)
v1sum=$(sed -n 's/^type=.*msg=audit(\([0-9]\{1,\}\)\..*/\1/p' "$L/audit.log.3" \
  | awk -v a="$EP_D0" -v b="$EP_PRE_B" -v c="$EP_GAP_B" -v e="$EP_POST_B" '
      { if($1>=a && $1<=b) p++
        if($1>=b && $1<=c) g++
        if($1>=c && $1<=e) o++ }
      END{print p+0" "(g+0)" "(o+0)" "(p+g+o+0)}')
v1p=$(echo "$v1sum" | awk '{print $1}'); v1g=$(echo "$v1sum" | awk '{print $2}')
v1o=$(echo "$v1sum" | awk '{print $3}'); v1t=$(echo "$v1sum" | awk '{print $4}')
chk "v1-style audit.log.3 pre (tertutup)" "1" "$v1p"
chk "v1-style audit.log.3 post (tertutup)" "1" "$v1o"
chk "v1-style total lintas jendela (=4?)"  "4" "$v1t"
chk "tambalan total lintas jendela"        "2" "$(awk -v a="$(rk audit.log.3 pre)" -v b="$(rk audit.log.3 gap)" -v c="$(rk audit.log.3 post)" 'BEGIN{print a+b+c}')"

echo "=================================================================="
if [ "$NG" -eq 0 ]; then
  echo " HASIL: SEMUA BARIS COCOK — tidak ada selisih"
  echo "=================================================================="
  exit 0
else
  echo " HASIL: $NG BARIS SELISIH — skrip tambalan perlu diperbaiki"
  echo "=================================================================="
  exit 1
fi
