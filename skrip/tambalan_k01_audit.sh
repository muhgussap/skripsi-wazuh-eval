#!/usr/bin/env bash
# =====================================================================
# tambalan_k01_audit.sh — v1 (2026-12-01)
# TAMBALAN untuk skrip/verifikasi_k01_audit.sh v1 (yang TETAP BEKU,
# sha256 B91A5175E2159764BBFDC3AFC2F2076467A65C2E918C95409767195E76D415B1).
#
# Sifat: READ-ONLY terhadap /var/log/audit dan /etc/audit.
#   - tidak menulis/menghapus di direktori log
#   - .gz hanya DIBACA (zcat); dekompresi (bila perlu) ke /tmp
#   - tidak memanggil auditctl sama sekali (tidak ada risiko ubah state)
#
# Isi tambahan di atas v1:
#   (a) cakupan berkas vs celah + record pertama/terakhir semua tipe + flag
#   (b) inventaris cadangan + banding hash live vs cadangan
#   (c) riwayat boot (HIPOTESIS saja)
#   (d) evaluasi pra-registrasi ambang 4b (<= 600 detik)
#
# Pakai:
#   sudo bash tambalan_k01_audit.sh 2>&1 | tee -a <berkas_bukti_yang_sama>
#
# Uji sintetis (tanpa menyentuh log asli):
#   K01_LOG_DIR=/tmp/fix/logs K01_BACKUP_DIR=/tmp/fix/backup bash tambalan_k01_audit.sh
# =====================================================================
set -u
LC_ALL=C; export LC_ALL

LOG_DIR="${K01_LOG_DIR:-/var/log/audit}"
BACKUP_DIR="${K01_BACKUP_DIR:-$HOME/hasil_eksperimen}"
AMBANG_DETIK=600          # pra-registrasi, TIDAK boleh diubah setelah melihat hasil
AMBANG_JAM="2026-11-26 23:44:00"

TMP=$(mktemp -d /tmp/k01t.XXXXXX) || { echo "GAGAL mktemp"; exit 1; }
trap 'rm -rf "$TMP"' EXIT

say() { printf '\n===== %s =====\n' "$*"; }
d()   { date -d "@$1" '+%F %T %Z'; }
read_log() {
  case "$1" in
    *.gz) zcat -- "$1" 2>/dev/null ;;
    *)    cat  -- "$1" 2>/dev/null ;;
  esac
}

# ---------------------------------------------------------------- HEADER
cat <<'HDR'
==================================================================
 TAMBALAN K-01 — v1 (2026-12-01)
 Read-only: tidak mengubah /var/log/audit, /etc/audit, state audit.
 Tidak memanggil auditctl. .gz hanya dibaca (zcat).
------------------------------------------------------------------
HDR
echo " PRA-REGISTRASI AMBANG 4b (ditetapkan SEBELUM data dilihat):"
echo "   EXECVE pertama setelah 2026-11-26 23:34:00 harus muncul"
echo "   paling lambat ${AMBANG_JAM} (delta <= ${AMBANG_DETIK} detik)."
echo "   Ambang dicetak pada: $(date -Is)  (epoch $(date +%s))"
cat <<'HDR'
------------------------------------------------------------------
 KETERBATASAN BATAS JENDELA — WAJIB masuk daftar keterbatasan skripsi (K-10),
 bukan sekadar catatan skrip:
   "Batas jendela inklusif di kedua sisi membuat record pada detik
    batas (16:20:31 dan 23:34:00) dapat terhitung dua kali di jendela
    yang bersambung; besaran galat maksimal beberapa record dan tidak
    mengubah kesimpulan nol."
   Penerapan di skrip ini (dinyatakan eksplisit agar dapat diaudit):
     PRE  = [26Nov 00:00:00, 16:20:31)   -> awal inklusif, akhir EKSKLUSIF
     GAP  = [16:20:31, 23:34:00]         -> KEDUA ujung inklusif
     POST = (23:34:00, 27Nov 00:00:00]   -> awal EKSKLUSIF, akhir inklusif
   Konsekuensi jujur: DENGAN konvensi di atas, tidak ada record yang
   dihitung dua kali di dalam skrip ini. Galat batas muncul saat angka
   ini dibandingkan dengan skrip v1 yang memakai rentang TERTUTUP di
   kedua sisi (v1: t >= awal && t <= akhir). Selisihnya diukur pada
   fixture "audit.log.3" di uji sintetis.
