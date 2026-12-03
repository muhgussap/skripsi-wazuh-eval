#!/usr/bin/env bash
# =====================================================================
#  ronde_v3.sh — v3.1 (2026-12-03)
#
#  RIWAYAT VERSI
#  ---------------------------------------------------------------------
#   v3.0 (2026-12-01, commit ddc268a) draf awal, belum diuji.
#   v3.1 (2026-12-03) perbaikan setelah uji sintetis v1:
#     (1) record EXECVE dari UJI ASAP pre-flight tidak lagi dihitung ke
#         metrik fase (serial-nya dicatat lalu dikecualikan). Sebelumnya
#         satu record uji asap ikut terhitung sehingga "2 iterasi" bisa
#         terbaca 3 EXECVE.
#     (2) sub-tes Fase 3 dilabeli jujur: default = perintah shell lokal,
#         BUKAN Atomic Red Team; tersedia --art-manifest untuk sub-tes ART.
#     (3) gerbang opsional `ruleset_manager` (sha256 local_rules.xml di
#         manager) supaya Opsi A K-02 dapat dibuktikan memakai ruleset
#         default, bukan sekadar diasumsikan.
#     (4) artefak parsial tetap di-hash (SHA256SUMS.txt) saat abort kode 3.
#
#  RUNNER SATU RONDE untuk eksperimen Wazuh, protokol v3.
#  Skrip ini BARU. Skrip beku v1 TIDAK ditimpa:
#    verifikasi_k01_audit.sh  B91A5175E2159764BBFDC3AFC2F2076467A65C2E918C95409767195E76D415B1
#    tambalan_k01_audit.sh    5E33FCE49A8676536D88A5FDE1EB2A22DAA61E02A6DE5312EAAA259D4710909B
#    uji_tambalan_k01.sh      CCAF6960CF598BA97860AEB2E00EE38D022CE9ED908204685A0F4ED45560115B
#
#  PELAJARAN K-01 YANG DIPAKSA OLEH SKRIP INI
#  ---------------------------------------------------------------------
#  1. Pre-flight GAGAL-KERAS dicetak SEBELUM blok ukur apa pun, di berkas
#     bukti yang sama. Bila satu gate FAIL -> exit 2 dan TIDAK ada data
#     ronde yang ditulis. (K-01: guard lama hanya `systemctl is-active`.)
#  2. Semua angka EXECVE adalah DELTA JENDELA, bukan "total isi berkas".
#     (K-01: angka 983 adalah total isi audit.log, bukan delta run.)
#  3. Provenance ditulis di AWAL berkas bukti: sha256 skrip, host,
#     `date -Is`, `auditctl -s`, `auditctl -l`, `iptables-save`, hash
#     `ossec.conf`, versi Wazuh. (K-01: blok ini hilang sama sekali.)
#  4. Label HARUS sama dengan isinya; definisi tiap angka dicetak.
#     (K-01: label `execve_di_gap` padahal isinya record semua tipe.)
#  5. Tidak ada `truncate` log; pre-flight READ-ONLY (tidak memanggil
#     `auditctl -e`, `augenrules --load`, atau restart auditd).
#  6. Tidak ada tuning rule di sini (E0a/E0b/E2 belum boleh).
#
#  FASE
#  ---------------------------------------------------------------------
#   1  T1110.001  Hydra SSH ke 127.0.0.1 (kredensial salah)
#   2  BENIGN     dipecah: B-murni dan B-near-miss TERISOLASI
#   3  T1059.004  sub-tes shell berbeda per iterasi (offline, tidak destruktif)
#                 CATATAN JUJUR: default BUKAN Atomic Red Team. Bila ingin
#                 sub-tes ART, berikan --art-manifest <berkas> (satu perintah
#                 per baris, sudah tersedia offline di target).
#   4  T1046      nmap loopback
#  Fase 3 adalah fase yang dipakai untuk Opsi A (K-02).
#
#  KODE KELUAR
#  ---------------------------------------------------------------------
#   0 = ronde selesai, semua gate LULUS
#   1 = galat pemakaian / galat internal (tidak ada data ronde)
#   2 = PRE-FLIGHT GAGAL          (tidak ada data ronde ditulis)
#   3 = TELEMETRI RUNTUH saat ronde (data sebagian, ditandai RUNTUH)
#
#  PEMAKAIAN SINGKAT
#  ---------------------------------------------------------------------
#   sudo bash ronde_v3.sh --fase 3 --iterasi 10 --jeda 250
#   sudo bash ronde_v3.sh --fase 3 --dry-run
#   sudo bash ronde_v3.sh --bantuan
#
#  UJI SINTETIS (jangan dipakai untuk ronde resmi):
#   RONDE_V3_UJI=1 AUDIT_LOG_DIR=/tmp/fx/logs ... bash ronde_v3.sh ...
#   Mode uji menolak berjalan bila AUDIT_LOG_DIR menunjuk /var/log/audit.
# =====================================================================
set -u
set -o pipefail
LC_ALL=C
export LC_ALL

VERSI="ronde_v3.sh v3.1 (2026-12-03)"
PROTOKOL="v3"

# ---------------- jalur & alat (dapat ditimpa lewat environment) ------
MODE_UJI="${RONDE_V3_UJI:-0}"          # 1 = mode uji sintetis (fixture)
AUDIT_LOG_DIR="${AUDIT_LOG_DIR:-/var/log/audit}"
AUDITCTL="${AUDITCTL:-auditctl}"
IPTABLES_SAVE="${IPTABLES_SAVE:-iptables-save}"
SYSTEMCTL="${SYSTEMCTL:-systemctl}"
JOURNALCTL="${JOURNALCTL:-journalctl}"
OSSEC_CONF="${OSSEC_CONF:-/var/ossec/etc/ossec.conf}"
WAZUH_CONTROL="${WAZUH_CONTROL:-/var/ossec/bin/wazuh-control}"
MANAGER_HOST="${MANAGER_HOST:-192.168.56.10}"
MANAGER_USER="${MANAGER_USER:-wazuhadmin}"

# ---------------- parameter ronde (default protokol v3) --------------
FASE_SEL=""
ITERASI=10
JEDA=250                 # detik antar iterasi; Canon v3: >= 250
TIDUR_END=3              # sleep sebelum marker END
TUNGGU_ASAP=20           # batas tunggu uji asap EXECVE (detik)
WL_LEN=12                # entri wordlist baru per ronde (Canon: >= 12)
HYDRA_ATTEMPTS=5         # percobaan per iterasi (komparabilitas baseline)
HYDRA_THREADS=4
NEAR_MISS_JEDA=45        # isolasi antar sub-aktivitas B-near-miss
BENIGN_MURNI=5           # iterasi 1..N = B-murni, sisanya B-near-miss
MAKS_KOSONG=1            # abort bila N iterasi berturut-turut tanpa EXECVE
OUT_DIR=""
BUKTI=""
TAMBAHKAN=0
DRY=0
RESTART_MGR=0
HITUNG_AWAL=""
HITUNG_AKHIR=""
TARGET_USER="${RONDE_V3_TARGET_USER:-}"
EKSEK_USER="${RONDE_V3_EKSEK_USER:-}"
EKSEK_UID="${RONDE_V3_EKSEK_UID:-}"
ART_MANIFEST="${RONDE_V3_ART_MANIFEST:-}"   # opsional: sub-tes ART (satu perintah/baris)
ABAIKAN_FILE=""                              # serial EXECVE uji asap yang dikecualikan

# ---------------- state internal -------------------------------------
SESI_ID="$(date +%Y%m%dT%H%M%S)"
SKRIP_JALUR="$0"
PF_JML=0; PF_OK=0; PF_FAIL=0; PF_LEWAT=0
KERJA_EXIT=0

# ---------------- util dasar -----------------------------------------
# log(): tulis ke berkas bukti (fd 9) DAN ke layar, tanpa proses tambahan
# per baris (tee per baris terlalu lambat di Cygwin dan menambah jitter).
log()  {
  if [ "$BUKTI" = "-" ]; then
    printf '%s\n' "$*"
  else
    printf '%s\n' "$*" >&9
    printf '%s\n' "$*"
  fi
}
logs() { local l; while IFS= read -r l; do log "$l"; done; }
say()  { log ""; log "===== $* ====="; }
d()    { date -d "@$1" '+%F %T %Z' 2>/dev/null || echo "(epoch $1)"; }
kv()   { awk -v k="$1" '$1==k {print $2; exit}'; }
numeric() { case "${1:-}" in ''|*[!0-9]*) return 1;; *) return 0;; esac; }

baca_log() {
  case "$1" in
    *.gz) zcat -- "$1" 2>/dev/null ;;
    *)    cat  -- "$1" 2>/dev/null ;;
  esac
}

