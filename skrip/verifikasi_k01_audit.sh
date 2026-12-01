#!/usr/bin/env bash
# =====================================================================
# verifikasi_k01_audit.sh — v1 (2026-12-01)
# Tujuan : mengumpulkan bukti mentah untuk item K-01 di LEDGER.md
#          (klaim: kernel audit `enabled 0` pada 26 Nov 16:20:31 s.d.
#           23:34, sehingga run T1059.004 17:17:25-17:20:42 tidak
#           menghasilkan EXECVE)
# Sifat  : READ-ONLY. Tidak menulis/mengubah /var/log/audit maupun
#          /etc/audit. Hanya memanggil `auditctl -s` dan `auditctl -l`
#          (keduanya tidak mengubah state). File sementara hanya di /tmp.
# Pakai  : sudo bash verifikasi_k01_audit.sh 2>&1 | tee K-01_<tgl>.txt
# Catatan: jalankan sebagai perintah PERTAMA di sesi verifikasi, sebelum
#          perintah diagnostik lain, agar noise EXECVE hari ini minimal.
# =====================================================================
set -u
LC_ALL=C; export LC_ALL
LOG_DIR=/var/log/audit
TMP=$(mktemp -d /tmp/k01.XXXXXX) || { echo "GAGAL mktemp"; exit 1; }
trap 'rm -rf "$TMP"' EXIT

say() { printf '\n===== %s =====\n' "$*"; }
d()   { date -d "@$1" '+%F %T %Z'; }

read_log() {
  case "$1" in
    *.gz) zcat -- "$1" 2>/dev/null ;;
    *)    cat  -- "$1" 2>/dev/null ;;
  esac
}

# ---------------------------------------------------------------- A
say "A. IDENTITAS, WAKTU EKSEKUSI, ZONA WAKTU, STATUS AUDIT SEKARANG"
date -Is
echo "epoch_sekarang=$(date +%s)  zona=$(date +%Z)  offset=$(date +%z)"
echo "host=$(hostname)  user=$(id -un)  kernel=$(uname -r)"
timedatectl 2>/dev/null | sed -n '1,8p' || true
echo "-- auditctl -s   (STATUS SEKARANG; BUKAN status 26 Nov)"
auditctl -s 2>&1 || true
echo "-- auditctl -l   (daftar rule aktif sekarang)"
auditctl -l 2>&1 || true

# ---------------------------------------------------------------- B
say "B. INVENTARIS BERKAS /var/log/audit + KONFIG AUDITD"
ls -la --time-style=full-iso "$LOG_DIR"/ 2>&1
echo "-- parameter relevan /etc/audit/auditd.conf"
grep -E '^(log_file|log_format|max_log_file|num_logs|max_log_file_action|space_left_action|admin_space_left_action|disk_full_action|flush)' /etc/audit/auditd.conf 2>&1
echo "-- sha256 tiap berkas (integritas bukti; hanya membaca)"
sha256sum "$LOG_DIR"/audit.log* 2>&1

# ---------------------------------------------------------------- C
say "C. EKSTRAKSI SATU LINTASAN (file<TAB>tipe<TAB>epoch)"
: > "$TMP/all.tsv"
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  read_log "$f" \
    | sed -n 's/^\(node=[^ ]\{1,\} \)\{0,1\}type=\([^ ]\{1,\}\) msg=audit(\([0-9]\{1,\}\)\..*/\2\t\3/p' \
    | awk -v F="$f" -F'\t' '{print F"\t"$1"\t"$2}' >> "$TMP/all.tsv"
done
echo "baris terparse: $(wc -l < "$TMP/all.tsv")"
echo "CATATAN: angka 'total' di bawah adalah ISI BERKAS saat verifikasi, bukan delta run."

echo "-- per berkas: total record, jumlah EXECVE, EXECVE pertama/terakhir"
awk -F'\t' '
  {tot[$1]++; if($2=="EXECVE"){ex[$1]++; if(!($1 in mn)||$3+0<mn[$1])mn[$1]=$3; if($3+0>mx[$1])mx[$1]=$3}}
  END{for(f in tot) printf "%s\t%d\t%d\t%s\t%s\n", f, tot[f], ex[f]+0, (f in mn)?mn[f]:"-", (f in mx)?mx[f]:"-"}
' "$TMP/all.tsv" | sort > "$TMP/perfile.tsv"
while IFS=$'\t' read -r f tot ex mn mx; do
  echo "$(basename "$f")"
  echo "  total_record=$tot  EXECVE=$ex"
  [ "$mn" = "-" ] || echo "  EXECVE pertama : $mn  $(d "$mn")"
  [ "$mx" = "-" ] || echo "  EXECVE terakhir: $mx  $(d "$mx")"
