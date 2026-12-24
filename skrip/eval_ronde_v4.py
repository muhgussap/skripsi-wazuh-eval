#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eval_ronde_v4.py — PARSER LANGKAH-2 v4 (STATUS: DRAF, BELUM BEKU), turunan
eval_ronde_v3.py (1.0.0-beku-2026-12-19, sha256 339cf43e...). Versi 2.0.1-draf-2026-12-24.
Untuk ronde `skrip/ronde_v3.sh` Fase 1 (T1110.001), 2 (BENIGN), 3 (T1059.004), 4 (T1046).
Deklarasi D1-D8 di bawah tetap berlaku kecuali yang diubah eksplisit oleh D9-D14.
Semua baris keluaran tambahan v4 diawali "[V4]"; di luar baris itu dan blok kepala,
keluaran v4 identik dengan v3 untuk data satu-fase yang bersih bila kolom fase marker
cocok setelah normalisasi (uji regresi; lihat D9).

SIFAT BERKAS
  Ini adalah "kode langkah-2" yang diminta RB19-09 butir 8
  (`catatan/review_2026-12-19_bukti_D-H0-7.md` §4.3 butir 8): langkah pembacaan
  `alerts.json` + filter + atribusi + perhitungan metrik yang sebelumnya tidak
  punya nama/hash di dokumen mana pun. Berkas ini TIDAK menyentuh VM, TIDAK
  menjalankan ronde, dan TIDAK menulis ke `data/`, `bukti/`, atau arsip mana pun
  kecuali berkas `--json-out PATH` yang diminta eksplisit (D13); tanpa flag itu
  berkas ini hanya membaca berkas masukan dan mencetak ke stdout.

  Dasar (v3): ditulis 19 Des 2026 SETELAH data H0 18 Des 2026 dilihat; deklarasinya
  untuk H0 18 Des bersifat POST-HOC. v4 (draf) disusun 23-24 Des 2026, SESUDAH data
  H0 18 Des, H0U 21 Des, dan H1 23 Des dilihat; untuk Ronde Final v4 wajib dibekukan
  (commit + sidecar) SEBELUM arm default dijalankan (lihat D7).

======================================================================
8 DEKLARASI RB19-09 (satu berkas tunggal, eksplisit)
======================================================================

D1. SUMBER JENDELA. Jendela iterasi diambil dari `jendela.tsv` yang dihasilkan
    skrip beku `skrip/ronde_v3.sh:1006-1007` dengan 7 kolom:
        fase | iterasi | t0 | t1 | kelas | delta | status
    `t0` = detik epoch marker START (baris 979-980), `t1` = detik epoch akhir
    iterasi (baris 984), `kelas` hanya terisi pada fase 2 (`B_murni` /
    `B_near_miss`, baris 994-996), `delta` = `execve_kerja_delta` (telemetri,
    baris 991), `status` in {OK, KOSONG, RUNTUH, ANOMALI_LOST, ANOMALI_JAM,
    AGEN_MATI} (baris 998-1003). Jendela TIDAK dibuat tangan; berkasnya wajib
    disediakan lewat `--jendela` dan sha256-nya dicetak di kepala keluaran.
    Bila `--markers` (markers_v3.tsv) diberikan, marker START/END dipakai untuk
    memeriksa silang t0/t1 (selisih > `--toleransi-marker` detik dilaporkan).

D2. DUA JENDELA BERBEDA, DICETAK TERPISAH. Padding alert dan padding telemetri
    adalah dua hal yang berbeda dan TIDAK boleh disatukan:
      - jendela ALERT      = [t0 - pad_start .. t1 + pad_end]        (inklusif)
      - jendela TELEMETRI  = [t0 + pad_tele_start .. t1 + pad_tele_end] (inklusif)
    Keduanya dicetak per iterasi dengan teks yang dibangun dari NILAI VARIABEL
    AKTUAL (bukan string tetap), mis.
      jendela_alert=[1797601553-0 .. 1797601556+5] = [1797601553..1797601561]
    Inilah perbaikan RB19-10: label lama `(start-1s .. end+5s)` pada
    `eval_H0_lengkap_20261219.txt:102` tidak cocok dengan angka yang dicetak
    `[1797601553..1797601556]` (3 detik). Dengan skrip ini label selalu
    konsisten dengan angka, karena keduanya berasal dari variabel yang sama.

D3. SUMBER ALERT. Alert dibaca dari snapshot `alerts.json` yang diberikan lewat
    `--alerts` (satu blok fase = satu berkas). Nama berkas, jumlah baris, dan
    sha256 dicetak. Baris yang gagal di-parse TIDAK dibuang diam-diam: dihitung
    dan NOMOR BARIS-nya dicetak (`json_err`). Hal yang sama berlaku untuk
    `archives.json` (telemetri). `tz_err` (timestamp tanpa zona/tak terbaca)
    pada `alerts.json` DAN `archives.json` dihitung dan NOMOR BARIS-nya dicetak
    (tidak dilewati diam-diam).

D4. FILTER DAN ATURAN STATUS. Ambang = `rule.level >= --level` (default 5,
    sesuai `PRAREGISTRASI_H0_2026-12-18.md` §2 butir 3). Alert level < ambang
    adalah DERAU, bukan TP/FN/FP (`PRAREGISTRASI` §3.1 baris 42, §3.2 baris 49).
    Hanya iterasi dengan `status=OK` dihitung; `status != OK` berarti ronde
    TIDAK SAH (`PRAREGISTRASI` §2.5 baris 32), dilaporkan apa adanya tanpa skor
    parsial. Hal yang sama berlaku bila di jendela telemetri ada record dengan
    penanda `lost=N` dan N > 0 (`lost_max > 0`): fase TIDAK SAH dan TIDAK
    DIHITUNG (tanpa TP/FN/FP/TN/recall/FPR/CI/E-FP-311 parsial), tabel
    diagnostik telemetri per jendela tetap dicetak. Alert level >= ambang di
    dalam rentang sesi tetapi tidak masuk jendela iterasi mana pun = "tak
    teratribusi"; bila > 0 maka ronde TIDAK SAH (`PRAREGISTRASI` §2.4 baris 31).
    Alert di luar rentang sesi dilaporkan terpisah sebagai `di_luar_sesi` (bukan
    tak teratribusi). PEMISAHAN AGEN: alert agen target (`--agent-id`, default
    "001"; `--agent-name`, default "target-server-01") dihitung untuk TP/FP;
    alert agen NON-target (mis. manager 000) TIDAK dibuang dan TIDAK dicampur ke
    TP/FP — diringkas dan didaftar terpisah beserta agent.id/agent.name/
    rule.id/level/timestamp. Catatan: `PRAREGISTRASI` §2 butir 4 (baris 31)
    tidak menyebut agen; pemisahan ini deklarasi operasional yang eksplisit.

D5. DEFINISI `--strict-mitre`. Kolom yang dipakai: `rule.mitre.id` (array).
    `strict` = alert dihitung hanya bila array itu memuat ELEMEN PERSIS sama
    dengan `--teknik` (mis. `T1059.004`). Alert dengan beberapa teknik (mis.
    `5760` = `T1110.001` + `T1021.004`) dihitung untuk SETIAP teknik yang
    tercantum, bukan hanya yang pertama. `non-strict` = semua alert level >=
    ambang dihitung tanpa melihat teknik. Mode yang dipakai selalu dicetak.
    Catatan: `PRAREGISTRASI` §2 baris 30 dan §3.1 baris 40 hanya MENYEBUT
    `--strict-mitre`, tidak mendefinisikan kolomnya; definisi operasional ini
    adalah deklarasi post-hoc (RB19-09 butir 5) dan dicetak sebagai deklarasi.

D6. ZONA WAKTU. Atribusi HANYA memakai field `timestamp` alert (format
    `2026-12-18T20:57:02.709+0800`, UTC+8). `full_log` berstempel UTC
    (`Dec 18 12:57:02`) dan TIDAK PERNAH dipakai untuk atribusi; `full_log`
    hanya dibaca untuk (a) tampilan potongan teks, dan (b) penanda telemetri
    (`audit_enabled=0`, `lost=N`) pada `archives.json`. `timestamp` tanpa zona
    waktu atau tidak terbaca DITOLAK dan dihitung sebagai `tz_err` (tidak
    dicampur diam-diam). Zona keluaran: semua cetakan waktu memakai UTC+8
    (zona lab) dan/atau epoch mentah.

D7. KLAUSUL BEKU (v4). STATUS SAAT INI: DRAF - TIDAK BEKU; BELUM boleh dipakai untuk
    skor resmi. v4 dibekukan SEBELUM arm default Ronde Final dijalankan, dengan
    (a) commit git dan (b) sidecar SHA-256 `skrip/eval_ronde_v4.py.sha256` (format
    `sha256  nama`, LF, tanpa BOM), dan konstanta STATUS_BEKU diubah menjadi True
    pada commit pembekuan yang sama. Setelah data arm default dilihat, berkas ini
    DILARANG diubah. Setiap perubahan apa pun (termasuk komentar, urutan cetak, atau
    default padding) adalah DEVIASI yang wajib dilaporkan, dan hasil yang dihitung
    dengan versi berbeda WAJIB dilabeli "post-hoc". Status DRAF dicetak di header
    runtime selama STATUS_BEKU = False. Hasil v3 untuk H0 18 Des, H0U, dan H1 tidak
    berubah statusnya oleh keberadaan v4.

D8. PEMISAHAN METRIK KETAT. Keluaran default HANYA memuat definisi
    `PRAREGISTRASI_H0_2026-12-18.md` §3 (+ §5.2 untuk E-FP-311):
      - TP/FN unit T1059.004, recall, CI Wilson n=10   (§3.1 baris 40-41)
      - FP unit BENIGN, FPR, per subkelas, volume       (§3.2 baris 46-48)
      - E-FP-311 + CI Wilson per subkelas n=5           (§5.2 baris 86)
    Pelengkap yang juga dipra-registrasi dicetak di blok terpisah berlabel
    "[PELENGKAP — DIPRA-REGISTRASI]" pada KEDUA fase:
      - fase t1059: §3.1 baris 42 — derau alert level < ambang (bukan TP/FN);
        §3.1 baris 42 TIDAK meminta rincian rule_id/level, jadi itu tidak
        dicetak di blok pelengkap t1059.
      - fase BENIGN: §3.2 baris 49 — derau alert level < ambang + rincian per
        rule_id/level (bukan FP).
    Kedua blok pelengkap dimatikan oleh `--core-only`.
    Metrik lain — akurasi/F1/precision, histogram semua rule termasuk yang tak
    teratribusi, rincian tak teratribusi, dan sensitivitas `pad_end` ekstra —
    HANYA dicetak dengan `--include-posthoc` dan diberi label persis
    "post-hoc, tidak dipra-registrasi".