# ekstrak record audit -> TSV: tipe <TAB> epoch <TAB> serial <TAB> uid <TAB> key
# (tipe/epoch/serial dari header `type=T msg=audit(E.S:N)`; uid & key hanya
#  terisi pada record SYSCALL. uid=-1 berarti tidak ada/tidak diketahui.)
ekstrak() {
  awk '
  {
    s = $0
    sub(/^node=[^ ]+ /, "", s)
    if (s !~ /^type=/) next
    if (!match(s, /msg=audit\([0-9]+\.[0-9]+:[0-9]+\)/)) next
    r = substr(s, 6); i = index(r, " "); if (i < 2) next
    t = substr(r, 1, i - 1); sub(/:$/, "", t)
    m = substr(s, RSTART + 10, RLENGTH - 10)
    p = index(m, "."); ep = substr(m, 1, p - 1) + 0
    q = index(m, ":"); ser = substr(m, q + 1) + 0
    uid = -1; key = ""
    if (match(s, /(^| )uid=[0-9]+/)) { u = substr(s, RSTART, RLENGTH); sub(/.*uid=/, "", u); uid = u + 0 }
    if (match(s, /(^| )key="[^"]*"/)) { k = substr(s, RSTART, RLENGTH); sub(/.*key="/, "", k); sub(/"$/, "", k); key = k }
    printf "%s\t%d\t%d\t%d\t%s\n", t, ep, ser, uid, key
  }'
}

# Hitung metrik jendela [awal, akhir] dari SEMUA audit.log* (delta jendela).
# Cetak: "<exec_kerja> <execve_serial_total> <execdet_serial>"
#   exec_kerja        = serial unik `type=EXECVE` yang serial-nya juga muncul
#                       pada `type=SYSCALL` dengan uid = EKSEK_UID
#   execve_serial_total = serial unik `type=EXECVE` (semua uid)
#   execdet_serial    = serial unik `type=SYSCALL` ber-key "exec_detection"
# Serial di ABAIKAN_FILE (record uji asap pre-flight) TIDAK dihitung.
hitung_jendela() {
  local awal="$1" akhir="$2" f
  for f in "$AUDIT_LOG_DIR"/audit.log*; do
    [ -f "$f" ] || continue
    baca_log "$f" | ekstrak
  done | awk -v A="$awal" -v B="$akhir" -v U="$EKSEK_UID" -v XF="${ABAIKAN_FILE:-}" '
    BEGIN { if (XF != "") { while ((getline l < XF) > 0) if (l ~ /^[0-9]+$/) abaikan[l + 0] = 1; close(XF) } }
    { tipe=$1; ep=$2; ser=$3; uid=$4; key=$5
      if (ep < A || ep > B) next
      if (ser in abaikan) next
      if (tipe == "SYSCALL") {
        if (uid == U) kerja[ser] = 1
        if (key == "exec_detection") det[ser] = 1
      } else if (tipe == "EXECVE") { ex[ser] = 1 }
    }
    END {
      nk = 0; for (s in ex) if (s in kerja) nk++
      nx = 0; for (s in ex) nx++
      ne = 0; for (s in det) ne++
      printf "%d %d %d\n", nk, nx, ne
    }'
}

# Kumpulkan serial EXECVE pada jendela [awal, akhir] (untuk mengecualikan
# record uji asap dari metrik fase). Label: fungsi ini mengembalikan SERIAL,
# bukan jumlah record semua tipe.
kumpulkan_serial_execve() {
  local awal="$1" akhir="$2" f
  for f in "$AUDIT_LOG_DIR"/audit.log*; do
    [ -f "$f" ] || continue
    baca_log "$f" | ekstrak
  done | awk -v A="$awal" -v B="$akhir" '$1=="EXECVE" && $2>=A && $2<=B {print $3}'
}

# Jumlah record EXECVE baru sejak epoch t0 (untuk uji asap).
ada_execve_sejak() {
  local t0="$1" f mt n=0
  for f in "$AUDIT_LOG_DIR"/audit.log*; do
    [ -f "$f" ] || continue
    mt=$(stat -c %Y "$f" 2>/dev/null || echo 0)
    case "$mt" in ''|*[!0-9]*) mt=0;; esac
    [ "$mt" -ge $(( t0 - 5 )) ] || continue
    n=$(( n + $(baca_log "$f" | ekstrak | awk -v A="$t0" '$1=="EXECVE" && $2>=A {c++} END{print c+0}') ))
  done
  printf '%s\n' "$n"
}

bantuan() {
  cat <<'BANTUAN'
ronde_v3.sh — runner satu ronde (protokol v3)

  --fase 1|2|3|4|all     fase yang dijalankan (3 = T1059.004, Opsi A K-02)
  --iterasi N            jumlah iterasi per fase (default 10)
  --jeda DETIK           jeda antar iterasi (default 250; minimum 250)
  --out DIR              direktori artefak (default ~/hasil_eksperimen/v3_...)
  --bukti BERKAS         berkas bukti (default <out>/bukti_ronde_v3.txt; '-' = stdout)
  --tambahkan            izinkan menambah ke berkas bukti yang sudah ada
  --user NAMA            pengguna pengeksekusi beban kerja (default $SUDO_USER)
  --target-user NAMA     nama akun sasaran Hydra (default = --user)
  --wordlist N           panjang wordlist baru per ronde (default 12, minimum 12)
  --hydra-attempts N     percobaan Hydra per iterasi (default 5)
  --hydra-threads N      thread Hydra (default 4)
  --benign-murni N       iterasi 1..N fase 2 = B-murni (default 5)
  --near-miss-jeda DETIK isolasi B-near-miss (default 45)
  --tunggu-asap DETIK    batas tunggu uji asap EXECVE (default 20)
  --art-manifest BERKAS  Fase 3: satu perintah per baris sebagai sub-tes
                         (mis. sub-tes Atomic Red Team yang sudah offline).
                         Tanpa ini, sub-tes = perintah shell lokal (BUKAN ART).
  --maks-iterasi-kosong N abort bila N iterasi berturut tanpa EXECVE (default 1)
  --restart-manager      jeda diganti restart manager (butuh RONDE_MANAGER_RESTART_CMD)
  --dry-run              cetak rencana + pre-flight, tanpa menjalankan iterasi
  --hitung-jendela A B   READ-ONLY: cetak metrik jendela [A,B] lalu keluar
  -h, --bantuan          teks ini

Contoh (fase 3, ronde resmi):
  sudo bash ronde_v3.sh --fase 3 --iterasi 10 --jeda 250 \
       --out /home/targetuser/hasil_eksperimen/v3_fase3 --bukti /home/targetuser/hasil_eksperimen/v3_fase3/bukti.txt

Kode keluar: 0 ok | 1 pemakaian | 2 pre-flight gagal | 3 telemetri runtuh.
BANTUAN
}

parse_args() {
  local -a arg=()
  local a
  for a in "$@"; do
    case "$a" in
      --*=*) arg+=("${a%%=*}" "${a#*=}") ;;
      *)     arg+=("$a") ;;
    esac
  done
  set -- ${arg[@]+"${arg[@]}"}
  local SISA
  butuh2() { [ "$SISA" -ge 2 ] || { echo "ARGUMEN $1 BUTUH NILAI (lihat --bantuan)" >&2; exit 1; }; }
  while [ $# -gt 0 ]; do
    SISA=$#
    case "$1" in
      --fase)          butuh2 "$1"; FASE_SEL="$2"; shift 2 ;;
      --iterasi)       butuh2 "$1"; ITERASI="$2"; shift 2 ;;
      --jeda)          butuh2 "$1"; JEDA="$2"; shift 2 ;;
      --out)           butuh2 "$1"; OUT_DIR="$2"; shift 2 ;;
      --bukti)         butuh2 "$1"; BUKTI="$2"; shift 2 ;;
      --tambahkan)     TAMBAHKAN=1; shift ;;
      --user)          butuh2 "$1"; EKSEK_USER="$2"; shift 2 ;;
      --target-user)   butuh2 "$1"; TARGET_USER="$2"; shift 2 ;;
      --wordlist)      butuh2 "$1"; WL_LEN="$2"; shift 2 ;;
      --hydra-attempts) butuh2 "$1"; HYDRA_ATTEMPTS="$2"; shift 2 ;;
      --hydra-threads) butuh2 "$1"; HYDRA_THREADS="$2"; shift 2 ;;
      --benign-murni)  butuh2 "$1"; BENIGN_MURNI="$2"; shift 2 ;;
      --near-miss-jeda) butuh2 "$1"; NEAR_MISS_JEDA="$2"; shift 2 ;;
      --tunggu-asap)   butuh2 "$1"; TUNGGU_ASAP="$2"; shift 2 ;;
      --art-manifest)  butuh2 "$1"; ART_MANIFEST="$2"; shift 2 ;;
      --maks-iterasi-kosong) butuh2 "$1"; MAKS_KOSONG="$2"; shift 2 ;;
      --hitung-jendela)
                       [ "$SISA" -ge 3 ] || { echo "--hitung-jendela BUTUH 2 EPOCH (awal akhir)" >&2; exit 1; }
                       HITUNG_AWAL="$2"; HITUNG_AKHIR="$3"; shift 3 ;;
      --restart-manager) RESTART_MGR=1; shift ;;
      --dry-run)       DRY=1; shift ;;
      -h|--bantuan|--help) bantuan; exit 0 ;;
      *) echo "ARGUMEN TIDAK DIKENAL: $1 (lihat --bantuan)" >&2; exit 1 ;;
    esac
  done
}