done < "$TMP/perfile.tsv"

# ---------------------------------------------------------------- D
say "D. SEBARAN PER JAM, 26 NOV 2026 (SEMUA BERKAS, termasuk .gz)"
d0=$(date -d '2026-11-26 00:00:00' +%s)
echo "epoch 2026-11-26 00:00:00 waktu lokal = $d0"
echo "CATATAN: bucket jam = int(epoch/3600); sahih karena offset $(date +%z) berjam bulat."
printf '%-8s %-14s %s\n' "jam" "semua_record" "EXECVE"
awk -F'\t' -v d0="$d0" '
  {h=int(($3-d0)/3600); if(h>=0&&h<24){tot[h]++; if($2=="EXECVE") ex[h]++}}
  END{for(i=0;i<24;i++) printf "%02d:00\t%d\t%d\n", i, tot[i]+0, ex[i]+0}
' "$TMP/all.tsv" | while IFS=$'\t' read -r jam t e; do printf '%-8s %-14s %s\n' "$jam" "$t" "$e"; done

echo "-- atribusi per berkas untuk 26 Nov (hanya jam yang berisi record)"
awk -F'\t' -v d0="$d0" '
  {h=int(($3-d0)/3600); if(h>=0&&h<24) k[$1"\t"h]++}
  END{for(x in k) print x"\t"k[x]}
' "$TMP/all.tsv" | sort | while IFS=$'\t' read -r f h c; do
  printf '%s  %02d:00  %s\n' "$(basename "$f")" "$h" "$c"
done

# ---------------------------------------------------------------- E
say "E. JENDELA KUNCI (epoch dihitung dari waktu LOKAL)"
EP_PRE_A=$(date -d '2026-11-26 00:00:00' +%s)
EP_PRE_B=$(date -d '2026-11-26 16:20:31' +%s)
EP_GAP_B=$(date -d '2026-11-26 23:34:00' +%s)
EP_RUN_A=$(date -d '2026-11-26 17:17:25' +%s)
EP_RUN_B=$(date -d '2026-11-26 17:20:42' +%s)
EP_MRG_A=$(date -d '2026-11-26 17:15:00' +%s)
EP_MRG_B=$(date -d '2026-11-26 17:25:00' +%s)
EP_AFT_B=$(date -d '2026-11-27 00:00:00' +%s)

cnt() { awk -F'\t' -v a="$1" -v b="$2" -v t="$3" '($3+0>=a+0 && $3+0<=b+0) && (t=="ANY" || $2==t)' "$TMP/all.tsv" | wc -l; }
row() { printf '%-40s EXECVE=%-7s semua_tipe=%-7s\n' "$1" "$(cnt "$2" "$3" EXECVE)" "$(cnt "$2" "$3" ANY)"; }

row "26Nov 00:00:00-16:20:31 (pra-celah)"    "$EP_PRE_A" "$EP_PRE_B"
row "26Nov 16:20:31-23:34:00 (CELAH KLAIM)"  "$EP_PRE_B" "$EP_GAP_B"
row "   17:17:25-17:20:42 (run resmi T1059)" "$EP_RUN_A" "$EP_RUN_B"
row "   17:15:00-17:25:00 (margin lebar)"    "$EP_MRG_A" "$EP_MRG_B"
row "26Nov 23:34:00-24:00:00 (pasca-celah)"  "$EP_GAP_B" "$EP_AFT_B"

echo "-- batas empiris celah (dari isi log, bukan dari klaim)"
le=$(awk -F'\t' -v b="$EP_PRE_B" '$2=="EXECVE" && $3+0<=b+0 {print $3}' "$TMP/all.tsv" | sort -n | tail -1)
fe=$(awk -F'\t' -v b="$EP_PRE_B" '$2=="EXECVE" && $3+0>b+0  {print $3}' "$TMP/all.tsv" | sort -n | head -1)
fe2=$(awk -F'\t' -v b="$EP_GAP_B" '$2=="EXECVE" && $3+0>b+0  {print $3}' "$TMP/all.tsv" | sort -n | head -1)
[ -n "${le:-}" ]  && echo "EXECVE terakhir  <= 16:20:31 : $le  $(d "$le")"   || echo "EXECVE terakhir  <= 16:20:31 : (tidak ada)"
[ -n "${fe:-}" ]  && echo "EXECVE pertama   >  16:20:31 : $fe  $(d "$fe")"   || echo "EXECVE pertama   >  16:20:31 : (tidak ada)"
[ -n "${fe2:-}" ] && echo "EXECVE pertama   >  23:34:00 : $fe2  $(d "$fe2")"  || echo "EXECVE pertama   >  23:34:00 : (tidak ada)"