==================================================================
HDR

# ---------------------------------------------------------------- 1
say "1. IDENTITAS & LINGKUP"
echo "waktu           : $(date -Is)  (epoch $(date +%s))"
echo "zona            : $(date +%Z) $(date +%z)"
echo "host / user     : $(hostname) / $(id -un)"
echo "LOG_DIR         : $LOG_DIR"
echo "BACKUP_DIR      : $BACKUP_DIR"
if [ ! -r "$LOG_DIR" ]; then
  echo "GAGAL: '$LOG_DIR' tidak dapat dibaca. Jalankan dengan sudo."
  exit 2
fi

# ---------------------------------------------------------------- 2
say "2. EKSTRAKSI SATU LINTASAN (berkas<TAB>tipe<TAB>epoch)"
: > "$TMP/all.tsv"
for f in "$LOG_DIR"/audit.log*; do
  [ -f "$f" ] || continue
  read_log "$f" \
    | sed -n 's/^\(node=[^ ]\{1,\} \)\{0,1\}type=\([^ ]\{1,\}\) msg=audit(\([0-9]\{1,\}\)\..*/\2\t\3/p' \
    | awk -v F="$(basename "$f")" -F'\t' '{print F"\t"$1"\t"$2}' >> "$TMP/all.tsv"
done
echo "baris terparse : $(wc -l < "$TMP/all.tsv")"
echo "berkas dibaca  : $(ls -1 "$LOG_DIR"/audit.log* 2>/dev/null | wc -l)"
echo "CATATAN: angka 'total' = ISI BERKAS saat verifikasi, bukan delta run."

EP_D0=$(date -d '2026-11-26 00:00:00' +%s)
EP_PRE_B=$(date -d '2026-11-26 16:20:31' +%s)
EP_GAP_B=$(date -d '2026-11-26 23:34:00' +%s)
EP_POST_B=$(date -d '2026-11-27 00:00:00' +%s)
echo "epoch batas    : 26Nov00:00=$EP_D0  16:20:31=$EP_PRE_B  23:34:00=$EP_GAP_B  27Nov00:00=$EP_POST_B"

# ---------------------------------------------------------------- 3 (a)
say "3. (a) CAKUPAN BERKAS TERHADAP CELAH"
awk -F'\t' -v a="$EP_D0" -v b="$EP_PRE_B" -v c="$EP_GAP_B" -v e="$EP_POST_B" '
{
  f=$1; t=$3+0; tot[f]++;
  if (!(f in mn) || t<mn[f]) mn[f]=t;
  if (!(f in mx) || t>mx[f]) mx[f]=t;
  if (t>=a && t<e)          d26[f]++;
  if (t>=a && t<b)          pre[f]++;
  else if (t>=b && t<=c)    gap[f]++;
  else if (t>c && t<=e)     post[f]++;
}
END{for(f in tot) printf "%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", f, pre[f]+0, gap[f]+0, post[f]+0, mn[f], mx[f], tot[f], d26[f]+0}
' "$TMP/all.tsv" | sort > "$TMP/perfile.tsv"

if [ ! -s "$TMP/perfile.tsv" ]; then
  echo "PERINGATAN: tidak ada record terparse sama sekali di $LOG_DIR"
fi