validasi_args() {
  local salah=0
  case "$FASE_SEL" in
    1|2|3|4|all) : ;;
    "") echo "WAJIB: --fase 1|2|3|4|all" >&2; salah=1 ;;
    *) echo "FASE TIDAK VALID: '$FASE_SEL' (1|2|3|4|all)" >&2; salah=1 ;;
  esac
  numeric "$ITERASI"   && [ "$ITERASI" -ge 1 ]   || { echo "ITERASI harus >=1" >&2; salah=1; }
  numeric "$JEDA"                                 || { echo "JEDA harus angka" >&2; salah=1; }
  numeric "$WL_LEN"    && [ "$WL_LEN" -ge 12 ]    || { echo "WORDLIST harus >=12 (Canon v3)" >&2; salah=1; }
  numeric "$HYDRA_ATTEMPTS" && [ "$HYDRA_ATTEMPTS" -ge 1 ] || { echo "HYDRA-ATTEMPTS harus >=1" >&2; salah=1; }
  numeric "$TUNGGU_ASAP" && [ "$TUNGGU_ASAP" -ge 1 ] || { echo "TUNGGU-ASAP harus >=1" >&2; salah=1; }
  numeric "$MAKS_KOSONG" && [ "$MAKS_KOSONG" -ge 1 ] || { echo "MAKS-ITERASI-KOSONG harus >=1" >&2; salah=1; }
  numeric "$BENIGN_MURNI" || { echo "BENIGN-MURNI harus angka" >&2; salah=1; }
  [ "$salah" -eq 0 ] || exit 1

  local jeda_min=250
  if [ "$MODE_UJI" = "1" ]; then jeda_min="${RONDE_V3_UJI_JEDA_MIN:-0}"; fi
  if [ "$JEDA" -lt "$jeda_min" ]; then
    echo "JEDA=$JEDA DI BAWAH BATAS $jeda_min DETIK." >&2
    echo "Protokol v3 mewajibkan jeda >= 250 dtk, atau --restart-manager per iterasi." >&2
    [ "$MODE_UJI" = "1" ] || exit 1
  fi
  if [ "$RESTART_MGR" = "1" ] && [ -z "${RONDE_MANAGER_RESTART_CMD:-}" ]; then
    echo "--restart-manager membutuhkan RONDE_MANAGER_RESTART_CMD." >&2
    echo "Contoh: export RONDE_MANAGER_RESTART_CMD='ssh wazuhadmin@192.168.56.10 sudo systemctl restart wazuh-manager'" >&2
    exit 1
  fi
  if [ -n "$ART_MANIFEST" ]; then
    if [ ! -r "$ART_MANIFEST" ]; then
      echo "ART-MANIFEST tidak terbaca: $ART_MANIFEST" >&2; exit 1
    fi
    if [ "$(awk '!/^[[:space:]]*#/ && !/^[[:space:]]*$/' "$ART_MANIFEST" | wc -l | tr -d ' ')" -lt 1 ]; then
      echo "ART-MANIFEST kosong (tidak ada perintah): $ART_MANIFEST" >&2; exit 1
    fi
  fi
}

siapkan_dir() {
  if [ -z "$OUT_DIR" ]; then
    local dasar="/home/${EKSEK_USER:-targetuser}/hasil_eksperimen"
    [ -d "$(dirname "$dasar")" ] || dasar="$HOME/hasil_eksperimen"
    OUT_DIR="$dasar/v3_ronde_${SESI_ID}_fase${FASE_SEL}"
  fi
  mkdir -p "$OUT_DIR" "$OUT_DIR/ronde" || { echo "GAGAL membuat OUT_DIR=$OUT_DIR" >&2; exit 1; }
  if [ -z "$BUKTI" ]; then
    BUKTI="$OUT_DIR/bukti_ronde_v3.txt"
  fi
  if [ "$BUKTI" != "-" ]; then
    mkdir -p "$(dirname "$BUKTI")" || { echo "GAGAL membuat direktori bukti" >&2; exit 1; }
    if [ -s "$BUKTI" ] && [ "$TAMBAHKAN" != "1" ]; then
      echo "BERKAS BUKTI SUDAH ADA DAN TIDAK KOSONG: $BUKTI" >&2
      echo "Ini sengaja ditolak (pelajaran K-01: bukti campur tidak dapat dipisahkan)." >&2
      echo "Pakai berkas baru, atau --tambahkan bila memang ingin menambah." >&2
      exit 1
    fi
    : >> "$BUKTI" || { echo "GAGAL menulis $BUKTI" >&2; exit 1; }
    exec 9>>"$BUKTI" || { echo "GAGAL membuka $BUKTI" >&2; exit 1; }
  fi
}

kepala() {
  local est
  est=$(( ITERASI * (JEDA + 25) ))
  log "=================================================================="
  log " RONDE v3 — ${VERSI}"
  log " protokol=${PROTOKOL}  sesi=${SESI_ID}"
  log " mode=$([ "$MODE_UJI" = "1" ] && echo UJI_SINTETIS || echo PRODUKSI)"
  log " fase=${FASE_SEL}  iterasi=${ITERASI}  jeda=${JEDA} dtk"
  log " out=${OUT_DIR}"
  log " bukti=${BUKTI}"
  log "------------------------------------------------------------------"
  log " Rencana: ${ITERASI} iterasi x fase ${FASE_SEL}; perkiraan durasi"
  log " (kasar, tanpa beban kerja) ~ $(( est / 60 )) menit."
  log " Gate wajib: auditctl -s enabled=1 & lost=0; rule '-S execve' ada;"
  log " uji asap EXECVE; iptables IPT-SCAN-IN=1; agen Wazuh active;"
  log " selisih jam manager-target < 2 dtk; selisih EXECVE fase >= iterasi."
  log " Analisis (SISI MANAGER, tidak dijalankan skrip ini):"
  log "   ambang=level>=5  mitre=--strict-mitre  atribusi=markers_v3.tsv"
  log "   syarat laporan: Alert tak teratribusi = 0"
  log " Tidak ada truncate log; pre-flight read-only."
  log "=================================================================="
}

provensi() {
  local skrip sha sha2 host wkt ep zona os wv al_out n_exec n_total keys ipt_text ipt_sha
  skrip=$(readlink -f "$SKRIP_JALUR" 2>/dev/null || printf '%s' "$SKRIP_JALUR")
  sha=$(sha256sum -- "$skrip" 2>/dev/null | awk '{print $1}')
  [ -n "${sha:-}" ] || sha="TIDAK_TERUKUR"
  host=$(hostname 2>/dev/null || echo TIDAK_TERUKUR)
  wkt=$(date -Is); ep=$(date +%s); zona="$(date +%Z) $(date +%z)"

  al_out=$("$AUDITCTL" -l 2>/dev/null || true)
  n_exec=$(printf '%s\n' "$al_out" | grep -c -- '-S execve' || true)
  n_total=$(printf '%s\n' "$al_out" | grep -c . || true)
  keys=$(printf '%s\n' "$al_out" | grep -o 'key=[^ ]*' | sed 's/^key=//' | sort -u | paste -sd, - 2>/dev/null || true)
  ipt_text=$("$IPTABLES_SAVE" 2>/dev/null || true)
  ipt_sha=$(printf '%s' "$ipt_text" | sha256sum | awk '{print $1}')
  if [ -r "$OSSEC_CONF" ]; then os=$(sha256sum -- "$OSSEC_CONF" 2>/dev/null | awk '{print $1}'); else os="TIDAK_ADA"; fi
  wv=""
  if [ -x "$WAZUH_CONTROL" ]; then
    wv=$("$WAZUH_CONTROL" info 2>/dev/null | tr -d '"' | awk -F= '/^WAZUH_VERSION=/{print $2; exit}')
  fi
  [ -n "${wv:-}" ] || wv=$(dpkg-query -W -f='${Version}' wazuh-agent 2>/dev/null || true)
  [ -n "${wv:-}" ] || wv="TIDAK_TERUKUR"

  log "[PROV] versi=${VERSI}"
  log "[PROV] sha256_skrip=${sha}"
  log "[PROV] jalur_skrip=${skrip}"
  log "[PROV] host=${host}"
  log "[PROV] kernel=$(uname -sr 2>/dev/null || echo TIDAK_TERUKUR)"
  log "[PROV] waktu=${wkt} epoch=${ep} zona=${zona}"
  log "[PROV] pengguna=$(id -un 2>/dev/null || echo '?') uid=$(id -u 2>/dev/null || echo '?')"
  log "[PROV] mode=$([ "$MODE_UJI" = "1" ] && echo UJI_SINTETIS || echo PRODUKSI) fase=${FASE_SEL}"
  log "[PROV] auditctl_s=$(printf '%s\n' "$("$AUDITCTL" -s 2>/dev/null || true)" | tr '\n' '|')"
  log "[PROV] auditctl_l_total=${n_total} rule_execve=${n_exec}"
  log "[PROV] auditctl_l_sha256=$(printf '%s\n' "$al_out" | sha256sum | awk '{print $1}')"
  log "[PROV] auditctl_l_key=${keys:-TIDAK_ADA}"
  log "[PROV] iptables_save_sha256=${ipt_sha} baris=$(printf '%s\n' "$ipt_text" | grep -c . || true) ipt_scan_in=$(printf '%s\n' "$ipt_text" | grep -c 'IPT-SCAN-IN' || true)"
  log "[PROV] ossec_conf=${OSSEC_CONF} sha256=${os}"
  log "[PROV] wazuh_versi=${wv}"

  printf '%s\n' "$al_out" > "$OUT_DIR/prov_auditctl_l.txt" 2>/dev/null || true
  printf '%s\n' "$ipt_text" > "$OUT_DIR/prov_iptables_save.txt" 2>/dev/null || true
  printf '%s\n' "$("$AUDITCTL" -s 2>/dev/null || true)" > "$OUT_DIR/prov_auditctl_s.txt" 2>/dev/null || true
  {
    printf 'versi=%s\n' "$VERSI"
    printf 'sha256_skrip=%s\n' "$sha"
    printf 'host=%s\n' "$host"
    printf 'waktu=%s\n' "$wkt"
    printf 'epoch=%s\n' "$ep"
    printf 'ossec_conf_sha256=%s\n' "$os"
    printf 'wazuh_versi=%s\n' "$wv"
  } > "$OUT_DIR/prov_ringkas.txt" 2>/dev/null || true

  log "--- LAMPIRAN PROVENANCE: auditctl -s ---"
  printf '%s\n' "$("$AUDITCTL" -s 2>/dev/null || true)" | logs
  log "--- LAMPIRAN PROVENANCE: auditctl -l ---"
  printf '%s\n' "$al_out" | logs
  log "--- LAMPIRAN PROVENANCE: iptables-save ---"
  printf '%s\n' "$ipt_text" | logs
  log "--- AKHIR LAMPIRAN PROVENANCE ---"
}