# ---------------------------------------------------------------- F
say "F. JEJAK PERUBAHAN STATUS: CONFIG_CHANGE / DAEMON_*"
EP_F_A=$(date -d '2026-11-25 00:00:00' +%s)
EP_F_B=$(date -d '2026-12-02 00:00:00' +%s)
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  read_log "$f" | grep -E '^(node=[^ ]+ )?type=(CONFIG_CHANGE|DAEMON_START|DAEMON_END|DAEMON_CONFIG) ' | while IFS= read -r ln; do
    ep=$(printf '%s\n' "$ln" | sed -n 's/.*msg=audit(\([0-9]\{1,\}\)\..*/\1/p')
    [ -n "$ep" ] || continue
    if [ "$ep" -ge "$EP_F_A" ] && [ "$ep" -le "$EP_F_B" ]; then
      printf '[%s] %s\n    %s\n' "$(d "$ep")" "$(basename "$f")" "$ln"
    fi
  done
done | head -120

echo "-- SEMUA record yang memuat 'audit_enabled=' (seluruh berkas, tanpa filter tanggal)"
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  read_log "$f" | grep -n 'audit_enabled=' | sed "s|^|$(basename "$f"):|"
done | head -60
echo "-- jumlah record per tipe di CELAH KLAIM (16:20:31-23:34:00)"
awk -F'\t' -v a="$EP_PRE_B" -v b="$EP_GAP_B" '$3+0>=a+0 && $3+0<=b+0 {c[$2]++} END{for(t in c) printf "%8d  %s\n", c[t], t}' "$TMP/all.tsv" | sort -rn | head -20

# ---------------------------------------------------------------- G
say "G. JOURNALCTL -u auditd, 26 NOV 16:00-23:40 WAKTU LOKAL"
echo "-- apakah unit auditd punya entri sama sekali (5 terakhir)"
journalctl --no-pager -u auditd -n 5 -o short-iso 2>&1
echo "-- persistensi journal"
journalctl --disk-usage 2>&1
ls -d /var/log/journal 2>&1
echo "-- jumlah baris pada jendela lokal 16:00-23:40"
journalctl --no-pager -u auditd --since '2026-11-26 16:00:00' --until '2026-11-26 23:40:00' 2>&1 | wc -l
echo "-- isi jendela LOKAL (journalctl default memakai zona waktu sistem)"
journalctl --no-pager -u auditd -o short-iso --since '2026-11-26 16:00:00' --until '2026-11-26 23:40:00' 2>&1 | head -150
echo "-- isi jendela UTC EKSPLISIT (16:00-23:40 +08 = 08:00-15:40 UTC)"
journalctl --no-pager --utc -u auditd -o short-iso --since '2026-11-26 08:00:00' --until '2026-11-26 15:40:00' 2>&1 | head -150
echo "-- filter kata kunci sepanjang 26 Nov"
journalctl --no-pager -u auditd -o short-iso --since '2026-11-26 00:00:00' --until '2026-11-27 00:00:00' 2>&1 \
  | grep -inE 'enabled|audit_enabled|reschedul|config|start|stop' | head -60