while IFS=$'\t' read -r f p g o mn mx tot d26; do
  if [ "$p" -gt 0 ] && [ "$o" -gt 0 ]; then
    fl="MEMUAT KEDUA SISI CELAH"; fs=MEMUAT_KEDUA_SISI_CELAH
  elif [ "$p" -gt 0 ] && [ "$o" -eq 0 ]; then
    fl="hanya sebelum"; fs=hanya_sebelum
  elif [ "$o" -gt 0 ] && [ "$p" -eq 0 ]; then
    fl="hanya sesudah"; fs=hanya_sesudah
  elif [ "$g" -gt 0 ]; then
    fl="di dalam celah"; fs=di_dalam_celah
  else
    fl="tidak menyentuh 26 Nov"; fs=tidak_menyentuh_26_Nov
  fi
  echo "-- $f"
  echo "   record total=$tot | record 26Nov=$d26 | pre=$p | gap=$g | post=$o"
  echo "   record pertama : $mn  $(d "$mn")"
  echo "   record terakhir: $mx  $(d "$mx")"
  echo "   FLAG: $fl   (kombinasi pre=$p gap=$g post=$o)"
  echo "[RINGKAS] file=$f pre=$p gap=$g post=$o d26=$d26 first_epoch=$mn last_epoch=$mx flag=$fs"
done < "$TMP/perfile.tsv"

echo "-- ringkasan kontinuitas cakupan"
awk -F'\t' -v b="$EP_PRE_B" -v c="$EP_GAP_B" '$5+0<b+0 && $6+0>c+0 {print $1}' "$TMP/perfile.tsv" > "$TMP/spans.txt"
nsp=$(wc -l < "$TMP/spans.txt")
echo "[SPANS] jumlah_berkas_melewati_kedua_batas=$nsp daftar=$(paste -sd, "$TMP/spans.txt" 2>/dev/null || echo -)"
if [ "$nsp" -ge 1 ]; then
  echo "  Arti: minimal satu berkas rentangnya melewati 16:20:31 DAN 23:34:00,"
  echo "  sehingga A(gap)=0 tidak dapat dijelaskan oleh 'berkasnya tidak meng-cover jam itu'."
  echo "  CATATAN: berkas yang mengapit celah TETAPI 'record 26Nov=0' adalah tanda"
  echo "  paling kuat audit mati (aliran log ada di kedua sisi, kosong di tengah)."
else
  echo "  Arti: TIDAK ada berkas yang rentangnya melewati kedua batas. A(gap)=0 tetap"
  echo "  ambigu antara 'audit mati' dan 'berkas tidak meng-cover'; cek cadangan (bagian 4)."
fi

awk -F'\t' '{tp+=$2; tg+=$3; to+=$4} END{printf "[TOTAL] pre=%d gap=%d post=%d\n", tp+0, tg+0, to+0}' "$TMP/perfile.tsv"

# ---------------------------------------------------------------- 4 (b)
say "4. (b) INVENTARIS CADANGAN + BANDING HASH"
echo "df pada BACKUP_DIR:"
df -h "$BACKUP_DIR" 2>/dev/null | tail -2 || echo "  (df tidak tersedia)"
if [ -d "$BACKUP_DIR" ]; then
  echo "-- entri bernama *audit* (maks 3 level)"
  find "$BACKUP_DIR" -maxdepth 3 -iname '*audit*' 2>/dev/null | sort | head -60 \
    | while IFS= read -r p; do ls -la --time-style=full-iso "$p" 2>/dev/null; done
  echo "-- sha256 berkas cadangan (termasuk tarball)"
  find "$BACKUP_DIR" -maxdepth 3 -type f -iname '*audit*' 2>/dev/null | sort \
    | while IFS= read -r p; do sha256sum "$p" 2>/dev/null; done > "$TMP/backup_hash.txt"
  cat "$TMP/backup_hash.txt"
  awk '{h=$1; p=$0; sub(/^[0-9a-f]+ [ *]/,"",p); n=p; sub(/.*\//,"",n); print h"\t"n"\t"p}' \
    "$TMP/backup_hash.txt" > "$TMP/bh.tsv"
else
  echo "PERINGATAN: BACKUP_DIR '$BACKUP_DIR' tidak ada."
  : > "$TMP/bh.tsv"
fi