pf() { # $1 nama, $2 OK|FAIL|LEWAT, $3 detail
  PF_JML=$(( PF_JML + 1 ))
  case "$2" in
    OK)    PF_OK=$(( PF_OK + 1 )) ;;
    LEWAT) PF_LEWAT=$(( PF_LEWAT + 1 )) ;;
    *)     PF_FAIL=$(( PF_FAIL + 1 )) ;;
  esac
  log "[PREFLIGHT] $1 $2 detail=$3"
}

sekarang_ns() {
  local v
  v=$(date +%s%N 2>/dev/null || true)
  case "$v" in
    ''|*[!0-9]*) echo $(( $(date +%s) * 1000000000 )) ;;
    *) echo "$v" ;;
  esac
}

# Selisih jam manager vs target. Metode EKSPLISIT dan dihitung, bukan tempelan.
# M1: `date +%s.%N` di manager via ssh (RONDE_MANAGER_EPOCH_CMD dapat menimpa).
# M2: `ntpdate -q <host manager>` (query saja, tidak menyetel jam).
# Keduanya gagal -> FAIL (tidak boleh lolos tanpa pengukuran).
hitung_selisih_jam() {
  SKEW_MS=""; RTT_MS=""; METODE=""
  if [ "$MODE_UJI" = "1" ] && [ -n "${RONDE_V3_UJI_SKEW:-}" ]; then
    SKEW_MS="$RONDE_V3_UJI_SKEW"; RTT_MS="0"; METODE="override_uji"
    return 0
  fi
  local camd t0 t1 out
  camd="${RONDE_MANAGER_EPOCH_CMD:-ssh -o BatchMode=yes -o ConnectTimeout=4 ${MANAGER_USER}@${MANAGER_HOST} 'date +%s.%N'}"
  t0=$(sekarang_ns)
  out=$(bash -c "$camd" 2>/dev/null | tr -d '\r' | tail -n 1)
  t1=$(sekarang_ns)
  if printf '%s' "$out" | grep -Eq '^[0-9]+(\.[0-9]+)?$'; then
    local hasil
    hasil=$(awk -v m="$out" -v a="$t0" -v b="$t1" 'BEGIN{ mid=(a+b)/2/1000000; rtt=(b-a)/1000000; printf "%.0f %.0f", m*1000-mid, rtt }')
    SKEW_MS=${hasil% *}; RTT_MS=${hasil#* }
    METODE="M1_ssh_date"
    return 0
  fi
  if command -v ntpdate >/dev/null 2>&1; then
    out=$(ntpdate -q "$MANAGER_HOST" 2>/dev/null | awk '/offset/ {for(i=1;i<=NF;i++) if($i=="offset"){print $(i+1)}}' | tail -n 1)
    if printf '%s' "$out" | grep -Eq '^-?[0-9]+(\.[0-9]+)?$'; then
      SKEW_MS=$(awk -v o="$out" 'BEGIN{printf "%.0f", o*1000}')
      RTT_MS="NA"; METODE="M2_ntpdate_q"
      return 0
    fi
  fi
  METODE="GAGAL"
  return 1
}

preflight() {
  local fase="$1" uid0 tzoff tzsrc eg egsrc as_out en lost al_out n_exec n_total
  local t0 t1 got n spes tawal
  PF_JML=0; PF_OK=0; PF_FAIL=0; PF_LEWAT=0
  ABAIKAN_FILE=""
  say "PREFLIGHT FASE $fase — gate gagal-keras (dicetak SEBELUM blok ukur)"

  # P1 hak akses
  uid0=$(id -u 2>/dev/null || echo '?')
  if [ "$uid0" = "0" ]; then
    pf root OK "uid=0"
  elif [ "$MODE_UJI" = "1" ]; then
    pf root LEWAT "mode_uji:uid=$uid0"
  else
    pf root FAIL "uid=$uid0; jalankan dengan: sudo bash ${SKRIP_JALUR} ..."
  fi

  # P2 zona waktu (gerbang yang sama dengan K-01, mencegah galat 8 jam)
  if [ "$MODE_UJI" = "1" ] && [ -n "${RONDE_V3_UJI_TZ_OFFSET:-}" ]; then
    tzoff="$RONDE_V3_UJI_TZ_OFFSET"; tzsrc="override_uji"
  else
    tzoff=$(date +%z); tzsrc="date +%z"
  fi
  if [ "$tzoff" = "+0800" ]; then
    pf tz_offset OK "nilai=${tzoff} sumber=${tzsrc}"
  else
    pf tz_offset FAIL "nilai=${tzoff} (harus +0800) sumber=${tzsrc}; cek timedatectl"
  fi

  if [ "$MODE_UJI" = "1" ] && [ -n "${RONDE_V3_UJI_EPOCH_GATE:-}" ]; then
    eg="$RONDE_V3_UJI_EPOCH_GATE"; egsrc="override_uji"
  else
    eg=$(date -d '2026-11-26 16:20:31' +%s 2>/dev/null || echo ERR); egsrc="date -d"
  fi
  if [ "$eg" = "1795681231" ]; then
    pf tz_epoch_gerbang OK "epoch=${eg} sumber=${egsrc}"
  else
    pf tz_epoch_gerbang FAIL "epoch=${eg} (harus 1795681231) sumber=${egsrc}; TZ/parse waktu salah"
  fi

  # P3 selisih jam manager vs target
  if hitung_selisih_jam && [ "$METODE" != "GAGAL" ]; then
    local abs st ket
    abs=${SKEW_MS#-}
    st=OK; ket=""
    if [ "$abs" -gt 2000 ]; then st=FAIL; ket=";selisih>2000ms"; fi
    if [ "$RTT_MS" != "NA" ] && [ "$RTT_MS" -gt 4000 ]; then
      st=FAIL; ket="${ket};rtt>4000ms(tak_cukup_presisi)"
    fi
    pf jam_manager "$st" "metode=${METODE} selisih=${SKEW_MS}ms rtt=${RTT_MS}ms ambang=2000ms${ket}"
  else
    pf jam_manager FAIL "tidak_ada_metode_terukur; set RONDE_MANAGER_EPOCH_CMD atau pasang ntpdate"
  fi

  # P4 status kernel audit (bukan systemctl: layanan bisa aktif saat enabled 0)
  as_out=$("$AUDITCTL" -s 2>/dev/null || true)
  if [ -z "$as_out" ]; then
    pf audit_status FAIL "auditctl -s kosong (butuh root / auditd tidak ada)"
    pf audit_enabled FAIL "tidak_dapat_dibaca"
    pf audit_lost FAIL "tidak_dapat_dibaca"
  else
    en=$(printf '%s\n' "$as_out" | kv enabled)
    lost=$(printf '%s\n' "$as_out" | kv lost)
    pf audit_status OK "auditctl -s terbaca"
    if [ "$en" = "1" ]; then
      pf audit_enabled OK "enabled=1"
    else
      pf audit_enabled FAIL "enabled=${en:-?} (harus 1; 0=tidak mencatat, 2=aktiv+immutable/bukan target protokol)"
    fi
    if [ "$lost" = "0" ]; then
      pf audit_lost OK "lost=0"
    else
      pf audit_lost FAIL "lost=${lost:-?} (record hilang -> hitungan delta tidak sah)"
    fi
  fi

  # P5 rule execve termuat
  al_out=$("$AUDITCTL" -l 2>/dev/null || true)
  n_exec=$(printf '%s\n' "$al_out" | grep -c -- '-S execve' || true)
  n_total=$(printf '%s\n' "$al_out" | grep -c . || true)
  if [ "${n_exec:-0}" -ge 1 ]; then
    pf audit_rule_execve OK "rule_execve=${n_exec} total_rule=${n_total}"
  else
    pf audit_rule_execve FAIL "tidak_ada_rule '-S execve' (total_rule=${n_total})"
  fi

  # P5b (opsional) ruleset manager — gerbang Opsi A K-02.
  # Tanpa variabel ini gate LEWAT dan hal itu DICETAK (tidak diverifikasi,
  # bukan berarti terverifikasi). Untuk Opsi A set:
  #   export RONDE_V3_HARAP_RULES_SHA=<sha256 local_rules.xml> atau TIDAK_ADA
  local rsha rcmd
  if [ -z "${RONDE_V3_HARAP_RULES_SHA:-}" ]; then
    pf ruleset_manager LEWAT "TIDAK_DIVERIFIKASI (set RONDE_V3_HARAP_RULES_SHA; Opsi A wajib memverifikasi ruleset default)"
  else
    rcmd="${RONDE_MANAGER_RULES_CMD:-ssh -o BatchMode=yes -o ConnectTimeout=4 ${MANAGER_USER}@${MANAGER_HOST} 'sha256sum /var/ossec/etc/rules/local_rules.xml 2>/dev/null || echo TIDAK_ADA'}"
    rsha=$(bash -c "$rcmd" 2>/dev/null | tr -d '\r' | awk 'NF>=1{print $1}' | tail -n 1)
    if [ "${rsha:-}" = "$RONDE_V3_HARAP_RULES_SHA" ]; then
      pf ruleset_manager OK "sha256_manager=${rsha} harap=${RONDE_V3_HARAP_RULES_SHA}"
    else
      pf ruleset_manager FAIL "sha256_manager=${rsha:-TIDAK_TERUKUR} harap=${RONDE_V3_HARAP_RULES_SHA} (Opsi A: pastikan local_rules.xml tidak aktif)"
    fi
  fi

  # P6 uji asap EXECVE (predikat: ADA record EXECVE BARU sesudah t0)
  t0=$(date +%s)
  log "[PF] uji_asap t0=${t0} perintah='sh -c id' tunggu=${TUNGGU_ASAP}dtk"
  if [ "$MODE_UJI" = "1" ]; then
    [ "${RONDE_V3_UJI_SMOKE_GAGAL:-0}" = "1" ] || uji_record "smoke"
  else
    ( sh -c 'id' >/dev/null 2>&1 ) || true
  fi
  n=0; got=0
  while [ "$n" -lt "$TUNGGU_ASAP" ]; do
    got=$(ada_execve_sejak "$t0")
    [ "${got:-0}" -gt 0 ] && break
    n=$(( n + 1 )); sleep 1
  done
  t1=$(date +%s)
  spes=0
  spes=$(hitung_jendela "$t0" "$t1" | awk '{print $2}')
  if [ "${got:-0}" -gt 0 ]; then
    pf uji_asap_execve OK "record_execve_baru=${got} muncul_dalam<=${n}dtk ambang=${TUNGGU_ASAP}dtk"
    # K-01/pelajaran uji v3: record uji asap adalah record NYATA tetapi BUKAN
    # beban kerja ronde. Serial-nya dicatat lalu dikecualikan dari metrik fase
    # agar "N iterasi" tidak terbaca "N+1 EXECVE".
    ABAIKAN_FILE="$OUT_DIR/preflight_abai_uji_asap.txt"
    kumpulkan_serial_execve "$t0" "$(date +%s)" | sort -n -u > "$ABAIKAN_FILE" 2>/dev/null || true
    log "[PF-INFO] uji_asap_serial_dikecualikan=$(wc -l < "$ABAIKAN_FILE" 2>/dev/null | tr -d ' ') berkas=${ABAIKAN_FILE}"
  else
    pf uji_asap_execve FAIL "0 record EXECVE baru dalam ${TUNGGU_ASAP}dtk (telemetri mati?)"
  fi
  log "[PF-INFO] uji_asap_catatan=predikat hanya 'ada EXECVE baru'; perintah 'id' tidak diidentifikasi satu per satu"
  log "[PF-INFO] execve_serial_total_jendela_asap=${spes:-0} (sebelum pengecualian; label = EXECVE, bukan semua tipe)"

  # P7 iptables
  local ipt
  ipt=$("$IPTABLES_SAVE" 2>/dev/null || true)
  if [ -z "$ipt" ]; then
    pf iptables_rule FAIL "iptables-save kosong (butuh root / nft?)"
  else
    local ipt_cnt
    ipt_cnt=$(printf '%s\n' "$ipt" | grep -c 'IPT-SCAN-IN' || true)
    if [ "${ipt_cnt:-0}" -eq 1 ] && printf '%s\n' "$ipt" | grep 'IPT-SCAN-IN' | grep -q -- '-j LOG'; then
      pf iptables_rule OK "jumlah=1 bentuk=-j_LOG"
    else
      pf iptables_rule FAIL "jumlah=${ipt_cnt:-0} (harus 1 aturan '-j LOG --log-prefix IPT-SCAN-IN')"
    fi
    log "[PF-INFO] iptables_limit=$(printf '%s\n' "$ipt" | grep 'IPT-SCAN-IN' | grep -o -- '--limit [^ ]*' | head -1) burst=$(printf '%s\n' "$ipt" | grep 'IPT-SCAN-IN' | grep -o -- '--limit-burst [0-9]*' | head -1)"
  fi

  # P8 agen Wazuh
  local ag=""
  ag=$("$SYSTEMCTL" is-active wazuh-agent 2>/dev/null | head -n 1 || true)
  if [ -z "$ag" ] && [ -x "$WAZUH_CONTROL" ]; then
    if "$WAZUH_CONTROL" status 2>/dev/null | grep -q 'wazuh-agentd is running'; then ag=active; fi
  fi
  if [ "$ag" = "active" ]; then
    pf agen_wazuh OK "systemctl=active"
  else
    pf agen_wazuh FAIL "systemctl=${ag:-?} (agen harus active agar alert sampai ke manager)"
  fi

  # P9 pengguna pengeksekusi (non-root agar perintah kerja dapat dibedakan
  #     dari perintah diagnostik skrip yang berjalan sebagai root)
  if numeric "${EKSEK_UID:-}" && [ "${EKSEK_UID}" != "0" ]; then
    pf eksek_user OK "user=${EKSEK_USER} uid=${EKSEK_UID}"
  else
    pf eksek_user FAIL "uid=${EKSEK_UID:-kosong} user=${EKSEK_USER:-kosong} (harus pengguna non-root yang ada)"
  fi

  # P10 alat yang dibutuhkan fase ini
  local -a butuh=() hilang=()
  case "$fase" in
    1) butuh=(hydra bash timeout logger) ;;
    2) butuh=(hydra bash timeout logger) ;;
    3) butuh=(bash sh timeout logger) ;;
    4) butuh=(nmap bash timeout logger) ;;
  esac
  local t
  for t in "${butuh[@]}"; do command -v "$t" >/dev/null 2>&1 || hilang+=("$t"); done
  if [ "${#hilang[@]}" -eq 0 ]; then
    pf alat_fase OK "alat=${butuh[*]}"
  else
    pf alat_fase FAIL "hilang=${hilang[*]}"
  fi
  if command -v runuser >/dev/null 2>&1 || command -v su >/dev/null 2>&1; then
    pf alat_runuser OK "runuser/su tersedia"
  else
    pf alat_runuser FAIL "runuser dan su tidak ditemukan"
  fi

  # P11 ruang disk
  local av
  av=$(df -Pk "$OUT_DIR" 2>/dev/null | awk 'NR==2{print $4}')
  if numeric "${av:-}" && [ "$av" -ge 204800 ]; then
    pf ruang_disk OK "tersedia_kb=${av} ambang_kb=204800"
  else
    pf ruang_disk FAIL "tersedia_kb=${av:-?} (butuh >= 204800 kB)"
  fi

  # P12 ossec.conf agent (provenance wajib)
  if [ "$MODE_UJI" = "1" ]; then
    pf ossec_conf LEWAT "mode_uji"
  elif [ -r "$OSSEC_CONF" ]; then
    pf ossec_conf OK "berkas_terbaca"
  else
    pf ossec_conf FAIL "tidak_terbaca: ${OSSEC_CONF}"
  fi

  # P13 blok provenance benar-benar berada di berkas bukti (cacat K-01)
  if [ "$BUKTI" = "-" ]; then
    pf provensi_blok LEWAT "bukti=stdout"
  else
    local nprov
    nprov=$(grep -c '^\[PROV\] ' "$BUKTI" 2>/dev/null || true)
    if numeric "${nprov:-}" && [ "$nprov" -ge 10 ]; then
      pf provensi_blok OK "baris_prov=${nprov}"
    else
      pf provensi_blok FAIL "baris_prov=${nprov:-0} (provenance tidak tertulis di berkas bukti)"
    fi
  fi

  # P14 direktori log audit terbaca
  if [ -d "$AUDIT_LOG_DIR" ] && [ -r "$AUDIT_LOG_DIR" ]; then
    local nf
    nf=$(ls -1 "$AUDIT_LOG_DIR"/audit.log* 2>/dev/null | wc -l | tr -d ' ')
    if [ "${nf:-0}" -ge 1 ]; then
      pf audit_log_dir OK "dir=${AUDIT_LOG_DIR} berkas=${nf}"
    else
      pf audit_log_dir FAIL "dir=${AUDIT_LOG_DIR} tidak berisi audit.log*"
    fi
  else
    pf audit_log_dir FAIL "dir=${AUDIT_LOG_DIR} tidak terbaca"
  fi

  log "[PREFLIGHT-RINGKAS] fase=${fase} diperiksa=${PF_JML} lulus=${PF_OK} lewat=${PF_LEWAT} gagal=${PF_FAIL}"
  printf '%s\t%s\t%s\t%s\t%s\n' "$fase" "$PF_JML" "$PF_OK" "$PF_FAIL" "$PF_LEWAT" >> "$OUT_DIR/preflight_ringkas.tsv"
  if [ "$PF_FAIL" -gt 0 ]; then
    log "[ABORT] tahap=preflight fase=${fase} gagal=${PF_FAIL} kode=2 data_ronde=TIDAK_DITULIS"
    log "Perbaiki gate FAIL di atas, lalu ulangi. Tidak ada data ronde yang ditulis."
    exit 2
  fi
  log "[PREFLIGHT-RINGKAS] hasil=LULUS (semua gate wajib terpenuhi)"
}