PEMETAAN ke `catatan/review_2026-12-19_bukti_D-H0-7.md` §4.3 butir 1-8
  butir 1 (sumber jendela)            -> D1
  butir 2 (dua padding)               -> D2
  butir 3 (sumber alert + hash)       -> D3
  butir 4 (filter level)              -> D4
  butir 5 (strict-mitre)              -> D5
  butir 6 (zona waktu)                -> D6
  butir 7 (aturan status)             -> D4 (bagian status)
  butir 8 (kode langkah-2 + hash)     -> berkas ini + sidecar SHA-256
  Ditambah klausul beku (butir 7 pada instruksi induk D-7) -> D7
  Ditambah pemisahan metrik (butir 8 pada instruksi induk D-7) -> D8

======================================================================
TAMBAHAN v4 (D9-D14) — D9-D13 menambah; D14 MENGETATKAN (dicatat sebagai perubahan)
======================================================================

D9. FILTER FASE. v3 tidak memfilter kolom `fase` pada jendela.tsv dan mengindeks
    marker hanya menurut nomor iterasi. v4 menormalkan fase ('03' == '3'); bila
    `--fase` numerik 1..4 dan jendela.tsv memuat >1 fase, hanya baris fase itu yang
    dipakai; setelah filter, v4 menolak keras (kode 2, status GALAT, tanpa skor) bila
    himpunan fase jendela != {fase arg} atau masih >1 fase. Marker dicocokkan per
    (fase, iterasi). Untuk berkas satu-fase yang kolom fase marker cocok setelah
    normalisasi, keluaran identik dengan v3; bila kolom fase marker berbeda/kosong,
    v4 menganggap marker tidak lengkap (gate) sedangkan v3 mencocokkan per iterasi.
D10. JENIS BARU. `--jenis t1110` (Fase 1) dan `--jenis t1046` (Fase 4), wajib
    `--teknik` (T1110.001 / T1046). Skor unit = iterasi dengan >=1 alert agen target,
    level >= ambang, di jendela alert, dan (strict) `rule.mitre.id` memuat ELEMEN
    PERSIS teknik itu (D5). Aturan identik dengan `t1059`.
D11. ATRIBUSI. Per iterasi: rule.id yang cocok teknik, pemisahan kustom
    (rule.id >= `--custom-min`, default 100000) vs bawaan, alert level >= ambang yang
    TIDAK cocok teknik ("bising lintas-teknik"; bukan TP dan bukan gerbang), dan alert
    sub-ambang per rule/level di dalam jendela. Pada BENIGN: sub-ambang per subkelas.
    FP=0 pada ruleset yang menurunkan level di bawah ambang adalah nol karena
    KONSTRUKSI; angka sub-ambang dicetak agar itu terlihat. Sensitivitas pad
    (`--include-posthoc --pad-end-extra`) pada v4 DISARING teknik (v3 tidak).
D12. TELEMETRI EVENT MENTAH (agen target saja). t1110: baris archives dengan
    "Failed password for" (utama; decoder sshd), "Invalid user" (decoder sshd), dan
    "authentication failure; logname=" (decoder sshd/pam) (total/unik/duplikat) dan
    margin terhadap `--harap-event` (default 5); t1046: baris "IPT-SCAN-IN IN="
    (utama; decoder kernel/iptables; default 20 = frequency 100211), anggaran rate
    limiter 120 + durasi iterasi, penanda SATURASI_LIMITER (rasio >= 0,9; wajar).
    Pencocokan event DIBATASI pada decoder yang relevan (D12/P-24-04): record
    auditd/solaris_bsm/EXECVE yang memuat teks perintah diagnosis (mis. `grep
    "IPT-SCAN-IN IN="`) tidak dihitung sebagai event firewall/sshd. Untuk Fase 1/4,
    bukti_telemetri TERBUKTI membutuhkan >= 1 baris event utama di jendela
    telemetri (bukan exec_detection); Fase 2/3 tetap exec_detection (D4).
    Ambang CUKUP/KURANG hanya diagnostik: ia memisahkan "rule tidak menyala" dari
    "event tidak cukup" dan tidak mengubah skor. `--bukti` (bukti_ronde_v3.txt)
    opsional: membaca `ipt=` per iterasi dari baris [TELEMETRI].
D13. KELUARAN MESIN. `--json-out PATH` menulis ringkasan tiap blok untuk
    `bandingkan_D_T.py`; sha256 berkas dicetak. Field blok mencakup parameter
    pembanding: `fase` (fase jendela ternormalisasi), `fase_arg`, `jenis`, `teknik`,
    `ruleset`, `ambang` dan `level` (nilai sama), `mitre_mode`, `pad`, `pad_tele`,
    `agent_id`, `agent_name`, `n_harap`, `custom_min`, `harap_event`,
    `markers_diberikan`, `markers_sha256`, `markers_status`
    (`COCOK`/`SELISIH`/`TIDAK_LENGKAP`/`TIDAK_DIBERIKAN`/None), `status_beku`,
    `versi_parser`, `telemetri_terbukti`, `gate` (semua alasan penolakan), `status`
    (`DIHITUNG`/`TIDAK_SAH`/`GALAT`); `x`/`n` hanya ada pada blok DIHITUNG.
D14. PENGETATAN (berbeda dari v3; setiap butir dicetak bila terpicu):
     a. Telemetri archives.json HANYA dari agen target (`--agent-id`); record agen lain
        (mis. manager 000) dihitung dan dilaporkan, tidak dicampur ke audit_enabled/lost
        maupun `ars_tz_err` (timestamp rusak agen non-target dilaporkan terpisah dan
        tidak membuat bukti_telemetri target TIDAK TERBUKTI).
     b. Agen target ditentukan oleh `agent.id`; `agent.name` hanya cek konsistensi
        (jumlah alert target dengan nama berbeda dicetak). v3 mensyaratkan keduanya.
     c. parse_ts: tanggal/offset mustahil menjadi tz_err (v3 crash); akhiran `Z` = UTC.
     d. alerts.json: json_err (selain baris kosong) atau tz_err > 0 -> SKOR TIDAK SAH
        (v3 hanya melaporkan). archives.json: json_err/tz_err > 0 -> telemetri TIDAK
        TERBUKTI.
     e. Marker: bila `--markers` diberikan, START+END setiap iterasi wajib ada; bila
        tidak lengkap -> cek_silang "TIDAK LENGKAP" dan SKOR TIDAK SAH (v3 mencetak
        COCOK walau marker kosong). Selisih > `--toleransi-marker` -> SELISIH dan
        juga menggerbang SKOR TIDAK SAH (P-24-03). Tanpa `--markers`, gate marker
        dilewati tetapi status/hash marker dicatat di JSON (`TIDAK_DIBERIKAN`/null);
        pembanding Ronde Final mewajibkan marker diberikan dan COCOK.
     f. jendela.tsv: duplikat (fase,iterasi), t0>t1, tumpang tindih jendela alert, atau
        jumlah != `--n-harap` (default 10) -> [GALAT] kode 2, tanpa skor.
     g. Dicetak: jumlah record archives agen target di luar semua jendela telemetri.

======================================================================
PEMAKAIAN
======================================================================
  # Fase BENIGN (Fase 2). Satu `--alerts` MEMBUKA satu blok fase baru;
  # flag kelompok setelahnya berlaku untuk blok itu.
  python3 eval_ronde_v4.py \\
    --ronde "Ronde Final arm D" \\
    --alerts  bukti/.../alerts.json \\
    --archives bukti/.../archives.json \\
    --jendela bukti/.../f2_jendela.tsv \\
    --markers bukti/.../f2_markers_v3.tsv \\
    --fase 2 --jenis benign \\
    --pad-start 0 --pad-end 5 --pad-tele-start 0 --pad-tele-end 0 \\
    --level 5 --mitre-mode strict --ruleset default \\
    --agent-id 001 --agent-name target-server-01

  # Fase T1059.004 (Fase 3)
  python3 eval_ronde_v4.py --ronde "Ronde Final arm D" \\
    --alerts .../alerts.json --archives .../archives.json \\
    --jendela .../f3_jendela.tsv --markers .../f3_markers_v3.tsv \\
    --fase 3 --jenis t1059 --teknik T1059.004

  # Metrik post-hoc (dilarang dipakai sebagai hasil pra-registrasi)
  python3 eval_ronde_v4.py ... --include-posthoc --pad-end-extra 0,5,30,60

  # UJI REGRESI PARSER (bukan hasil ronde). Flag `--uji-regresi-posthoc`
  # membuat BARIS PERTAMA dan BARIS TERAKHIR stdout PERSIS frasa
  #   UJI REGRESI PARSER POST-HOC, BUKAN HASIL H0
  # tanpa separator/tambahan apa pun di luar kedua baris itu (konstanta
  # FRASA_UJI_REGRESI). Isi di antaranya adalah keluaran biasa. Flag ini
  # HANYA untuk berkas uji/arsip yang sudah diketahui, TIDAK boleh dipakai
  # pada keluaran ronde H0/H1 resmi. Uji regresi H0 18 Des dijalankan HANYA
  # pada Fase 2 (BENIGN) dan pada data sintetis berlabel
  # "DATA SINTETIS — UJI UNIT PARSER"; angka Fase 3 18 Des tidak dicetak.

  `--ruleset {default,tuned,unknown}` (default `unknown`) hanya memengaruhi
  kalimat interpretasi E-FP-311: `default` -> "0 secara konstruksi" hanya
  dicetak bila E-FP-311 = 0 DAN ruleset default dinyatakan; `unknown` ->
  dicetak "TIDAK TERBUKTI" (tidak mengklaim apa pun).

BATAS
  - Skrip ini menerapkan gerbang ketidakabsahan yang dipra-registrasi untuk Ronde
    Final (D4 status jendela/atribusi, D14d json_err/tz_err alerts, D14e marker
    termasuk SELISIH, D14f validasi jendela, D9/B-24-03 kesesuaian fase) dan
    mencetak `SKOR=TIDAK SAH` atau `[GALAT]` tanpa skor parsial. Di luar gerbang
    itu ia bukan penentu sah/tidaknya seluruh ronde; ia melaporkan indikator apa
    adanya. archives.json json_err/tz_err (D14d) tidak menggerbang skor, tetapi
    menandai `bukti_telemetri` TIDAK TERBUKTI dan wajib dibaca.
  - Status telemetri per iterasi: Fase 2/3 "TERBUKTI" bila ada bukti dari
    `jendela.tsv` (status=OK, delta>=1), dari `archives.json` (record auditd dengan
    key `exec_detection` di jendela telemetri), tanpa penanda `audit_enabled=0` dan
    tanpa json_err/tz_err nyata pada archives.json (D14d; tz_err agen non-target
    dipisahkan D14a). Fase 1/4 memakai bukti baris event mentah teknik pada decoder
    yang relevan (D12), bukan exec_detection. Selain itu dicetak "TIDAK TERBUKTI".
    Telemetri tidak menggerbang skor, tetapi peringatan wajib dibaca.
  - Tanpa `--archives`, bukti telemetri selalu "TIDAK TERBUKTI".
  - `--json-out` menulis JSON ringkasan (D13); tanpa flag itu tidak ada berkas yang
    ditulis. Hash SHA-256 berkas masukan dicetak.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone

NAMA_BERKAS = "skrip/eval_ronde_v4.py"
VERSI = "2.0.1-draf-2026-12-24"
LABEL_POSTHOC = "post-hoc, tidak dipra-registrasi"
FRASA_UJI_REGRESI = "UJI REGRESI PARSER POST-HOC, BUKAN HASIL H0"
TZ_LAB = timezone(timedelta(hours=8))

RE_TS = re.compile(
    r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(\.\d+)?([+-])(\d{2}):?(\d{2})$"
)
RE_LOST = re.compile(r"\blost=(\d+)")

KUNCI_GLOBAL = {
    "--level": ("level", int),
    "--mitre-mode": ("mitre_mode", str),
    "--ronde": ("ronde", str),
    "--fp-rule-311": ("fp_rule_311", str),
    "--pad-end-extra": ("pad_end_extra", str),
    "--ruleset": ("ruleset", str),
    "--toleransi-marker": ("toleransi_marker", int),
    "--agent-id": ("agent_id", str),
    "--agent-name": ("agent_name", str),
    "--json-out": ("json_out", str),
    "--custom-min": ("custom_min", int),
}
KUNCI_KELOMPOK = {
    "--archives": ("archives", str),
    "--jendela": ("jendela", str),
    "--markers": ("markers", str),
    "--fase": ("fase", str),
    "--jenis": ("jenis", str),
    "--teknik": ("teknik", str),
    "--pad-start": ("pad_start", int),
    "--pad-end": ("pad_end", int),
    "--pad-tele-start": ("pad_tele_start", int),
    "--pad-tele-end": ("pad_tele_end", int),
    "--harap-event": ("harap_event", int),
    "--bukti": ("bukti", str),
    "--n-harap": ("n_harap", int),
}
KUNCI_BOOL = {
    "--include-posthoc": ("include_posthoc", True),
    "--core-only": ("core_only", True),
    "--uji-regresi-posthoc": ("uji_regresi", True),
}

DEFAULT = {
    "level": 5,
    "mitre_mode": "strict",
    "ronde": "TANPA_LABEL",
    "fp_rule_311": "100311",
    "pad_end_extra": "",
    "ruleset": "unknown",
    "toleransi_marker": 1,
    "include_posthoc": False,
    "core_only": False,
    "uji_regresi": False,
    "archives": None,
    "jendela": None,
    "markers": None,
    "fase": "?",
    "jenis": None,
    "teknik": None,
    "pad_start": 0,
    "pad_end": 5,
    "pad_tele_start": 0,
    "pad_tele_end": 0,
    "agent_id": "001",
    "agent_name": "target-server-01",
    "json_out": None,
    "custom_min": 100000,
    "harap_event": None,
    "bukti": None,
    "n_harap": 10,
}


# ----------------------------------------------------------------------------
# utilitas
# ----------------------------------------------------------------------------
def pct(x: float) -> str:
    return f"{x * 100:.1f}".replace(".", ",")


def fmt_ci(ci) -> str:
    return f"[{pct(ci[0])}; {pct(ci[1])}]%"


def wilson(x: int, n: int, z: float = 1.959963984540054):
    """CI Wilson 95% (dua sisi), sama seperti yang dipakai di catatan review."""
    if n <= 0:
        return (0.0, 1.0)
    p = x / n
    den = 1.0 + z * z / n
    pusat = p + z * z / (2 * n)
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (pusat - hw) / den), min(1.0, (pusat + hw) / den))