# ---------------------------------------------------------------- H
say "H. BERKAS KONFIGURASI PENGAKTIFAN (99-enable.rules)"
ls -la --time-style=full-iso /etc/audit/rules.d/ 2>&1
echo "-- isi 99-enable.rules"
cat /etc/audit/rules.d/99-enable.rules 2>&1
echo "-- stat 99-enable.rules"
stat /etc/audit/rules.d/99-enable.rules 2>&1
echo "-- sha256 99-enable.rules"
sha256sum /etc/audit/rules.d/99-enable.rules 2>&1
echo "-- baris 'enable' di seluruh rules.d dan audit.rules"
grep -n 'enable' /etc/audit/rules.d/*.rules /etc/audit/audit.rules 2>&1 | head -40

# ---------------------------------------------------------------- I
say "I. JEJAK PERINTAH: auth.log (sudo) DAN SHELL HISTORY"
for f in /var/log/auth.log /var/log/auth.log.1; do
  [ -f "$f" ] || continue
  echo "-- $f (baris memuat auditctl)"
  grep -n 'auditctl' "$f" 2>/dev/null | head -40
done
for f in /var/log/auth.log.*.gz; do
  [ -f "$f" ] || continue
  echo "-- $f (zgrep auditctl)"
  zgrep -n 'auditctl' "$f" 2>/dev/null | head -40
done
echo "-- history (timestamp hanya ada bila HISTTIMEFORMAT disetel)"
for h in /home/targetuser/.bash_history /root/.bash_history; do
  [ -f "$h" ] || continue
  echo "-- $h"
  grep -n 'auditctl\|augenrules' "$h" 2>/dev/null | head -40
done

# ---------------------------------------------------------------- J
say "J. AUSEARCH PER BERKAS (termasuk .gz; dekompres ke $TMP, bukan ke /var/log/audit)"
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  case "$f" in
    *.gz) src="$TMP/$(basename "${f%.gz}")"; zcat -- "$f" > "$src" 2>/dev/null ;;
    *)    src="$f" ;;
  esac
  n_win=$(ausearch -i -m EXECVE -if "$src" -ts 11/26/2026 17:17:25 -te 11/26/2026 17:20:42 2>/dev/null | grep -c '^type=EXECVE')
  n_all=$(ausearch -i -m EXECVE -if "$src" 2>/dev/null | grep -c '^type=EXECVE')
  echo "$(basename "$f")  EXECVE_di_jendela_run=$n_win  EXECVE_total_di_berkas=$n_all"
done
echo "-- alternatif aureport (ringkasan rentang) untuk berkas yang memuat 26 Nov"
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  case "$f" in
    *.gz) src="$TMP/$(basename "${f%.gz}")"; [ -f "$src" ] || zcat -- "$f" > "$src" 2>/dev/null ;;
    *)    src="$f" ;;
  esac
  echo "== $(basename "$f")"
  aureport -if "$src" -ts '11/26/2026 17:15:00' -te '11/26/2026 17:25:00' 2>&1 | head -8
done

# ---------------------------------------------------------------- K
say "K. UJI KONSISTENSI DUA PARSER (grep vs ausearch) UNTUK TOTAL PER BERKAS"
echo "Bandingkan 'EXECVE=' di bagian C dengan 'EXECVE_total_di_berkas' di bagian J."
echo "Selisih kecil wajar (format ENRICHED/multi-baris); selisih besar = masalah parsing."

# ---------------------------------------------------------------- L
say "L. KONTROL POSITIF STATUS SEKARANG (opsional; MENAMBAH record hari ini)"
echo "Menjalankan satu perintah kecil untuk membuktikan audit hidup SAAT INI."
echo "Tidak membuktikan apa pun tentang 26 Nov; dipakai hanya untuk validasi metode."
before=$(date +%s)
sh -c 'id >/dev/null' 2>/dev/null
sleep 2
after=$(date +%s)
read_log "$LOG_DIR/audit.log" | grep '^type=EXECVE' | tail -3 | while IFS= read -r ln; do
  ep=$(printf '%s\n' "$ln" | sed -n 's/.*msg=audit(\([0-9]\{1,\}\)\..*/\1/p')
  [ -n "$ep" ] && printf '[%s] %s\n' "$(d "$ep")" "$ln"
done
echo "epoch uji: $before .. $after"

# ---------------------------------------------------------------- M
say "M. RINGKASAN OTOMATIS (untuk dinilai terhadap kriteria K-01)"
printf 'tanggal_verifikasi            = %s\n' "$(date -Is)"
printf 'zona_waktu                    = %s %s\n' "$(date +%Z)" "$(date +%z)"
printf 'auditctl_s_enabled_sekarang   = %s\n' "$(auditctl -s 2>/dev/null | awk '/^enabled/{print $2}')"
printf 'EXECVE 00:00-16:20:31         = %s\n' "$(cnt "$EP_PRE_A" "$EP_PRE_B" EXECVE)"
printf 'EXECVE 16:20:31-23:34:00      = %s\n' "$(cnt "$EP_PRE_B" "$EP_GAP_B" EXECVE)"
printf 'EXECVE 17:17:25-17:20:42      = %s\n' "$(cnt "$EP_RUN_A" "$EP_RUN_B" EXECVE)"
printf 'EXECVE 17:15:00-17:25:00      = %s\n' "$(cnt "$EP_MRG_A" "$EP_MRG_B" EXECVE)"
printf 'EXECVE 23:34:00-24:00:00      = %s\n' "$(cnt "$EP_GAP_B" "$EP_AFT_B" EXECVE)"
printf 'SEMUA_tipe 16:20:31-23:34:00  = %s\n' "$(cnt "$EP_PRE_B" "$EP_GAP_B" ANY)"
printf 'berkas_terbaca                = %s\n' "$(ls -1 "$LOG_DIR"/audit.log* 2>/dev/null | wc -l)"
echo
echo "SELESAI. Simpan keluaran ini sebagai bukti/K-01_<tanggal>.txt di repo."