# ---- mode uji: menulis record audit PALSU ke fixture (tidak pernah ke log asli)
uji_record() {
  local label="$1" serf="$OUT_DIR/.serial" ep us ser
  ep=$(date +%s)
  us=$(date +%N 2>/dev/null | cut -c1-3)
  case "$us" in ''|*[!0-9]*) us=001 ;; esac
  ser=$(cat "$serf" 2>/dev/null || echo 1000)
  numeric "$ser" || ser=1000
  ser=$(( ser + 1 ))
  printf '%s\n' "$ser" > "$serf"
  {
    printf 'type=SYSCALL msg=audit(%s.%s:%s): arch=c000003e syscall=59 success=yes exit=0 items=2 ppid=1 pid=4 auid=%s uid=%s gid=%s euid=%s comm="uji" exe="/usr/bin/uji" key="exec_detection"\n' \
      "$ep" "$us" "$ser" "$EKSEK_UID" "$EKSEK_UID" "$EKSEK_UID" "$EKSEK_UID"
    printf 'type=EXECVE msg=audit(%s.%s:%s): argc=2 a0="uji" a1="%s"\n' "$ep" "$us" "$ser" "$label"
  } >> "$AUDIT_LOG_DIR/audit.log"
}

uji_exec() {
  local label="$1" n k=0
  n="${RONDE_V3_UJI_EXECVE_PER_ITER:-1}"
  numeric "$n" || n=1
  [ "$n" -gt 0 ] || return 0
  while [ "$k" -lt "$n" ]; do
    k=$(( k + 1 ))
    uji_record "${label}_${k}"
  done
}

