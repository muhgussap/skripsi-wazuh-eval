#!/usr/bin/env bash
# ============================================================================
# ekstrak_16syscall_e0b1.sh
# Ekstraksi DETERMINISTIK 16 baris SYSCALL jendela Iterasi 1 r2 (design-set)
# untuk uji wazuh-logtest E0b-1 (rule 100310/100311), 13 Des 2026.
#
# Latar: arsip auditd di bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz
#        berformat ENRICHED, yaitu tiap baris diakhiri segmen \x1dARCH=x86_64
#        SYSCALL=execve AUID="targetuser" ... . Segmen itu TIDAK dipakai logtest,
#        sehingga harus dipotong pada byte 0x1D (unit separator).
#
# Gate (gagal keras -> exit non-nol):
#   G1 jumlah baris hasil = 16
#   G2 sha256 hasil potong = 7f5f4c9b701d92b1eedc1ed9b850d8e429f8af540a82948d8ab2375bc4a15e39
#   G3 sisa byte 0x1D pada hasil = 0
#   G4 (bila bukti logtest ada) hasil identik byte-per-byte dengan 16 `full event`
#      pada bukti/e0b1_logtest_20261213.txt, dan hash-nya sama
#
# Sifat: idempoten. Dapat dijalankan ulang kapan pun dengan hasil sama.
# Pemakaian:
#   bash skrip/ekstrak_16syscall_e0b1.sh [ARSIP] [DIR_KELUARAN]
# Default: ARSIP = <repo>/bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz
#          DIR_KELUARAN = ${TMPDIR:-/tmp}/e0b1_16syscall
# Catatan: skrip TIDAK menulis ke bukti/ maupun data/.
# ============================================================================
set -euo pipefail
export LC_ALL=C

EXPECTED_SHA="7f5f4c9b701d92b1eedc1ed9b850d8e429f8af540a82948d8ab2375bc4a15e39"
EXPECTED_SHA_UNTRIMMED="249ddbf8c477cd3515b151d80c3456c93804945f9ab43959b4930af154c0b99d"
EXPECTED_N=16
EPOCH_LO=1797056680
EPOCH_HI=1797056697

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_DIR=$(cd "${SCRIPT_DIR}/.." && pwd)

ARCHIVE="${1:-${REPO_DIR}/bukti/fase3_20261212_r2/audit_backup_fase3_20261212_r2.tar.gz}"
OUT_DIR="${2:-${TMPDIR:-/tmp}/e0b1_16syscall}"
OUT_FILE="${OUT_DIR}/iter1_16syscall.txt"
LOGTEST_EVIDENCE="${REPO_DIR}/bukti/e0b1_logtest_20261213.txt"

fail() { printf 'GAGAL: %s\n' "$*" >&2; exit 1; }

[ -f "${ARCHIVE}" ] || fail "arsip tidak ditemukan: ${ARCHIVE}"

WORK=$(mktemp -d "${TMPDIR:-/tmp}/e0b1_ekstrak.XXXXXX")
cleanup() { rm -rf "${WORK}"; }
trap cleanup EXIT

tar -xzf "${ARCHIVE}" -C "${WORK}" || fail "gagal mengekstrak arsip"
mkdir -p "${OUT_DIR}"

# --- Pemilihan 16 baris + pemotongan ekor 0x1D ------------------------------
# Kriteria (Canon §3 + paket Langkah B):
#   type=SYSCALL, key="exec_detection", success=yes, uid=1001, auid=1001,
#   exe salah satu dari /usr/bin/dash|/usr/bin/bash|/bin/sh|/bin/bash|pwsh,
#   epoch msg=audit() dalam [1797056680, 1797056697] (Iterasi 1 r2).
awk -v lo="${EPOCH_LO}" -v hi="${EPOCH_HI}" '
BEGIN {
  EXE["/usr/bin/dash"] = 1
  EXE["/usr/bin/bash"] = 1
  EXE["/bin/sh"]        = 1
  EXE["/bin/bash"]      = 1
  EXE["/opt/microsoft/powershell/7/pwsh"] = 1
  US = "\035"   # 0x1D (unit separator)
}
/^type=SYSCALL / {
  p = index($0, "msg=audit(")
  if (p == 0) next
  rest = substr($0, p + 10)          # "1797056680.372:5556): ..."
  dot = index(rest, ".")
  if (dot == 0) next
  secs = substr(rest, 1, dot - 1)
  gsub(/[^0-9]/, "", secs)
  if (secs == "") next
  ep = secs + 0
  if (ep < lo || ep > hi) next
  if ($0 !~ /key="exec_detection"/) next
  if ($0 !~ /success=yes/) next
  if (index($0, " uid=1001 ") == 0) next
  if (index($0, " auid=1001 ") == 0) next
  q = index($0, "exe=\"")
  if (q == 0) next
  s2 = substr($0, q + 5)
  e = index(s2, "\"")
  if (e == 0) next
  exe = substr(s2, 1, e - 1)
  if (!(exe in EXE)) next
  print    # baris utuh (masih + segmen \x1d) untuk pembanding hash
}
' "${WORK}"/audit/audit.log* > "${WORK}/raw16.txt"