def sha256_berkas(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def parse_ts(teks):
    """Kembalikan epoch (float) atau None bila timestamp tanpa zona/tak terbaca/mustahil.

    v4 (D14c): tanggal/offset mustahil -> None (v3: ValueError); akhiran 'Z' = UTC.
    K-24-01: offset jam wajib 00..23 dan menit wajib 00..59 (mis. '+08:99' ditolak)."""
    if not isinstance(teks, str):
        return None
    s = teks.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    m = RE_TS.match(s)
    if not m:
        return None
    try:
        jam_off = int(m.group(4))
        menit_off = int(m.group(5))
        if not (0 <= jam_off <= 23 and 0 <= menit_off <= 59):
            return None
        dasar = datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")
        pecahan = float(m.group(2)) if m.group(2) else 0.0
        tanda = -1 if m.group(3) == "-" else 1
        offset = tanda * (jam_off * 3600 + menit_off * 60)
        return dasar.replace(tzinfo=timezone(timedelta(seconds=offset))).timestamp() + pecahan
    except (ValueError, OverflowError):
        return None


def jam_epoch(ep: float) -> str:
    return datetime.fromtimestamp(ep, TZ_LAB).strftime("%Y-%m-%dT%H:%M:%S%z")


def baca_jsonl(path: str):
    """Baca JSON-lines. Baris gagal parse TIDAK dibuang diam-diam.

    Mengembalikan (recs, errs, total, nomor_baris_recs) dengan `nomor_baris_recs`
    adalah daftar nomor baris (1-based) sejajar dengan `recs`.
    """
    recs = []
    errs = []
    nomor_recs = []
    total = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for nomor, baris in enumerate(f, 1):
            total += 1
            s = baris.strip()
            if not s:
                errs.append((nomor, "BARIS_KOSONG"))
                continue
            try:
                obj = json.loads(s)
            except Exception as e:  # noqa: BLE001 - dilaporkan, bukan disembunyikan
                errs.append((nomor, type(e).__name__))
                continue
            if not isinstance(obj, dict):
                errs.append((nomor, "BUKAN_OBJEK"))
                continue
            recs.append(obj)
            nomor_recs.append(nomor)
    return recs, errs, total, nomor_recs


def fmt_daftar_nomor(nomor, batas: int = 20) -> str:
    """Format daftar nomor baris; bila sangat banyak cetak total + N awal/akhir."""
    if not nomor:
        return "[]"
    if len(nomor) <= 2 * batas:
        return "[" + ", ".join(str(n) for n in nomor) + "]"
    awal = ", ".join(str(n) for n in nomor[:batas])
    akhir = ", ".join(str(n) for n in nomor[-batas:])
    return (f"[{awal}, ... , {akhir}]  (total={len(nomor)}; "
            f"{batas} pertama dan {batas} terakhir ditampilkan)")


def info_agen(r):
    a = r.get("agent") or {}
    return str(a.get("id", "")), str(a.get("name", ""))


def agen_target(r, agent_id: str, agent_name: str) -> bool:
    """True bila record berasal dari agen target (D14b).

    `agent.id` diperiksa lebih dulu: bila `--agent-id` tidak kosong, hanya
    `agent.id == agent_id` yang dianggap target (`agent.name` hanya cek konsistensi,
    bukan syarat). `agent.name` dipakai sebagai filter hanya bila `--agent-id` kosong.
    Bila keduanya kosong, tidak ada record yang dianggap target.
    """
    aid, anama = info_agen(r)
    # v4 (D14b): agent.id adalah filter utama; agent.name hanya dipakai bila id kosong.
    if agent_id:
        return aid == agent_id
    if agent_name:
        return anama == agent_name
    return False


def baca_jendela(path: str):
    """jendela.tsv: fase iterasi t0 t1 kelas delta status (ronde_v3.sh:1006-1007)."""
    baris_data = []
    catatan = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for nomor, baris in enumerate(f, 1):
            s = baris.rstrip("\r\n")
            if not s.strip() or s.lstrip().startswith("#"):
                continue
            kol = s.split("\t")
            if len(kol) < 7:
                catatan.append(f"baris {nomor}: kolom={len(kol)} (diharapkan 7) -> DILEWATI")
                continue
            try:
                iterasi = int(kol[1])
                t0 = int(kol[2])
                t1 = int(kol[3])
            except ValueError:
                catatan.append(f"baris {nomor}: kolom iterasi/t0/t1 bukan angka -> DILEWATI")
                continue
            try:
                delta = int(kol[5])
            except ValueError:
                delta = None
                catatan.append(f"baris {nomor}: delta bukan angka ('{kol[5]}')")
            baris_data.append(
                {
                    "fase": kol[0],
                    "iterasi": iterasi,
                    "t0": t0,
                    "t1": t1,
                    "kelas": kol[4],
                    "delta": delta,
                    "status": kol[6],
                    "nomor": nomor,
                }
            )
    return baris_data, catatan


def baca_markers(path: str):
    """markers_v3.tsv: waktu_iso fase iterasi START|END sesi."""
    hasil = {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for nomor, baris in enumerate(f, 1):
            s = baris.rstrip("\r\n")
            if not s.strip() or s.lstrip().startswith("#"):
                continue
            kol = s.split("\t")
            if len(kol) < 4:
                continue
            ep = parse_ts(kol[0])
            if ep is None:
                continue
            try:
                it = int(kol[2])
            except ValueError:
                continue
            hasil.setdefault((norm_fase(kol[1]), it), {})[kol[3].strip().upper()] = int(ep)  # v4 D9
    return hasil


def level_alert(r):
    try:
        return int(r.get("rule", {}).get("level"))
    except (TypeError, ValueError):
        return None


def id_rule(r):
    return str(r.get("rule", {}).get("id", "?"))


def teknik_alert(r):
    mitre = r.get("rule", {}).get("mitre", {}) or {}
    ids = mitre.get("id")
    if isinstance(ids, str):
        return [ids]
    if isinstance(ids, list):
        return [str(x) for x in ids]
    return []


# ----------------------------------------------------------------------------
# TAMBAHAN v4 (D9-D14). Semua baris keluaran tambahan diawali "[V4]".
# ----------------------------------------------------------------------------
STATUS_BEKU = True  # ubah HANYA saat pembekuan resmi (commit + sidecar); DRAF = False
ATAK = ("t1059", "t1110", "t1046")
JENIS_SAH = ("benign",) + ATAK
POLA_EVENT = {
    "t1110": {
        "failed_password": re.compile(r"Failed password for"),
        "invalid_user": re.compile(r"[Ii]nvalid user"),
        "pam_fail": re.compile(r"authentication failure; logname="),
    },
    "t1046": {"ipt": re.compile(r"IPT-SCAN-IN IN=")},
}
UTAMA = {"t1110": "failed_password", "t1046": "ipt"}
HARAP_EVENT_DEFAULT = {"t1110": 5, "t1046": 20}
IPT_BURST = 120  # iptables --limit-burst 120, --limit 1/sec (K-04; ronde_v3.sh catatan_telemetri)
RE_FASE_BUKTI = re.compile(r"^\[FASE\] fase=(\d)\b")
RE_TELE_IPT = re.compile(r"\[TELEMETRI\] iter=(\d+)\b.*?\bipt=(\S+)")
HASIL_JSON = []


def norm_fase(nilai):
    """Fase -> int bila angka ('03' == '3'), selain itu string ter-strip."""
    s = str(nilai).strip()
    try:
        return int(s)
    except ValueError:
        return s


def tambah(d, k, n=1):
    d[k] = d.get(k, 0) + n


def kustom(r, batas):
    try:
        return int(id_rule(r)) >= batas
    except ValueError:
        return False


def iter_jendela(jendela, ep, pad_s, pad_e):
    for j in jendela:
        if j["t0"] - pad_s <= ep <= j["t1"] + pad_e:
            return j["iterasi"]
    return None


def validasi_jendela(jendela, pad_s, pad_e, n_harap):
    """Daftar galat (kosong = sah): duplikat (fase,iterasi), t0>t1, tumpang tindih, jumlah."""
    galat = []
    kunci = {}
    for j in jendela:
        kunci.setdefault((norm_fase(j["fase"]), j["iterasi"]), []).append(j["nomor"])
        if j["t0"] > j["t1"]:
            galat.append(f"baris {j['nomor']}: t0>t1 ({j['t0']}>{j['t1']})")
    for k in sorted(kunci, key=str):
        if len(kunci[k]) > 1:
            galat.append(f"duplikat (fase,iterasi)={k} pada baris {kunci[k]}")
    urut = sorted(jendela, key=lambda j: (j["t0"], j["iterasi"]))
    for a, b in zip(urut, urut[1:]):
        if b["t0"] - pad_s <= a["t1"] + pad_e:
            galat.append(f"tumpang tindih jendela alert: iter {a['iterasi']} "
                         f"[{a['t0'] - pad_s}..{a['t1'] + pad_e}] vs iter {b['iterasi']} "
                         f"[{b['t0'] - pad_s}..{b['t1'] + pad_e}]")
    if n_harap and len(jendela) != n_harap:
        galat.append(f"jumlah jendela={len(jendela)} != --n-harap={n_harap}")
    return galat


def baca_bukti_ipt(path):
    """bukti_ronde_v3.txt -> {(fase, iterasi): nilai ipt (string)} dari baris [TELEMETRI]."""
    hasil = {}
    fase = None
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for baris in f:
            m = RE_FASE_BUKTI.match(baris)
            if m:
                fase = int(m.group(1))
                continue
            m = RE_TELE_IPT.search(baris)
            if m and fase is not None:
                hasil[(fase, int(m.group(1)))] = m.group(2)
    return hasil


def decoder_relevan(jenis, a):
    """P-24-04/D12: event mentah hanya dari decoder yang relevan, bukan EXECVE/auditd.

    t1046: record firewall/kernel (`kernel`, `iptables`, `firewall`); t1110: record
    sshd/PAM (`sshd`, `pam`, `auth`). Record auditd/solaris_bsm yang memuat teks
    perintah diagnosis (mis. `grep "IPT-SCAN-IN IN="`) TIDAK dihitung.
    """
    if a.get("auditd"):
        return False
    nama = str(a.get("dec_name") or "")
    parent = str(a.get("dec_parent") or "")
    loc = str(a.get("location") or "")
    if jenis == "t1046":
        return (nama in ("kernel", "iptables", "firewall")
                or parent in ("kernel", "iptables", "firewall")
                or loc in ("/var/log/kern.log", "/var/log/messages"))
    if jenis == "t1110":
        return nama in ("sshd", "pam", "auth") or parent in ("sshd", "pam", "auth")
    return False


def hitung_event_iter(jenis, jendela, ars_ep, ptel_s, ptel_e):
    """Hitung baris event mentah (agen target, decoder relevan) per iterasi."""
    hasil = {}
    for j in jendela:
        lo, hi = j["t0"] + ptel_s, j["t1"] + ptel_e
        rec = [a for a in ars_ep if lo <= a["ep"] <= hi and decoder_relevan(jenis, a)]
        d = {}
        for nama, rx in POLA_EVENT[jenis].items():
            baris = [a["fl"] for a in rec if rx.search(a["fl"])]
            d[nama] = {"total": len(baris), "unik": len(set(baris))}
        hasil[j["iterasi"]] = d
    return hasil


def blok_v4_event(keluar, jenis, grp, opt, jendela, ev):
    harap = grp["harap_event"] if grp["harap_event"] is not None else HARAP_EVENT_DEFAULT[jenis]
    ipt_bukti = baca_bukti_ipt(grp["bukti"]) if grp["bukti"] else {}
    keluar("[V4]")
    keluar(f"[V4] TELEMETRI EVENT MENTAH (D12; agen target saja; diagnostik, BUKAN gerbang skor) "
           f"jenis={jenis} utama={UTAMA[jenis]} harap_unik>={harap}")
    if not grp["archives"]:
        keluar("[V4]   archives.json tidak diberikan -> event TIDAK TERBUKTI")
        return {"harap": harap, "per_iter": [], "tersedia": False}
    if grp["bukti"]:
        keluar(f"[V4]   bukti = {grp['bukti']} (sha256 {sha256_berkas(grp['bukti'])})")
    hasil = []
    for j in jendela:
        e = ev[j["iterasi"]]
        u = e[UTAMA[jenis]]
        status = "CUKUP" if u["unik"] >= harap else "KURANG"
        if jenis == "t1110":
            ekstra = (f" | invalid_user={e['invalid_user']['unik']} pam_fail={e['pam_fail']['unik']}"
                      f" | margin_vs_harap={u['unik'] - harap:+d}")
        else:
            anggaran = IPT_BURST + (j["t1"] - j["t0"])
            rasio = u["unik"] / anggaran if anggaran else 0.0
            ekstra = f" | anggaran_limiter={IPT_BURST}+{j['t1'] - j['t0']}={anggaran} rasio={rasio:.2f}"
            if rasio >= 0.9:
                ekstra += " SATURASI_LIMITER (wajar; bukan kegagalan nmap/rule)"
            ekstra += f" ipt_bukti_ronde={ipt_bukti.get((norm_fase(j['fase']), j['iterasi']), 'TIDAK_ADA')}"
        keluar(f"[V4]   iter {j['iterasi']:>2}: {UTAMA[jenis]} total={u['total']} unik={u['unik']} "
               f"duplikat={u['total'] - u['unik']} harap={harap} -> {status}{ekstra}")
        hasil.append({"iterasi": j["iterasi"], "status": status, "hitung": e})
    kurang = [h["iterasi"] for h in hasil if h["status"] == "KURANG"]
    keluar(f"[V4]   iterasi_event_kurang = {kurang} ({len(kurang)}/{len(jendela)}); "
           "FN pada iterasi ini tidak dapat langsung dibaca sebagai rule gagal.")
    return {"harap": harap, "per_iter": hasil, "tersedia": True, "iterasi_kurang": kurang}


def blok_v4_serang(keluar, jenis, teknik, jendela, per_iter, cocok, alerts_target,
                   ambang, pad_s, pad_e, opt, n):
    batas = opt["custom_min"]
    sub = {j["iterasi"]: {} for j in jendela}
    for ep, r in alerts_target:
        lvl = level_alert(r)
        if lvl is None or lvl >= ambang:
            continue
        it = iter_jendela(jendela, ep, pad_s, pad_e)
        if it is not None:
            tambah(sub[it], f"{id_rule(r)}/L{lvl}")
    keluar("[V4]")
    keluar("[V4] ATRIBUSI PER RULE ID PER ITERASI (D11; bukan metrik pra-registrasi)")
    keluar(f"[V4]   kustom = rule.id >= {batas}; bawaan = lainnya; sub_ambang = level<{ambang} di jendela alert")
    detail = []
    tpk = tpb = hanya_k = hanya_b = bising = 0
    for j in jendela:
        it = j["iterasi"]
        hit = cocok[it]
        ids_hit = {id(r) for _, r in hit}
        rid = {}
        for _, r in hit:
            tambah(rid, id_rule(r))
        ada_k = any(kustom(r, batas) for _, r in hit)
        ada_b = any(not kustom(r, batas) for _, r in hit)
        lain = {}
        for _, r in per_iter[it]:
            if id(r) not in ids_hit:
                tambah(lain, f"{id_rule(r)}/L{level_alert(r)}/{','.join(teknik_alert(r)) or '-'}")
        bising += sum(lain.values())
        tpk += 1 if ada_k else 0
        tpb += 1 if ada_b else 0
        hanya_k += 1 if (ada_k and not ada_b) else 0
        hanya_b += 1 if (ada_b and not ada_k) else 0
        keluar(f"[V4]   iter {it:>2}: TP={'YA' if hit else 'TIDAK'} cocok={dict(sorted(rid.items()))}"
               f" kustom={'YA' if ada_k else 'TIDAK'} bawaan={'YA' if ada_b else 'TIDAK'}"
               f" | bising_lintas_teknik={dict(sorted(lain.items()))} | sub_ambang={dict(sorted(sub[it].items()))}")
        detail.append({"iterasi": it, "tp": bool(hit), "cocok": rid, "kustom": ada_k, "bawaan": ada_b,
                       "bising_lintas_teknik": lain, "sub_ambang": sub[it]})
    keluar(f"[V4]   TP_unit_kustom  = {tpk}/{n}  CI Wilson 95% = {fmt_ci(wilson(tpk, n))}")
    keluar(f"[V4]   TP_unit_bawaan  = {tpb}/{n}  CI Wilson 95% = {fmt_ci(wilson(tpb, n))}")
    keluar(f"[V4]   hanya_kustom = {hanya_k}/{n}; hanya_bawaan = {hanya_b}/{n}"
           " (iterasi TP yang hanya dijelaskan oleh satu golongan rule)")
    keluar(f"[V4]   bising_lintas_teknik (alert level>={ambang} tak cocok {teknik}; bukan TP, bukan gerbang) = {bising}")
    if opt["ruleset"] == "default":
        keluar("[V4]   ruleset=default: TP_unit_kustom = 0 secara KONSTRUKSI (tidak ada rule kustom); bukan temuan.")
    sens = {}
    if opt["include_posthoc"] and opt["pad_end_extra"]:
        for pe in [x.strip() for x in opt["pad_end_extra"].split(",") if x.strip()]:
            try:
                pe_i = int(pe)
            except ValueError:
                continue
            hit_it = []
            for j in jendela:
                if any(j["t0"] - pad_s <= ep <= j["t1"] + pe_i
                       and level_alert(r) is not None and level_alert(r) >= ambang
                       and (opt["mitre_mode"] != "strict" or teknik in teknik_alert(r))
                       for ep, r in alerts_target):
                    hit_it.append(j["iterasi"])
            sens[pe_i] = hit_it
            keluar(f"[V4]   sensitivitas pad_end=+{pe_i}s (DISARING teknik {teknik}; {LABEL_POSTHOC}) "
                   f"iter_hit={hit_it} (n={len(hit_it)}/{n})")
    return {"tp_kustom": tpk, "tp_bawaan": tpb, "hanya_kustom": hanya_k, "hanya_bawaan": hanya_b,
            "bising_lintas_teknik": bising, "per_iter": detail,
            "sensitivitas_pad": {str(k): v for k, v in sens.items()}}


def blok_v4_benign(keluar, jendela, alerts_target, ambang, pad_s, pad_e, per_iter, opt):
    batas = opt["custom_min"]
    per_kelas = {}
    for ep, r in alerts_target:
        lvl = level_alert(r)
        if lvl is None or lvl >= ambang:
            continue
        it = iter_jendela(jendela, ep, pad_s, pad_e)
        if it is None:
            continue
        kelas = next(j["kelas"] for j in jendela if j["iterasi"] == it)
        tambah(per_kelas.setdefault(kelas, {}), f"{id_rule(r)}/L{lvl}")
    kustom_ge = sum(1 for j in jendela for _, r in per_iter[j["iterasi"]] if kustom(r, batas))
    keluar("[V4]")
    keluar(f"[V4] SUB-AMBANG DALAM JENDELA PER SUBKELAS (D11; level<{ambang}; BUKAN FP)")
    for k in sorted(per_kelas):
        keluar(f"[V4]   subkelas {k:<12} sub_ambang={dict(sorted(per_kelas[k].items()))}")
    if not per_kelas:
        keluar("[V4]   tidak ada alert sub-ambang di jendela")
    keluar(f"[V4]   alert_kustom_ge_ambang_di_jendela = {kustom_ge}")
    if per_kelas:
        keluar("[V4]   catatan: FP=0 disertai alert sub-ambang > 0 berarti nol karena AMBANG (konstruksi), "
               "bukan karena event tidak muncul.")
    return {"sub_ambang_per_kelas": per_kelas, "kustom_ge_ambang": kustom_ge}

# ----------------------------------------------------------------------------
# evaluasi satu blok fase
# ----------------------------------------------------------------------------
def evaluasi(grp, opt, keluar):
    fase = grp["fase"]
    jenis = grp["jenis"]
    ambang = opt["level"]
    pad_s = grp["pad_start"]
    pad_e = grp["pad_end"]
    ptel_s = grp["pad_tele_start"]
    ptel_e = grp["pad_tele_end"]

    keluar(f"### BLOK FASE: fase={fase} jenis={jenis} ronde={opt['ronde']}")
    keluar(f"ambang_level={ambang} mitre_mode={opt['mitre_mode']} ruleset={opt['ruleset']}")
    fase_arg = norm_fase(fase)
    rj = {
        "fase": fase_arg,  # sementara; diperbarui ke fase jendela setelah pembacaan (B-24-03)
        "fase_arg": fase_arg,
        "jenis": jenis, "ronde": opt["ronde"], "ruleset": opt["ruleset"],
        "ambang": ambang, "level": ambang, "mitre_mode": opt["mitre_mode"],
        "pad": [pad_s, pad_e], "pad_tele": [ptel_s, ptel_e],
        "agent_id": opt["agent_id"], "agent_name": opt["agent_name"],
        "n_harap": grp["n_harap"], "custom_min": opt["custom_min"],
        "harap_event": grp["harap_event"], "teknik": grp["teknik"],
        "status": "DIHITUNG", "gate": [],
        "versi_parser": VERSI, "status_beku": STATUS_BEKU,
        "telemetri_terbukti": None,
        "markers_diberikan": bool(grp["markers"]),
        "markers_sha256": None, "markers_status": None,
        "jendela_sha256": sha256_berkas(grp["jendela"]),
        "alerts_sha256": sha256_berkas(grp["alerts"]),
        "archives_sha256": sha256_berkas(grp["archives"]) if grp["archives"] else None,
    }
    HASIL_JSON.append(rj)
    gate_v4 = []
    if jenis in ATAK:
        if not grp["teknik"]:
            keluar(f"[GALAT] jenis={jenis} memerlukan --teknik (mis. T1059.004).")
            rj["status"] = "GALAT"
            rj["gate"] = ["teknik kosong: --teknik wajib untuk jenis serangan"]
            return 2
        keluar(f"teknik={grp['teknik']}")

    # ---- D1: sumber jendela -------------------------------------------------
    jendela, catatan_jendela = baca_jendela(grp["jendela"])
    n_baris_semua = len(jendela)
    filter_fase = False
    fase_semua = sorted({norm_fase(j["fase"]) for j in jendela}, key=str)
    fase_arg_num = fase_arg if isinstance(fase_arg, int) else None
    if fase_arg_num in (1, 2, 3, 4) and len(fase_semua) > 1:
        jendela = [j for j in jendela if norm_fase(j["fase"]) == fase_arg_num]
        filter_fase = True
    fase_set = sorted({norm_fase(j["fase"]) for j in jendela}, key=str)
    alasan_fase = []
    if (fase_arg not in ("?", None)) and fase_set != [fase_arg]:
        alasan_fase.append(
            f"--fase={fase_arg!r} tidak cocok dengan fase jendela {fase_set or '[]'} (D9/B-24-03)")
    if len(fase_set) > 1:
        alasan_fase.append(
            f"jendela memuat >1 fase {fase_set} tanpa filter --fase numerik 1..4 (D9)")
    if len(fase_set) == 1:
        rj["fase"] = fase_set[0]
    elif not fase_set:
        rj["fase"] = None
    else:
        rj["fase"] = fase_set
    keluar("")
    keluar("[D1] SUMBER JENDELA (ronde_v3.sh:1006-1007; 7 kolom)")
    keluar(f"  jendela      = {grp['jendela']}")
    keluar(f"  sha256       = {sha256_berkas(grp['jendela'])}")
    keluar(f"  baris_data   = {len(jendela)}")
    for c in catatan_jendela:
        keluar(f"  catatan      = {c}")
    if filter_fase:
        keluar(f"[V4] filter_fase={fase}: {len(jendela)} dari {n_baris_semua} baris jendela dipakai (D9)")
    if not jendela:
        keluar("[GALAT] jendela.tsv tidak berisi baris data yang sah.")
        rj["status"] = "GALAT"
        rj["gate"] = list(gate_v4) + ["jendela kosong: tidak ada baris data sah"]
        if alasan_fase:
            rj["gate"] += [f"jendela_galat: {g}" for g in alasan_fase]
            for g in alasan_fase:
                keluar(f"[GALAT] FASE_JENDELA_TIDAK_VALID: {g}")
        return 2
    if alasan_fase:
        for g in alasan_fase:
            keluar(f"[GALAT] FASE_JENDELA_TIDAK_VALID: {g}")
        keluar("[V4] tanpa skor (D9/B-24-03).")
        rj["status"] = "GALAT"
        rj["gate"] = list(gate_v4) + [f"jendela_galat: {g}" for g in alasan_fase]
        return 2
    galat_jendela = validasi_jendela(jendela, pad_s, pad_e, grp["n_harap"])
    if galat_jendela:
        rj["status"] = "GALAT"
        rj["gate"] = list(gate_v4) + [f"jendela_galat: {g}" for g in galat_jendela]
        for g in galat_jendela:
            keluar(f"[GALAT] JENDELA_TIDAK_VALID: {g}")
        keluar("[V4] tanpa skor (D14f).")
        return 2
    fase_di_jendela = sorted({j["fase"] for j in jendela})
    keluar(f"  kolom_fase   = {','.join(fase_di_jendela)} (argumen --fase={fase})")

    if grp["markers"]:
        mk = baca_markers(grp["markers"])
        beda = []
        for j in jendela:
            m = mk.get((norm_fase(j["fase"]), j["iterasi"]), {})  # v4 D9
            for nama, nilai in (("START", j["t0"]), ("END", j["t1"])):
                if nama in m:
                    d = abs(m[nama] - nilai)
                    if d > opt["toleransi_marker"]:
                        beda.append(f"iter {j['iterasi']} {nama}: marker={m[nama]} jendela={nilai} selisih={d}s")
        hilang = [f"iter {j['iterasi']} {nm}" for j in jendela for nm in ("START", "END")
                  if nm not in mk.get((norm_fase(j["fase"]), j["iterasi"]), {})]
        sha_marker = sha256_berkas(grp["markers"])
        rj["markers_sha256"] = sha_marker
        keluar(f"  markers      = {grp['markers']} (sha256 {sha_marker})")
        if beda:
            status_marker = "SELISIH"
            status_cek = "SELISIH: " + "; ".join(beda)
        elif hilang:
            status_marker = "TIDAK_LENGKAP"
            status_cek = f"TIDAK LENGKAP: hilang {len(hilang)} dari {2 * len(jendela)} ({'; '.join(hilang)})"
        else:
            status_marker = "COCOK"
            status_cek = "COCOK"
        rj["markers_status"] = status_marker
        keluar(f"  cek_silang   = {status_cek}")
        keluar(f"[V4]   marker_terpakai = {2 * len(jendela) - len(hilang)} dari {2 * len(jendela)} (D14e)")
        if beda:
            gate_v4.append("markers SELISIH: " + "; ".join(beda))
        if hilang:
            gate_v4.append(f"markers tidak lengkap: hilang {len(hilang)} dari {2 * len(jendela)}")
    else:
        rj["markers_status"] = "TIDAK_DIBERIKAN"
        keluar("  markers      = TIDAK DIBERIKAN (cek silang marker dilewati)")

    # ---- D2: deklarasi dua padding -----------------------------------------
    keluar("")
    keluar("[D2] BATAS JENDELA — ALERT vs TELEMETRI (dua hal berbeda, TIDAK disatukan)")
    keluar(f"  jendela_alert     = [t0{pad_s:+d} .. t1{pad_e:+d}]  inklusif  (pad_start={pad_s}, pad_end={pad_e})")
    keluar(f"  jendela_telemetri = [t0{ptel_s:+d} .. t1{ptel_e:+d}]  inklusif  (pad_tele_start={ptel_s}, pad_tele_end={ptel_e})")

    # ---- D3: sumber alert ---------------------------------------------------
    alerts, err_a, total_a, alerts_nomor = baca_jsonl(grp["alerts"])
    keluar("")
    keluar("[D3] SUMBER ALERT + json_err (baris gagal parse TIDAK dibuang diam-diam)")
    keluar(f"  alerts       = {grp['alerts']}")
    keluar(f"  sha256       = {sha256_berkas(grp['alerts'])}")
    keluar(f"  baris_total  = {total_a}  terbaca = {len(alerts)}  json_err = {len(err_a)}")
    if err_a:
        daftar = ", ".join(f"{n}:{jenis_err}" for n, jenis_err in err_a)
        keluar(f"  json_err_baris = [{daftar}]")
    else:
        keluar("  json_err_baris = []")
    err_a_nyata = [e for e in err_a if e[1] != "BARIS_KOSONG"]
    if err_a_nyata:
        gate_v4.append(f"alerts.json: json_err={len(err_a_nyata)} (selain baris kosong) (D14d)")

    archives = []
    err_ar = []
    archives_nomor = []
    total_ar = 0
    if grp["archives"]:
        archives, err_ar, total_ar, archives_nomor = baca_jsonl(grp["archives"])
        keluar(f"  archives     = {grp['archives']}")
        keluar(f"  sha256       = {sha256_berkas(grp['archives'])}")
        keluar(f"  baris_total  = {total_ar}  terbaca = {len(archives)}  json_err = {len(err_ar)}")
        if err_ar:
            daftar = ", ".join(f"{n}:{jenis_err}" for n, jenis_err in err_ar)
            keluar(f"  json_err_baris = [{daftar}]")
        else:
            keluar("  json_err_baris = []")
    else:
        keluar("  archives     = TIDAK DIBERIKAN -> bukti telemetri otomatis TIDAK TERBUKTI")

    # ---- D6: zona waktu -----------------------------------------------------
    keluar("")
    keluar("[D6] ZONA WAKTU: atribusi HANYA dari field `timestamp` (UTC+8).")
    keluar("     `full_log` berstempel UTC dan hanya dipakai untuk tampilan/penanda telemetri.")
    alerts_ep = []
    tz_err = 0
    tz_err_baris = []
    for idx_rec, r in enumerate(alerts):
        ep = parse_ts(r.get("timestamp"))
        if ep is None:
            tz_err += 1
            tz_err_baris.append(alerts_nomor[idx_rec])
            continue
        alerts_ep.append((ep, r))
    keluar(f"  tz_err alerts (timestamp tanpa zona/tak terbaca, DITOLAK) = {tz_err}")
    if tz_err:
        keluar(f"  tz_err_baris = {fmt_daftar_nomor(tz_err_baris)}")
        keluar("  [PERINGATAN] ada alert tanpa timestamp sah; tidak diatribusikan.")
        gate_v4.append(f"alerts.json: tz_err={tz_err} (D14d)")

    # telemetri: indeks ringkas dari archives.json
    ars_ep = []
    ars_tz_err = 0
    ars_tz_err_non_target = 0
    ars_non_target = 0
    ars_tz_err_baris = []
    for idx_rec, r in enumerate(archives):
        # P-24-02/D14a: filter agen SEBELUM parse_ts; record agen lain tidak
        # menaikkan ars_tz_err target (tz_err non-target dilaporkan terpisah).
        if not agen_target(r, opt["agent_id"], opt["agent_name"]):
            ars_non_target += 1
            if parse_ts(r.get("timestamp")) is None:
                ars_tz_err_non_target += 1
            continue
        ep = parse_ts(r.get("timestamp"))
        if ep is None:
            ars_tz_err += 1
            ars_tz_err_baris.append(archives_nomor[idx_rec])
            continue
        fl = r.get("full_log") or ""
        data = r.get("data") or {}
        audit = data.get("audit") or {}
        kunci = audit.get("key")
        dec = r.get("decoder") or {}
        parent = dec.get("parent")
        nama_dec = dec.get("name")
        loc = r.get("location") or ""
        # Sample archives.json 18 Des memuat field `decoder` di SEMUA record
        # (parent=auditd 2877; name=auditd 384; solaris_bsm 14013). Syarat
        # `parent == auditd` TIDAK dijadikan satu-satunya syarat agar record
        # auditd sah yang hanya membawa `decoder.name=auditd` atau data.audit
        # tidak tertolak.
        is_auditd = (parent == "auditd") or (nama_dec == "auditd") or bool(audit)
        en0 = "audit_enabled=0" in fl
        lost = None
        m = RE_LOST.search(fl)
        if m:
            lost = int(m.group(1))
        ars_ep.append(
            {
                "ep": ep,
                "auditd": is_auditd,
                "execdet": (kunci == "exec_detection"),
                "enabled0": en0,
                "lost": lost,
                "fl": fl,
                "dec_name": nama_dec,
                "dec_parent": parent,
                "location": loc,
            }
        )
    keluar(f"  tz_err archives (timestamp tanpa zona/tak terbaca, DITOLAK) = {ars_tz_err}")
    if ars_tz_err:
        keluar(f"  tz_err_archives_baris = {fmt_daftar_nomor(ars_tz_err_baris)}")
    err_ar_nyata = [e for e in err_ar if e[1] != "BARIS_KOSONG"]
    ars_bermasalah = bool(err_ar_nyata) or ars_tz_err > 0
    if grp["archives"]:
        keluar(f"[V4]   archives: record agen non-target (tidak dipakai telemetri) = {ars_non_target}; "
               f"tz_err_non_target={ars_tz_err_non_target} tz_err_target={ars_tz_err}; "
               f"record agen target terbaca = {len(ars_ep)}; json_err_nyata={len(err_ar_nyata)} (D14a,d)")

    # ---- pemisahan agen target vs non-target --------------------------------
    alerts_target = []
    alerts_non_target = []
    for ep, r in alerts_ep:
        if agen_target(r, opt["agent_id"], opt["agent_name"]):
            alerts_target.append((ep, r))
        else:
            alerts_non_target.append((ep, r))

    # ---- rentang sesi -------------------------------------------------------
    sesi_lo = min(j["t0"] for j in jendela) - pad_s
    sesi_hi = max(j["t1"] for j in jendela) + pad_e
    keluar("")
    keluar("[D4] RENTANG SESI & ATRIBUSI")
    keluar(f"  sesi_alert = [{sesi_lo}..{sesi_hi}] = [{jam_epoch(sesi_lo)} .. {jam_epoch(sesi_hi)}]")
    keluar(f"  sesi_epoch = [{min(j['t0'] for j in jendela)}..{max(j['t1'] for j in jendela)}] (tanpa padding)")

    keluar("")
    keluar("[D4-AGEN] FILTER AGEN: target vs non-target (PRAREGISTRASI §2 baris 31 tidak menyebut agen)")
    keluar(f"  --agent-id   = {opt['agent_id']!r}")
    keluar(f"  --agent-name = {opt['agent_name']!r}")
    keluar(f"  alert_agen_target     = {len(alerts_target)}  (hitung SELURUH snapshot valid pasca-tz_err: dalam & luar sesi, semua level)")
    keluar(f"  alert_agen_non_target = {len(alerts_non_target)}  (hitung SELURUH snapshot valid pasca-tz_err: dalam & luar sesi, semua level)")
    nama_beda = sum(1 for ep, r in alerts_target if opt["agent_name"] and info_agen(r)[1] != opt["agent_name"])
    keluar(f"[V4]   alert agen target dengan agent.name != {opt['agent_name']!r} = {nama_beda} (D14b; konsistensi nama)")
    keluar("  catatan hitungan: kedua angka di atas BUKAN angka TP/FP; hanya subset agen target +")
    keluar("    dalam jendela fase + level >= ambang + teratribusi yang dihitung TP/FP.")
    if alerts_non_target:
        ringkas_non = {}
        for ep, r in alerts_non_target:
            aid, anama = info_agen(r)
            k = (aid, anama, id_rule(r), level_alert(r))
            ringkas_non[k] = ringkas_non.get(k, 0) + 1
        keluar("  ringkasan_non_target (agent.id, agent.name, rule.id, level) -> jumlah:")
        for k in sorted(ringkas_non, key=lambda x: tuple(str(y) for y in x)):
            keluar(f"    {k} -> {ringkas_non[k]}")
        keluar("  daftar alert agen non-target (timestamp, agent.id, agent.name, rule.id, level):")
        for ep, r in alerts_non_target:
            aid, anama = info_agen(r)
            keluar(
                f"    NON_TARGET timestamp={r.get('timestamp')} agent.id={aid or '?'} "
                f"agent.name={anama or '?'} rule.id={id_rule(r)} level={level_alert(r)}"
            )

    per_iter = {j["iterasi"]: [] for j in jendela}
    tak_teratribusi = []
    di_luar_sesi = 0
    level_di_bawah = 0
    tanpa_level = 0
    for ep, r in alerts_target:
        lvl = level_alert(r)
        if lvl is None:
            tanpa_level += 1
            continue
        if lvl < ambang:
            level_di_bawah += 1
            continue
        kena = None
        for j in jendela:
            if j["t0"] - pad_s <= ep <= j["t1"] + pad_e:
                kena = j["iterasi"]
                break
        if kena is not None:
            per_iter[kena].append((ep, r))
        elif sesi_lo <= ep <= sesi_hi:
            tak_teratribusi.append((ep, r))
        else:
            di_luar_sesi += 1

    keluar(f"  alert_lvl_di_atas_ambang_dalam_sesi = {sum(len(v) for v in per_iter.values())}")
    keluar(f"  alert_tak_teratribusi_dalam_sesi    = {len(tak_teratribusi)}  (§2.4 baris 31: wajib 0)")
    keluar(f"  alert target di luar sesi          = {di_luar_sesi}  (bukan tak teratribusi; lihat [D4-AGEN])")
    keluar(f"  alert_tanpa_level                   = {tanpa_level}")
    if tak_teratribusi:
        for ep, r in tak_teratribusi:
            aid, anama = info_agen(r)
            keluar(
                f"    TAK_TERATRIBUSI {jam_epoch(ep)} timestamp={r.get('timestamp')} "
                f"agent.id={aid or '?'} agent.name={anama or '?'} id={id_rule(r)} lvl={level_alert(r)} "
                f"mitre={','.join(teknik_alert(r)) or '-'}"
            )

    ev = {}
    if jenis in ("t1110", "t1046") and grp["archives"]:
        ev = hitung_event_iter(jenis, jendela, ars_ep, ptel_s, ptel_e)

    # ---- status jendela + bukti telemetri -----------------------------------
    keluar("")
    keluar("[D4/D7] STATUS JENDELA + BUKTI TELEMETRI PER ITERASI (bukan klaim 'OK' tanpa bukti)")
    semua_ok = True
    semua_telemetri_terbukti = True
    ringkas_tele = []
    tidak_sah = []
    for j in jendela:
        lo = j["t0"] + ptel_s
        hi = j["t1"] + ptel_e
        auditd_total = 0
        execdet_total = 0
        enabled0 = 0
        lost_max = None
        for a in ars_ep:
            if lo <= a["ep"] <= hi:
                if a["auditd"]:
                    auditd_total += 1
                if a["execdet"]:
                    execdet_total += 1
                if a["enabled0"]:
                    enabled0 += 1
                if a["lost"] is not None and (lost_max is None or a["lost"] > lost_max):
                    lost_max = a["lost"]
        alasan = []
        if j["status"] != "OK":
            alasan.append(f"status={j['status']}")
        if lost_max is not None and lost_max > 0:
            alasan.append(f"lost={lost_max} (>0)")
        if j["delta"] is None or j["delta"] < 1:
            alasan.append(f"delta={j['delta']}")
        if not grp["archives"]:
            alasan.append("archives.json tidak diberikan")
        elif jenis in ("t1110", "t1046"):
            if ev[j["iterasi"]][UTAMA[jenis]]["unik"] < 1:
                alasan.append(f"tidak ada baris event mentah teknik ({UTAMA[jenis]}) di jendela telemetri (D12)")
        elif execdet_total < 1:
            alasan.append("tidak ada record auditd key=exec_detection di jendela telemetri")
        if grp["archives"] and ars_bermasalah:
            alasan.append("archives.json json_err/tz_err > 0 (telemetri tidak dapat diverifikasi penuh) (D14d)")
        if enabled0:
            alasan.append(f"ada penanda audit_enabled=0 ({enabled0} record)")
        terbukti = not alasan
        if not terbukti:
            semua_telemetri_terbukti = False
        if j["status"] != "OK":
            semua_ok = False
        if j["status"] != "OK" or (lost_max is not None and lost_max > 0):
            sebab_sah = []
            if j["status"] != "OK":
                sebab_sah.append(f"status={j['status']}")
            if lost_max is not None and lost_max > 0:
                sebab_sah.append(f"lost_max={lost_max} (>0)")
            tidak_sah.append(f"iter {j['iterasi']}: " + "; ".join(sebab_sah))
        ringkas_tele.append(terbukti)
        keluar(
            f"  iter {j['iterasi']:>2}: jendela_alert=[{j['t0']}{pad_s:+d} .. {j['t1']}{pad_e:+d}]"
            f" = [{j['t0'] - pad_s}..{j['t1'] + pad_e}]"
            f" | jendela_telemetri=[{j['t0']}{ptel_s:+d} .. {j['t1']}{ptel_e:+d}]"
            f" = [{lo}..{hi}]"
            f" | status={j['status']} delta={j['delta']}"
            f" | auditd_total={auditd_total} execdet={execdet_total}"
            f" | audit_enabled=0:{enabled0} lost_max={lost_max}"
            f" | bukti_telemetri={'TERBUKTI' if terbukti else 'TIDAK TERBUKTI'}"
        )
        if alasan:
            keluar(f"        sebab_tidak_terbukti: {'; '.join(alasan)}")

    keluar("")
    keluar("[VALIDITAS] indikator (bukan keputusan sah/tidaknya ronde)")
    rj["telemetri_terbukti"] = bool(semua_telemetri_terbukti)
    keluar(f"  status_semua_OK        = {'YA' if semua_ok else 'TIDAK'}  (§2.5 baris 32)")
    keluar(f"  jendela_status!=OK_atau_lost>0 = {len(tidak_sah)}  (§2.5 baris 32; wajib 0)")
    for x in tidak_sah:
        keluar(f"    JENDELA_TIDAK_SAH {x}")
    keluar(f"  alert_tak_teratribusi  = {len(tak_teratribusi)}  (§2.4 baris 31)")
    keluar(
        "  bukti_telemetri        = "
        + ("TERBUKTI untuk semua iterasi" if semua_telemetri_terbukti else "TIDAK TERBUKTI pada sebagian/semua iterasi")
    )

    if grp["archives"]:
        jendela_tele = [(j["t0"] + ptel_s, j["t1"] + ptel_e) for j in jendela]
        luar = sum(1 for a in ars_ep if not any(lo <= a["ep"] <= hi for lo, hi in jendela_tele))
        keluar(f"[V4] archives_agen_target_di_luar_semua_jendela_telemetri = {luar} dari {len(ars_ep)} (D14g)")
        rj["arsip_target_di_luar_jendela"] = luar
        rj["arsip_non_target"] = ars_non_target
    if jenis in ("t1110", "t1046"):
        rj["event"] = blok_v4_event(keluar, jenis, grp, opt, jendela, ev) if grp["archives"] else \
            blok_v4_event(keluar, jenis, grp, opt, jendela, {})

    # ---- gerbang ketidakabsahan: status != OK, lost > 0, atau tak teratribusi > 0
    # Menahan SEMUA blok metrik (default, --core-only, --include-posthoc).
    if tidak_sah or tak_teratribusi or gate_v4:
        keluar("")
        keluar("[SKOR — PRAREGISTRASI_H0 §2.4 baris 31 + §2.5 baris 32]")
        rj["status"] = "TIDAK_SAH"
        semua_alasan = []
        for x in tidak_sah:
            semua_alasan.append(f"tidak_sah: {x}")
        if tak_teratribusi:
            semua_alasan.append(f"tak_teratribusi: {len(tak_teratribusi)} alert")
            for ep, r in tak_teratribusi:
                aid, anama = info_agen(r)
                semua_alasan.append(
                    f"tak_teratribusi: timestamp={r.get('timestamp')} agent.id={aid or '?'} "
                    f"agent.name={anama or '?'} rule.id={id_rule(r)} level={level_alert(r)}")
        semua_alasan.extend(gate_v4)
        rj["gate"] = semua_alasan
        keluar("SKOR=TIDAK SAH / TIDAK DIHITUNG")
        if tidak_sah:
            keluar("  alasan: ada jendela dengan status != OK atau lost > 0:")
            for x in tidak_sah:
                keluar(f"    - {x}")
        if tak_teratribusi:
            keluar(
                f"  alasan: alert tak teratribusi dalam sesi = {len(tak_teratribusi)} (>0; "
                "PRAREGISTRASI §2.4 baris 31: wajib 0):"
            )
            for ep, r in tak_teratribusi:
                aid, anama = info_agen(r)
                keluar(
                    f"    - timestamp={r.get('timestamp')} agent.id={aid or '?'} "
                    f"agent.name={anama or '?'} rule.id={id_rule(r)} level={level_alert(r)}"
                )
        for x in gate_v4:
            keluar(f"  alasan (v4): {x}")
        keluar("  Tidak ada skor parsial (TP/FN/FP/TN/recall/FPR/CI/E-FP-311) yang dihitung maupun dicetak.")
        return 0

    # ---- metrik -------------------------------------------------------------
    if jenis in ATAK:
        teknik = grp["teknik"]
        cocok = {}
        for j in jendela:
            hit = []
            for ep, r in per_iter[j["iterasi"]]:
                if opt["mitre_mode"] == "strict":
                    if teknik in teknik_alert(r):
                        hit.append((ep, r))
                else:
                    hit.append((ep, r))
            cocok[j["iterasi"]] = hit
        n = len(jendela)
        tp = sum(1 for it in cocok if cocok[it])
        fn = n - tp
        keluar("")
        keluar("[INTI — PRAREGISTRASI_H0 §3.1 baris 40-41]")
        keluar(f"  unit          = {n} iterasi")
        keluar(f"  TP_unit       = {tp}   FN_unit = {fn}")
        keluar(f"  iter_hit      = {[it for it in sorted(cocok) if cocok[it]]}")
        keluar(f"  recall        = {tp}/{n} = {pct(tp / n if n else 0.0)}%")
        keluar(f"  CI Wilson 95% (n={n}) = {fmt_ci(wilson(tp, n))}  (§3.1 baris 41)")
        keluar(f"  catatan       = ambang level>={ambang}; mitre_mode={opt['mitre_mode']}; teknik={teknik}")
        if not semua_telemetri_terbukti:
            keluar("  [PERINGATAN] bukti telemetri TIDAK TERBUKTI -> TP/FN di atas TIDAK dapat dibaca sebagai celah cakupan ruleset.")

        rj.update({"n": n, "x": tp, "metrik": "recall", "ci95": list(wilson(tp, n)),
                   "iter_hit": [it for it in sorted(cocok) if cocok[it]],
                   "telemetri_terbukti": bool(semua_telemetri_terbukti)})
        rj.update(blok_v4_serang(keluar, jenis, grp["teknik"], jendela, per_iter, cocok,
                                 alerts_target, ambang, pad_s, pad_e, opt, n))

        # pelengkap yang dipra-registrasi: §3.1 baris 42 HANYA derau level < ambang
        if not opt["core_only"]:
            keluar("")
            keluar("[PELENGKAP — DIPRA-REGISTRASI §3.1 baris 42]")
            keluar(f"  derau alert level<{ambang} (bukan TP/FN) = {level_di_bawah}")

        if opt["include_posthoc"]:
            keluar("")
            keluar(f"[{LABEL_POSTHOC}]")
            hitung_rule = {}
            for j in jendela:
                for ep, r in per_iter[j["iterasi"]]:
                    k = (id_rule(r), level_alert(r))
                    hitung_rule[k] = hitung_rule.get(k, 0) + 1
            keluar(f"  histogram rule lvl>={ambang} teratribusi = {dict(sorted(hitung_rule.items()))}")
            keluar(f"  alert target di luar sesi (bukan tak teratribusi; lihat [D4-AGEN]) = {di_luar_sesi}")
            if opt["pad_end_extra"]:
                for pe in [x.strip() for x in opt["pad_end_extra"].split(",") if x.strip()]:
                    try:
                        pe_i = int(pe)
                    except ValueError:
                        keluar(f"  pad_end_extra '{pe}' bukan angka -> dilewati")
                        continue
                    hit = []
                    for j in jendela:
                        ada = any(
                            j["t0"] - pad_s <= ep <= j["t1"] + pe_i for ep, _ in alerts_target
                            if level_alert(_) is not None and level_alert(_) >= ambang
                        )
                        if ada:
                            hit.append(j["iterasi"])
                    keluar(f"  sensitivitas pad_end=+{pe_i}s -> iter_hit={hit} (n={len(hit)}/{n})")
            keluar(f"  precision/F1/akurasi = tidak dihitung (tidak dipra-registrasi; kelas TN tidak didefinisikan di §3)")
        return 0

    # jenis == benign
    n = len(jendela)
    fp_iter = [j["iterasi"] for j in jendela if per_iter[j["iterasi"]]]
    fp = len(fp_iter)
    sub = {}
    for j in jendela:
        sub.setdefault(j["kelas"], []).append(j)
    keluar("")
    keluar("[INTI — PRAREGISTRASI_H0 §3.2 baris 46-48]")
    keluar(f"  unit          = {n} iterasi")
    keluar(f"  FP_unit       = {fp}   iter_hit = {fp_iter}")
    keluar(f"  FPR           = {fp}/{n} = {pct(fp / n if n else 0.0)}%")
    keluar(f"  CI Wilson 95% (n={n}) = {fmt_ci(wilson(fp, n))}  (§3.3 baris 55)")
    for k in sorted(sub):
        it_list = sub[k]
        hit = [j["iterasi"] for j in it_list if per_iter[j["iterasi"]]]
        keluar(
            f"  subkelas {k:<12} = {len(hit)}/{len(it_list)} unit FP"
            f" | CI Wilson 95% (n={len(it_list)}) = {fmt_ci(wilson(len(hit), len(it_list)))}"
            f" | iter={hit}"
        )
    total_alert = sum(len(v) for v in per_iter.values())
    keluar(f"  volume        = {total_alert} alert lvl>={ambang}; rata-rata {total_alert / n:.2f} alert/iterasi (n={n})")
    for j in jendela:
        keluar(f"    iter {j['iterasi']:>2} ({j['kelas']}): {len(per_iter[j['iterasi']])} alert lvl>={ambang}")

    # E-FP-311 (§5.2 baris 86)
    rule311 = opt["fp_rule_311"]
    hit311 = {}
    for j in jendela:
        n311 = sum(1 for ep, r in per_iter[j["iterasi"]] if id_rule(r) == rule311)
        hit311[j["iterasi"]] = n311
    keluar("")
    keluar(f"[INTI — PRAREGISTRASI_H0 §5.2 baris 86] E-FP-311 (rule {rule311})")
    for k in sorted(sub):
        it_list = sub[k]
        x = sum(1 for j in it_list if hit311[j["iterasi"]] > 0)
        keluar(
            f"  E-FP-311 {k:<12} = {x}/{len(it_list)} unit"
            f" | CI Wilson 95% (n={len(it_list)}) = {fmt_ci(wilson(x, len(it_list)))}"
        )
    keluar(f"  volume {rule311} per iterasi = {[hit311[it] for it in sorted(hit311)]}")
    total311 = sum(hit311.values())
    if total311 == 0:
        if opt["ruleset"] == "default":
            keluar(f"  0 secara KONSTRUKSI: rule {rule311} tidak ada pada ruleset default (§5.2 baris 87).")
            keluar("  Angka 0 ini BUKAN bukti apa pun dan TIDAK boleh dipakai sebagai dasar klaim peningkatan (§5.3 baris 97).")
        else:
            keluar(f"  TIDAK TERBUKTI apakah rule {rule311} ada pada ruleset (--ruleset={opt['ruleset']}).")
            keluar("  Karena itu angka 0 TIDAK boleh disebut '0 secara konstruksi' (§5.2 baris 87).")

    sub_json = {}
    for k in sorted(sub):
        h = [j["iterasi"] for j in sub[k] if per_iter[j["iterasi"]]]
        sub_json[k] = [len(h), len(sub[k])]
    rj.update({"n": n, "x": fp, "metrik": "FPR", "ci95": list(wilson(fp, n)), "subkelas": sub_json,
               "e_fp_311": {k: [sum(1 for j in sub[k] if hit311[j["iterasi"]] > 0), len(sub[k])] for k in sorted(sub)},
               "telemetri_terbukti": bool(semua_telemetri_terbukti)})
    rj.update(blok_v4_benign(keluar, jendela, alerts_target, ambang, pad_s, pad_e, per_iter, opt))

    # pelengkap yang dipra-registrasi: §3.2 baris 49 (derau + rincian rule_id/level)
    if not opt["core_only"]:
        keluar("")
        keluar("[PELENGKAP — DIPRA-REGISTRASI §3.2 baris 49]")
        keluar(f"  derau alert level<{ambang} (bukan FP) = {level_di_bawah}")
        hitung_rule = {}
        for j in jendela:
            for ep, r in per_iter[j["iterasi"]]:
                k = (id_rule(r), level_alert(r))
                hitung_rule[k] = hitung_rule.get(k, 0) + 1
        keluar(f"  rincian FP per rule_id/level (§3.2 baris 49) = {dict(sorted(hitung_rule.items()))}")

    if opt["include_posthoc"]:
        keluar("")
        keluar(f"[{LABEL_POSTHOC}]")
        keluar(f"  (blok ini TIDAK boleh dipakai sebagai hasil pra-registrasi)")
        hitung_semua = {}
        for ep, r in alerts_target:
            k = (id_rule(r), level_alert(r))
            hitung_semua[k] = hitung_semua.get(k, 0) + 1
        keluar(f"  histogram SEMUA alert agen target (termasuk level<{ambang} & tak teratribusi) = {dict(sorted(hitung_semua.items()))}")
        keluar(f"  alert tak teratribusi dalam sesi = {len(tak_teratribusi)}; alert target di luar sesi (lihat [D4-AGEN]) = {di_luar_sesi}")
        keluar(f"  alert agen non-target (dilaporkan terpisah, tidak dihitung) = {len(alerts_non_target)}")
        keluar("  precision/F1/akurasi = TIDAK DIHITUNG pada fase BENIGN (tidak ada TP; kelas TN tidak didefinisikan di §3)")
        if opt["pad_end_extra"]:
            for pe in [x.strip() for x in opt["pad_end_extra"].split(",") if x.strip()]:
                try:
                    pe_i = int(pe)
                except ValueError:
                    keluar(f"  pad_end_extra '{pe}' bukan angka -> dilewati")
                    continue
                hit = [
                    j["iterasi"]
                    for j in jendela
                    if any(j["t0"] - pad_s <= ep <= j["t1"] + pe_i for ep, _ in alerts_target
                           if level_alert(_) is not None and level_alert(_) >= ambang)
                ]
                keluar(f"  sensitivitas pad_end=+{pe_i}s -> iter_hit={hit} (n={len(hit)}/{n})")
    return 0


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def bantuan():
    print(__doc__)
    print("FLAG GLOBAL : " + " ".join(sorted(list(KUNCI_GLOBAL) + list(KUNCI_BOOL))))
    print("FLAG KELOMPOK (berlaku untuk blok --alerts terakhir): " + " ".join(sorted(KUNCI_KELOMPOK)))
    print("--alerts PATH  MEMBUKA blok fase baru.")


def parse_args(argv):
    opt = dict(DEFAULT)
    grup = []
    saat_ini = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            bantuan()
            raise SystemExit(0)
        if a == "--alerts":
            if i + 1 >= len(argv):
                raise SystemExit("[GALAT] --alerts memerlukan PATH")
            saat_ini = dict(opt)
            saat_ini["alerts"] = argv[i + 1]
            grup.append(saat_ini)
            i += 2
            continue
        if a in KUNCI_BOOL:
            nama, nilai = KUNCI_BOOL[a]
            opt[nama] = nilai
            if saat_ini is not None:
                saat_ini[nama] = nilai
            i += 1
            continue
        if a in KUNCI_GLOBAL:
            nama, tipe = KUNCI_GLOBAL[a]
            if i + 1 >= len(argv):
                raise SystemExit(f"[GALAT] {a} memerlukan nilai")
            try:
                nilai = tipe(argv[i + 1])
            except ValueError:
                raise SystemExit(f"[GALAT] nilai {a} tidak sah: {argv[i + 1]!r}")
            opt[nama] = nilai
            i += 2
            continue
        if a in KUNCI_KELOMPOK:
            nama, tipe = KUNCI_KELOMPOK[a]
            if i + 1 >= len(argv):
                raise SystemExit(f"[GALAT] {a} memerlukan nilai")
            if saat_ini is None:
                raise SystemExit(f"[GALAT] {a} harus muncul setelah --alerts (flag kelompok)")
            try:
                nilai = tipe(argv[i + 1])
            except ValueError:
                raise SystemExit(f"[GALAT] nilai {a} tidak sah: {argv[i + 1]!r}")
            saat_ini[nama] = nilai
            i += 2
            continue
        raise SystemExit(f"[GALAT] argumen tidak dikenal: {a!r} (lihat --help)")
    if not grup:
        raise SystemExit("[GALAT] tidak ada blok fase. Berikan minimal satu --alerts PATH.")
    for g in grup:
        if not g["jendela"]:
            raise SystemExit("[GALAT] setiap blok --alerts memerlukan --jendela PATH")
        if not g["jenis"]:
            raise SystemExit("[GALAT] setiap blok memerlukan --jenis {benign,t1059,t1110,t1046}")
        if g["jenis"] not in JENIS_SAH:
            raise SystemExit(f"[GALAT] --jenis tidak sah: {g['jenis']!r}")
        if opt["mitre_mode"] not in ("strict", "non-strict"):
            raise SystemExit(f"[GALAT] --mitre-mode tidak sah: {opt['mitre_mode']!r}")
        if opt["ruleset"] not in ("default", "tuned", "unknown"):
            raise SystemExit(f"[GALAT] --ruleset tidak sah: {opt['ruleset']!r}")
    return opt, grup


def main(argv):
    # Keluaran selalu UTF-8 (agar '§', '—', dll. tidak rusak/error di locale Windows).
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    opt, grup = parse_args(argv)

    def keluar(teks=""):
        print(teks)

    if opt["uji_regresi"]:
        # syarat RB19: baris PERTAMA stdout persis frasa wajib
        keluar(FRASA_UJI_REGRESI)
    keluar("=" * 78)
    keluar(f"EVAL RONDE v4 — {NAMA_BERKAS} versi {VERSI}")
    keluar(f"ronde = {opt['ronde']}")
    keluar("flag boolean aktif: "
           f"core_only={'YA' if opt['core_only'] else 'TIDAK'} "
           f"include_posthoc={'YA' if opt['include_posthoc'] else 'TIDAK'} "
           f"uji_regresi_posthoc={'YA' if opt['uji_regresi'] else 'TIDAK'}")
    keluar(f"agen target: --agent-id={opt['agent_id']!r} --agent-name={opt['agent_name']!r} "
           "(alert agen non-target dilaporkan terpisah, tidak dihitung TP/FP)")
    keluar("catatan default: pad_end=5 dan pad_tele_start=0/pad_tele_end=0 berasal dari deklarasi D2 "
           "parser ini (BUKAN konstanta angka di PRAREGISTRASI_H0); nilai efektif per blok dicetak di [D2].")
    keluar("[V4] gerbang ketidakabsahan v4 (D14): status!=OK, lost>0, alert tak teratribusi>0, "
           "alerts.json json_err/tz_err>0, marker tidak lengkap (bila --markers).")
    keluar("deklarasi RB19-09 D1-D8: lihat docstring berkas ini (satu berkas tunggal)")
    if STATUS_BEKU:
        keluar(f"[V4] status berkas: BEKU (commit + sidecar {NAMA_BERKAS}.sha256); perubahan setelah data "
               "arm default dilihat = DEVIASI dan hasilnya wajib dilabeli 'post-hoc'.")
    else:
        keluar("[V4] STATUS BERKAS: DRAF - TIDAK BEKU; DILARANG dipakai untuk skor resmi (D7).")
    keluar("=" * 78)

    kode = 0
    for idx, g in enumerate(grup, 1):
        keluar("")
        keluar("-" * 78)
        keluar(f"BLOK {idx}/{len(grup)}")
        kode = evaluasi(g, opt, keluar) or kode
        if idx != len(grup):
            keluar("-" * 78)

    keluar("")
    keluar("=" * 78)
    if opt["include_posthoc"]:
        keluar(f"CATATAN: blok berlabel '{LABEL_POSTHOC}' TIDAK boleh dipakai sebagai hasil pra-registrasi.")
    if opt["json_out"]:
        with open(opt["json_out"], "w", encoding="utf-8") as f:
            json.dump(HASIL_JSON, f, ensure_ascii=False, indent=2, sort_keys=True)
        keluar(f"[V4] json_out={opt['json_out']} sha256={sha256_berkas(opt['json_out'])} blok={len(HASIL_JSON)}")
    keluar("SELESAI")
    if opt["uji_regresi"]:
        # syarat RB19: baris TERAKHIR stdout persis frasa wajib
        keluar(FRASA_UJI_REGRESI)
    return kode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