acak() { printf '%s%s' "$RANDOM" "$RANDOM"; }

buat_wordlist() { # $1 fase -> set WL_FILE
  local f="$OUT_DIR/ronde/wordlist_fase${1}.txt" i=0
  WL_FILE="$f"
  : > "$f"
  while [ "$i" -lt "$WL_LEN" ]; do
    i=$(( i + 1 ))
    printf 'V3-%s-f%s-%02d-%s\n' "$SESI_ID" "$1" "$i" "$(acak)" >> "$f"
  done
  chmod 0644 "$f" 2>/dev/null || true
  log "[WORDLIST] berkas=$f entri=$(wc -l < "$f" | tr -d ' ') (semua baru: memuat sesi ${SESI_ID})"
}

potong_wl() { # $1 fase, $2 iterasi, $3 jumlah -> set WL_ITER
  local fase="$1" i="$2" jml="$3" mulai k=0
  WL_ITER="$OUT_DIR/ronde/wl_f${fase}_iter${i}.txt"
  mulai=$(( ((i - 1) * jml) % WL_LEN ))
  while [ "$k" -lt "$jml" ]; do
    sed -n "$(( (mulai + k) % WL_LEN + 1 ))p" "$WL_FILE"
    k=$(( k + 1 ))
  done > "$WL_ITER"
}

jalankan() { # $1=out $2=label $3=perintah
  local out="$1" label="$2" cmd="$3" t0 t1 rc
  t0=$(date +%s)
  if [ "$MODE_UJI" = "1" ]; then
    uji_exec "$label"; rc=0
  elif [ "$EKSEK_USER" = "root" ]; then
    timeout 200 bash -c "$cmd" >> "$out" 2>&1; rc=$?
  elif command -v runuser >/dev/null 2>&1; then
    timeout 200 runuser -u "$EKSEK_USER" -- bash -c "$cmd" >> "$out" 2>&1; rc=$?
  else
    timeout 200 su -s /bin/bash "$EKSEK_USER" -c "$cmd" >> "$out" 2>&1; rc=$?
  fi
  t1=$(date +%s)
  printf '[KERJA] label=%s t0=%s t1=%s exit=%s\n' "$label" "$t0" "$t1" "$rc" >> "$out"
  KERJA_EXIT="$rc"
}

SUBTES=(
  "bash -c 'printf ART-T1059-004-1'"
  "sh -c 'printf \"#!/bin/sh\nid >/dev/null 2>&1\n\" > /tmp/ronde_v3_art.sh && sh /tmp/ronde_v3_art.sh'"
  "bash -c 'ls -la /tmp'"
  "sh -c 'ps -eo pid,comm | head -n 6'"
  "bash -c 'cat /etc/os-release'"
  "sh -c 'wc -l /etc/passwd'"
  "bash -c 'hostname'"
  "sh -c 'env | head -n 5'"
  "bash -c 'uptime'"
  "sh -c 'sed -n 1p /etc/hostname'"
)

kerja_t1110() {
  local i="$1" out="$2" wl
  potong_wl 1 "$i" "$HYDRA_ATTEMPTS"
  wl="$WL_ITER"
  printf 'FASE 1 T1110.001 iter=%s user=%s wordlist=%s jumlah=%s\n' \
    "$i" "$TARGET_USER" "$wl" "$HYDRA_ATTEMPTS" >> "$out"
  jalankan "$out" "t1110_i${i}" "hydra -I -V -l '$TARGET_USER' -P '$wl' -t $HYDRA_THREADS -s 22 127.0.0.1 ssh"
}

kerja_benign() {
  local i="$1" out="$2" c
  if [ "$i" -le "$BENIGN_MURNI" ]; then
    printf 'FASE 2 BENIGN kelas=B_murni iter=%s\n' "$i" >> "$out"
    printf '%s\t%s\t%s\n' "$i" "B_murni" "$(date +%s)" >> "$OUT_DIR/ronde/kelas_benign.tsv"
    for c in "ls -1 /tmp" "df -P /" "cat /etc/hostname" "id -un" "whoami"; do
      jalankan "$out" "benign_murni_i${i}" "$c"
    done
  else
    printf 'FASE 2 BENIGN kelas=B_near_miss iter=%s isolasi=%sdtk\n' "$i" "$NEAR_MISS_JEDA" >> "$out"
    printf '%s\t%s\t%s\n' "$i" "B_near_miss" "$(date +%s)" >> "$OUT_DIR/ronde/kelas_benign.tsv"
    potong_wl 2 "$i" 2
    jalankan "$out" "near_miss_t1110_i${i}" "hydra -I -l '$TARGET_USER' -P '$WL_ITER' -t 1 -s 22 127.0.0.1 ssh"
    sleep "$NEAR_MISS_JEDA"
    jalankan "$out" "near_miss_t1059a_i${i}" "sh -c 'echo near-miss-benign'"
    jalankan "$out" "near_miss_t1059b_i${i}" "bash -c 'printf near-miss'"
    sleep "$NEAR_MISS_JEDA"
    jalankan "$out" "near_miss_t1046_i${i}" \
      "for p in 23456 23457 23458; do (exec 3<>/dev/tcp/127.0.0.1/\$p) 2>/dev/null; done"
  fi
}