echo "-- banding berkas ROTASI LIVE vs cadangan"
echo "   (audit.log AKTIF sengaja DIKECUALIKAN: selalu berubah karena efek pengamat)"
n_sama=0; n_beda=0; n_hilang=0
for f in "$LOG_DIR"/audit.log.*; do
  [ -f "$f" ] || continue
  bn=$(basename "$f")
  h=$(sha256sum "$f" 2>/dev/null | awk '{print $1}')
  ms=$(awk -F'\t' -v b="$bn" '$2==b{print $1}' "$TMP/bh.tsv" 2>/dev/null)
  if [ -z "${ms:-}" ]; then
    st=HILANG
  elif printf '%s\n' "$ms" | grep -qx "$h"; then
    st=SAMA
  else
    st=BEDA
  fi
  printf '[HASH] %-24s %-6s live=%s\n' "$bn" "$st" "$h"
  case "$st" in
    SAMA)   n_sama=$((n_sama+1)) ;;
    BEDA)   n_beda=$((n_beda+1)) ;;
    HILANG) n_hilang=$((n_hilang+1)) ;;
  esac
done
echo "[HASH-TOTAL] sama=$n_sama beda=$n_beda hilang=$n_hilang (audit.log aktif dikecualikan)"

# ---------------------------------------------------------------- 5 (c)
say "5. (c) RIWAYAT BOOT — HIPOTESIS SAJA"
cat <<'HDR'
PERINGATAN: data ini hanya untuk menguji hipotesis penyebab (mis. reboot
yang mematikan audit), TIDAK membuktikan status audit.
HDR
echo "-- uptime -s"; command -v uptime >/dev/null 2>&1 && uptime -s || echo "  (uptime tidak tersedia)"
echo "-- last -x reboot shutdown (20 teratas)"
command -v last >/dev/null 2>&1 && last -x reboot shutdown 2>/dev/null | head -20 || echo "  (last tidak tersedia)"
echo "-- journalctl --list-boots (10 terakhir)"
command -v journalctl >/dev/null 2>&1 && journalctl --list-boots 2>/dev/null | tail -10 || echo "  (journalctl tidak tersedia)"

# ---------------------------------------------------------------- 6 (d)
say "6. (d) EVALUASI PRA-REGISTRASI AMBANG 4b"
echo "Ambang: EXECVE pertama setelah 2026-11-26 23:34:00 harus <= ${AMBANG_JAM} (delta <= $AMBANG_DETIK detik)"
fe2=$(awk -F'\t' -v c="$EP_GAP_B" '$2=="EXECVE" && $3+0>c+0 {print $3+0}' "$TMP/all.tsv" | sort -n | head -1)
if [ -z "${fe2:-}" ]; then
  echo "[AMBANG4B] fe2=- fe2_waktu=- delta_detik=- ambang=$AMBANG_DETIK hasil=TIDAK_DAPAT_DINILAI"
  echo "  Arti: tidak ada EXECVE setelah 23:34:00 di berkas mana pun. BUKAN LULUS, BUKAN GAGAL."
else
  delta=$(( fe2 - EP_GAP_B ))
  if [ "$delta" -le "$AMBANG_DETIK" ]; then hasil=LULUS; else hasil=GAGAL; fi
  echo "[AMBANG4B] fe2=$fe2 fe2_waktu=$(d "$fe2") delta_detik=$delta ambang=$AMBANG_DETIK hasil=$hasil"
  echo "  fe2 - 23:34:00 = $fe2 - $EP_GAP_B = $delta detik"
fi

# ---------------------------------------------------------------- 7
say "7. RINGKASAN TAMBALAN"
printf 'execve_di_gap (semua berkas)      = %s\n' "$(awk -F'\t' '{s+=$3} END{print s+0}' "$TMP/perfile.tsv")"
printf 'berkas_melewati_kedua_batas       = %s\n' "$(wc -l < "$TMP/spans.txt")"
printf 'banding_hash sama/beda/hilang     = %s/%s/%s\n' "$n_sama" "$n_beda" "$n_hilang"
echo
echo "CATATAN STATUS: keluaran ini BUKAN penutupan K-01. Syarat tetap: (i) bukti"
echo "mentah di bukti/, (ii) catatan/review_*.md mengusulkan penutupan, (iii) baru"
echo "kemudian Pembimbing menulis CLOSED di LEDGER.md."
echo "SELESAI (tambalan)."