# Potong ekor mulai byte 0x1D, lalu buang segmen itu sepenuhnya.
awk '
BEGIN { us = "\035" }
{
  u = index($0, us)
  if (u > 0) print substr($0, 1, u - 1)
  else       print $0
}
' "${WORK}/raw16.txt" > "${OUT_FILE}"

N_OUT=$(wc -l < "${OUT_FILE}" | tr -d ' ')
N_RAW=$(wc -l < "${WORK}/raw16.txt" | tr -d ' ')
SHA_OUT=$(sha256sum "${OUT_FILE}" | awk '{print $1}')
SHA_RAW=$(sha256sum "${WORK}/raw16.txt" | awk '{print $1}')
RESID=$(tr -cd '\035' < "${OUT_FILE}" | wc -c | tr -d ' ')

echo "=== EKSTRAKSI 16 SYSCALL E0b-1 (Iterasi 1 r2) ==="
echo "arsip            : ${ARCHIVE}"
echo "jendela epoch    : ${EPOCH_LO} .. ${EPOCH_HI} (inklusif)"
echo "berkas keluaran  : ${OUT_FILE}"
echo "baris terpilih   : ${N_RAW}"
echo "sha256 mentah    : ${SHA_RAW}   (16 baris, MASIH + segmen \\x1d)"
echo "sha256 potong    : ${SHA_OUT}"
echo "sisa byte 0x1D   : ${RESID}"
echo "--- 16 baris (setelah potong ekor 0x1D) ---"
cat -n "${OUT_FILE}"
echo "--- akhir daftar ---"

# --- Gate G1: jumlah baris --------------------------------------------------
[ "${N_OUT}" = "${EXPECTED_N}" ] || fail "G1 jumlah baris ${N_OUT} != ${EXPECTED_N}"

# --- Gate G2: sha256 hasil potong ------------------------------------------
[ "${SHA_OUT}" = "${EXPECTED_SHA}" ] || fail "G2 sha256 potong ${SHA_OUT} != ${EXPECTED_SHA}"

# --- Gate G3: tidak ada sisa 0x1D ------------------------------------------
[ "${RESID}" = "0" ] || fail "G3 masih ada ${RESID} byte 0x1D pada hasil"

# --- Info: hash mentah (tanpa potong) --------------------------------------
if [ "${SHA_RAW}" = "${EXPECTED_SHA_UNTRIMMED}" ]; then
  echo "INFO: hash mentah cocok dengan 249ddbf8...c99d (bukti deviasi D-02)"
else
  echo "PERINGATAN: hash mentah ${SHA_RAW} != 249ddbf8...c99d (tidak menggagalkan gate hash potong)"
fi

# --- Gate G4: identik dengan input yang dipakai wazuh-logtest --------------
if [ -f "${LOGTEST_EVIDENCE}" ]; then
  sed -n "s/^\tfull event: '\(.*\)'\$/\1/p" "${LOGTEST_EVIDENCE}" > "${WORK}/lt16.txt"
  N_LT=$(wc -l < "${WORK}/lt16.txt" | tr -d ' ')
  SHA_LT=$(sha256sum "${WORK}/lt16.txt" | awk '{print $1}')
  echo "bukti logtest    : ${LOGTEST_EVIDENCE}"
  echo "baris full event : ${N_LT}"
  echo "sha256 logtest   : ${SHA_LT}"
  if [ "${N_LT}" != "${EXPECTED_N}" ]; then
    fail "G4 bukti logtest memuat ${N_LT} full event != ${EXPECTED_N}"
  fi
  if ! cmp -s "${WORK}/lt16.txt" "${OUT_FILE}"; then
    fail "G4 hasil potong TIDAK identik dengan input logtest (cmp beda)"
  fi
  if [ "${SHA_LT}" != "${EXPECTED_SHA}" ]; then
    fail "G4 sha256 input logtest ${SHA_LT} != ${EXPECTED_SHA}"
  fi
  echo "G4: OK - hasil potong identik byte-per-byte dengan input wazuh-logtest"
else
  echo "G4: LEWAT - bukti logtest tidak ada (${LOGTEST_EVIDENCE})"
fi

echo "LULUS: ${EXPECTED_N} baris, sha256 ${SHA_OUT}, 0 sisa 0x1D"