kerja_t1059() {
  local i="$1" out="$2" n idx cmd sumber
  if [ -n "$ART_MANIFEST" ]; then
    n=$(awk '!/^[[:space:]]*#/ && !/^[[:space:]]*$/' "$ART_MANIFEST" | wc -l | tr -d ' ')
    numeric "$n" && [ "$n" -ge 1 ] || n=1
    idx=$(( (i - 1) % n ))
    cmd=$(awk '!/^[[:space:]]*#/ && !/^[[:space:]]*$/' "$ART_MANIFEST" | sed -n "$(( idx + 1 ))p")
    sumber="art_manifest"
  else
    n=${#SUBTES[@]}
    idx=$(( (i - 1) % n ))
    cmd="${SUBTES[$idx]}"
    sumber="daftar_lokal_bukan_art"
  fi
  printf 'FASE 3 T1059.004 iter=%s sumber=%s subtes=%s/%s perintah=%s\n' \
    "$i" "$sumber" "$(( idx + 1 ))" "$n" "$cmd" >> "$out"
  printf '%s\n' "$cmd" > "${out%.out}.cmd"
  jalankan "$out" "t1059_i${i}" "$cmd"
}

kerja_t1046() {
  local i="$1" out="$2"
  printf 'FASE 4 T1046 iter=%s perintah=nmap -Pn -sT -p 1-1024 127.0.0.1\n' "$i" >> "$out"
  jalankan "$out" "t1046_i${i}" \
    "nmap -Pn -sT -p 1-1024 -T4 --max-retries 1 --host-timeout 150s 127.0.0.1"
}

kerja() {
  local fase="$1" i="$2" out
  out="$OUT_DIR/ronde/f${fase}_iter${i}.out"
  : > "$out"
  case "$fase" in
    1) kerja_t1110 "$i" "$out" ;;
    2) kerja_benign "$i" "$out" ;;
    3) kerja_t1059 "$i" "$out" ;;
    4) kerja_t1046 "$i" "$out" ;;
  esac
}

marker() { # $1 fase, $2 iterasi, $3 EVENT
  local pesan="RONDE_V3 fase=$1 iter=$2 event=$3 epoch=$(date +%s) sesi=$SESI_ID"
  if [ "$MODE_UJI" != "1" ] && command -v logger >/dev/null 2>&1; then
    logger -t ronde_v3 "$pesan" 2>/dev/null || true
  fi
  printf '%s\t%s\t%s\t%s\t%s\n' "$(date -Is)" "$1" "$2" "$3" "$SESI_ID" \
    >> "$OUT_DIR/markers_v3.tsv"
  log "[MARKER] $pesan"
}

hitung_ipt() { # $1 awal, $2 akhir -> jumlah baris IPT-SCAN-IN atau TIDAK_TERUKUR
  local awal="$1" akhir="$2" n
  if ! command -v "$JOURNALCTL" >/dev/null 2>&1; then
    echo "TIDAK_TERUKUR"; return 0
  fi
  n=$("$JOURNALCTL" -k --since "@${awal}" --until "@${akhir}" 2>/dev/null | grep -c 'IPT-SCAN-IN' || true)
  numeric "${n:-}" || { echo "TIDAK_TERUKUR"; return 0; }
  printf '%s\n' "$n"
}

baca_state_cepat() { # set CE_EN, CE_LOST
  local out
  out=$("$AUDITCTL" -s 2>/dev/null || true)
  CE_EN=$(printf '%s\n' "$out" | kv enabled); CE_EN=${CE_EN:-?}
  CE_LOST=$(printf '%s\n' "$out" | kv lost); CE_LOST=${CE_LOST:-?}
}

jeda_atau_restart() { # $1 iterasi
  if [ "$RESTART_MGR" = "1" ]; then
    log "[JEDA] iter=$1 mode=restart_manager perintah='${RONDE_MANAGER_RESTART_CMD}'"
    bash -c "$RONDE_MANAGER_RESTART_CMD" >> "$OUT_DIR/ronde/manager_restart.log" 2>&1 || true
    local settle="${JEDA_SETTLE:-60}"
    log "[JEDA] iter=$1 settle=${settle}dtk (flush state manager)"
    sleep "$settle"
  else
    log "[JEDA] iter=$1 mode=sleep detik=$JEDA (tujuan: state rule manager flush)"
    sleep "$JEDA"
  fi
}

nama_fase() {
  case "$1" in
    1) echo "T1110.001_hydra_ssh_loopback" ;;
    2) echo "BENIGN_b_murni_dan_b_near_miss" ;;
    3) echo "T1059.004_shell_subtes_berbeda" ;;
    4) echo "T1046_nmap_loopback" ;;
  esac
}

daftar_fase() {
  case "$FASE_SEL" in
    all) printf '1 2 3 4' ;;
    *)   printf '%s' "$FASE_SEL" ;;
  esac
}

run_fase() {
  local fase="$1"
  say "FASE $fase — $(nama_fase "$fase")"
  preflight "$fase"
  buat_wordlist "$fase"

  local mulai_epoch mulai_iso
  mulai_epoch=$(date +%s); mulai_iso=$(date -Is)
  log "[FASE] fase=$fase nama=$(nama_fase "$fase") mulai=${mulai_iso} epoch=${mulai_epoch} iterasi=${ITERASI} jeda=${JEDA}"
  log "[FASE] eksekusi_user=${EKSEK_USER} uid=${EKSEK_UID} target_user=${TARGET_USER}"
  log "[UKUR] definisi: execve_kerja_serial = serial unik type=EXECVE dalam jendela yang serial-nya juga muncul pada type=SYSCALL dengan uid=${EKSEK_UID}; execve_serial_total = serial unik type=EXECVE semua uid; execdet_serial = serial unik type=SYSCALL ber-key exec_detection."
  log "[UKUR] sumber=semua berkas audit.log* (termasuk .gz); jendela inklusif; TIDAK ADA angka 'total isi berkas' dipakai."
  log "[UKUR] pengecualian=serial EXECVE dari uji asap pre-flight (${ABAIKAN_FILE:-tidak_ada}) tidak dihitung ke metrik fase."
  case "$fase" in
    2) log "[FASE] kelas: iterasi 1..${BENIGN_MURNI}=B_murni, sisanya=B_near_miss (isolasi ${NEAR_MISS_JEDA}dtk)" ;;
    3) if [ -n "$ART_MANIFEST" ]; then
         log "[FASE] subtes_sumber=art_manifest berkas=${ART_MANIFEST} sha256=$(sha256sum -- "$ART_MANIFEST" 2>/dev/null | awk '{print $1}')"
         log "[FASE] catatan_subtes=manifest disediakan Peneliti; skrip TIDAK memverifikasi isinya ART atau bukan"
       else
         log "[FASE] subtes_sumber=daftar_lokal_bukan_art jumlah=${#SUBTES[@]}"
         log "[FASE] catatan_subtes=sub-tes default adalah perintah shell lokal, BUKAN Atomic Red Team; juga TIDAK identik dengan sub-tes 26 Nov (tidak dapat dipulihkan)"
       fi ;;
    4) log "[FASE] catatan_telemetri=iptables LOG dibatasi --limit 1/sec --limit-burst 120 (lihat K-04)" ;;
  esac

  local i=0 prev=0 kosong=0 lost_awal
  baca_state_cepat; lost_awal="$CE_LOST"

  while [ "$i" -lt "$ITERASI" ]; do
    i=$(( i + 1 ))
    local t0 t1 rc hasil a b c delta ipt kelas status
    marker "$fase" "$i" START
    t0=$(date +%s)
    kerja "$fase" "$i"
    rc="$KERJA_EXIT"
    sleep "$TIDUR_END"
    t1=$(date +%s)
    marker "$fase" "$i" END

    baca_state_cepat
    CE_AG=$("$SYSTEMCTL" is-active wazuh-agent 2>/dev/null | head -n 1 || true)
    hasil=$(hitung_jendela "$mulai_epoch" "$t1"); [ -n "$hasil" ] || hasil="0 0 0"
    read -r a b c <<< "$hasil"
    delta=$(( a - prev )); prev="$a"
    ipt=$(hitung_ipt "$t0" "$t1")
    kelas="-"
    if [ "$fase" = "2" ]; then
      if [ "$i" -le "$BENIGN_MURNI" ]; then kelas="B_murni"; else kelas="B_near_miss"; fi
    fi

    status="OK"
    if [ "$delta" -le 0 ]; then status="KOSONG"; kosong=$(( kosong + 1 )); else kosong=0; fi
    if [ "$CE_EN" != "1" ]; then status="RUNTUH"; fi
    if [ "$CE_LOST" != "$lost_awal" ]; then status="ANOMALI_LOST"; fi
    if [ "$t1" -lt "$t0" ]; then status="ANOMALI_JAM"; fi
    if [ "$CE_AG" != "active" ]; then status="AGEN_MATI"; fi

    log "[TELEMETRI] iter=${i} t0=${t0} t1=${t1} detik=$(( t1 - t0 )) execve_kerja_delta=${delta} execve_kerja_kum=${a} execve_serial_total_kum=${b} execdet_serial_kum=${c} audit_enabled=${CE_EN} lost=${CE_LOST} agen=${CE_AG:-?} ipt=${ipt} exit_kerja=${rc} status=${status}"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$fase" "$i" "$t0" "$t1" "$kelas" "$delta" "$status" >> "$OUT_DIR/jendela.tsv"

    if [ "$CE_EN" != "1" ]; then
      log "[ABORT] tahap=ronde fase=${fase} iter=${i} sebab=audit_enabled_${CE_EN} kode=3"
      log "Telemetri runtuh di tengah ronde. Data sebelum titik ini TIDAK sah untuk recall."
      abort_ronde 3
    fi
    if [ "$CE_LOST" != "$lost_awal" ]; then
      log "[ABORT] tahap=ronde fase=${fase} iter=${i} sebab=lost_naik(${lost_awal}->${CE_LOST}) kode=3"
      log "Ada record audit hilang; delta tidak dapat dipercaya."
      abort_ronde 3
    fi
    if [ "$t1" -lt "$t0" ]; then
      log "[ABORT] tahap=ronde fase=${fase} iter=${i} sebab=jam_mundur(t0=${t0},t1=${t1}) kode=3"
      log "Jam sistem mundur di tengah iterasi (clock step). Jendela waktu tidak sah."
      abort_ronde 3
    fi
    if [ "$CE_AG" != "active" ]; then
      log "[ABORT] tahap=ronde fase=${fase} iter=${i} sebab=agen_wazuh_${CE_AG:-?} kode=3"
      log "Agen Wazuh tidak active di akhir iterasi; alert iterasi ini mungkin tidak sampai ke manager."
      abort_ronde 3
    fi
    if [ "$kosong" -ge "$MAKS_KOSONG" ]; then
      log "[ABORT] tahap=ronde fase=${fase} iter=${i} sebab=${kosong}_iterasi_tanpa_execve kode=3"
      log "Tidak ada EXECVE baru selama iterasi. Telemetri runtuh atau beban kerja gagal."
      abort_ronde 3
    fi

    if [ "$i" -lt "$ITERASI" ]; then
      jeda_atau_restart "$i"
    fi
  done

  local akhir_epoch akhir_iso hasil2 xa xb xc hasil_gate
  akhir_epoch=$(date +%s); akhir_iso=$(date -Is)
  hasil2=$(hitung_jendela "$mulai_epoch" "$akhir_epoch"); [ -n "$hasil2" ] || hasil2="0 0 0"
  read -r xa xb xc <<< "$hasil2"
  if [ "$xa" -ge "$ITERASI" ]; then hasil_gate=LULUS; else hasil_gate=GAGAL; fi
  log "[FASE-SELESAI] fase=${fase} selesai=${akhir_iso} epoch=${akhir_epoch} durasi=$(( akhir_epoch - mulai_epoch ))dtk"
  log "[AMBANG-V3] fase=${fase} iterasi=${ITERASI} execve_kerja_serial=${xa} execve_serial_total=${xb} execdet_serial=${xc} syarat_min=${ITERASI} hasil=${hasil_gate}"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$fase" "$ITERASI" "$xa" "$xb" "$xc" "$ITERASI" "$hasil_gate" >> "$OUT_DIR/fase_ringkas.tsv"
  if [ "$hasil_gate" = "GAGAL" ]; then
    log "[ABORT] tahap=ronde fase=${fase} sebab=execve_kerja_${xa}_lt_${ITERASI} kode=3"
    log "Selisih EXECVE per fase kurang dari jumlah iterasi. Ronde TIDAK sah."
    abort_ronde 3
  fi
}

# Hash artefak (dipakai juga saat abort agar data parsial tetap berintegritas).
hash_artefak() {
  [ -d "$OUT_DIR" ] || return 0
  {
    find "$OUT_DIR" -type f ! -name 'SHA256SUMS.txt' | sort \
      | while IFS= read -r f; do sha256sum -- "$f"; done
  } > "$OUT_DIR/SHA256SUMS.txt" 2>/dev/null || true
  log "[INTEGRITAS] sha256 berkas artefak (ditulis ke ${OUT_DIR}/SHA256SUMS.txt):"
  while IFS= read -r f; do log "[INTEGRITAS]   $f"; done < "$OUT_DIR/SHA256SUMS.txt" 2>/dev/null || true
}

abort_ronde() {
  local kode="${1:-3}"
  hash_artefak
  log "[SELESAI] kode_akhir=${kode} (ronde DIABORT; artefak parsial di-hash, TIDAK sah untuk recall)"
  exit "$kode"
}

ringkasan() {
  local f
  say "RINGKASAN RONDE"
  log "[AKHIR] sesi=${SESI_ID} waktu=$(date -Is) mode=$([ "$MODE_UJI" = "1" ] && echo UJI_SINTETIS || echo PRODUKSI)"
  log "[AKHIR] out=${OUT_DIR} bukti=${BUKTI}"
  if [ -s "$OUT_DIR/fase_ringkas.tsv" ]; then
    log "[AKHIR] tabel fase (fase|iterasi|execve_kerja|execve_total|execdet|syarat|hasil):"
    while IFS= read -r f; do log "[AKHIR]   $f"; done < "$OUT_DIR/fase_ringkas.tsv"
  fi
  if [ -s "$OUT_DIR/preflight_ringkas.tsv" ]; then
    while IFS= read -r f; do log "[AKHIR] preflight(fase|diperiksa|lulus|gagal|lewat): $f"; done < "$OUT_DIR/preflight_ringkas.tsv"
  fi

  hash_artefak
  log "[INTEGRITAS] sha256 skrip ini saat ini=$(sha256sum -- "$(readlink -f "$SKRIP_JALUR" 2>/dev/null || printf '%s' "$SKRIP_JALUR")" 2>/dev/null | awk '{print $1}')"
  log "[ARSIP] langkah wajib setelah ronde (JANGAN truncate log):"
  log "[ARSIP]   sudo tar czf ${OUT_DIR%/}.tar.gz -C $(dirname "$OUT_DIR") $(basename "$OUT_DIR")"
  log "[ARSIP]   sudo bash -c 'tar czf /home/${EKSEK_USER}/audit_backup_\$(date +%Y%m%dT%H%M%S).tar.gz -C /var/log audit'"
  log "[ARSIP]   salin keluar VM: scp <berkas>.tar.gz ke mesin Anda (di luar VM)"
  log "[ARSIP] analisis manager (manual): alerts.json + markers_v3.tsv + jendela.tsv,"
  log "[ARSIP]   ambang level>=5, --strict-mitre, wajib Alert tak teratribusi = 0."
  log "[SELESAI] kode=0"
}

resolve_eksek_user() {
  if [ -z "$EKSEK_USER" ]; then
    if [ -n "${SUDO_USER:-}" ] && [ "${SUDO_USER}" != "root" ]; then
      EKSEK_USER="$SUDO_USER"
    else
      EKSEK_USER="targetuser"
    fi
  fi
  [ -n "$TARGET_USER" ] || TARGET_USER="$EKSEK_USER"
  if [ -z "$EKSEK_UID" ]; then
    EKSEK_UID=$(id -u "$EKSEK_USER" 2>/dev/null || true)
  fi
}

main() {
  parse_args "$@"
  resolve_eksek_user

  # Mode read-only: hitung ulang metrik jendela tanpa menyentuh apa pun.
  if [ -n "$HITUNG_AWAL" ]; then
    if ! numeric "$HITUNG_AWAL" || ! numeric "$HITUNG_AKHIR"; then
      echo "--hitung-jendela: awal/akhir harus epoch numerik" >&2; exit 1
    fi
    if ! numeric "${EKSEK_UID:-}" || [ "$EKSEK_UID" = "0" ]; then
      echo "--hitung-jendela: EKSEK_UID tidak sah (isi RONDE_V3_EKSEK_UID)" >&2; exit 1
    fi
    local hh a1 a2 a3
    hh=$(hitung_jendela "$HITUNG_AWAL" "$HITUNG_AKHIR"); [ -n "$hh" ] || hh="0 0 0"
    read -r a1 a2 a3 <<< "$hh"
    printf '[HITUNG] dir=%s uid_eksek=%s awal=%s akhir=%s execve_kerja_serial=%s execve_serial_total=%s execdet_serial=%s\n' \
      "$AUDIT_LOG_DIR" "$EKSEK_UID" "$HITUNG_AWAL" "$HITUNG_AKHIR" "$a1" "$a2" "$a3"
    exit 0
  fi

  validasi_args
  siapkan_dir

  if [ "$MODE_UJI" = "1" ]; then
    local rl tolak=0
    rl=$(readlink -f "$AUDIT_LOG_DIR" 2>/dev/null || printf '%s' "$AUDIT_LOG_DIR")
    case "$AUDIT_LOG_DIR" in /var/log/audit|/var/log/audit/*) tolak=1 ;; esac
    case "$rl" in /var/log/audit|/var/log/audit/*) tolak=1 ;; esac
    if [ "$tolak" = "1" ]; then
      echo "DITOLAK: mode uji tidak boleh menunjuk /var/log/audit (log asli)." >&2
      echo "Arahkan AUDIT_LOG_DIR ke direktori fixture, mis. /tmp/fx/logs." >&2
      exit 1
    fi
    mkdir -p "$AUDIT_LOG_DIR" 2>/dev/null || true
  fi

  kepala
  provensi

  local fase
  if [ "$DRY" = "1" ]; then
    for fase in $(daftar_fase); do preflight "$fase"; done
    say "DRY-RUN"
    log "[DRY-RUN] pre-flight selesai; iterasi TIDAK dijalankan; tidak ada data ronde ditulis."
    log "[DRY-RUN] perintah nyata: sudo bash ${SKRIP_JALUR} --fase ${FASE_SEL} --iterasi ${ITERASI} --jeda ${JEDA}"
    ringkasan
    exit 0
  fi

  for fase in $(daftar_fase); do
    run_fase "$fase"
  done
  ringkasan
  exit 0
}

main "$@"
