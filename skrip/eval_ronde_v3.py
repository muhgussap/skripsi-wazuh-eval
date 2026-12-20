#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
eval_ronde_v3.py — PARSER LANGKAH-2 (pembaca alerts.json + filter + atribusi + metrik)
untuk ronde `skrip/ronde_v3.sh`. Versi 1.0.0-beku-2026-12-19.

SIFAT BERKAS
  Ini adalah "kode langkah-2" yang diminta RB19-09 butir 8
  (`catatan/review_2026-12-19_bukti_D-H0-7.md` §4.3 butir 8): langkah pembacaan
  `alerts.json` + filter + atribusi + perhitungan metrik yang sebelumnya tidak
  punya nama/hash di dokumen mana pun. Berkas ini TIDAK menyentuh VM, TIDAK
  menjalankan ronde, dan TIDAK menulis ke `data/`, `bukti/`, atau arsip mana pun.

  Skrip ini ditulis SETELAH data H0 18 Des 2026 dilihat (19 Des 2026). Untuk
  H0 18 Des deklarasinya bersifat POST-HOC (lihat klausul beku, deklarasi 7).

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

D7. KLAUSUL BEKU (parser dibekukan SEBELUM H0'). Berkas ini dibekukan dengan
    (a) commit git pada repositori penelitian dan (b) sidecar SHA-256
    `skrip/eval_ronde_v3.py.sha256` (format `sha256  nama`, LF, tanpa BOM).
    Setelah data H0' (ronde ulang) dilihat, berkas ini DILARANG diubah. Setiap
    perubahan apa pun (termasuk perbaikan komentar, urutan cetak, atau default
    padding) adalah DEVIASI yang wajib dilaporkan, dan setiap hasil yang
    dihitung dengan versi yang berbeda WAJIB dilabeli "post-hoc". Untuk H0
    18 Des 2026 (percobaan pertama), seluruh deklarasi D1-D8 sudah post-hoc:
    parser ini disusun 19 Des 2026, SESUDAH data dilihat, dan tidak boleh
    dipakai untuk menaikkan status H0 18 Des.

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
PEMAKAIAN
======================================================================
  # Fase BENIGN (Fase 2). Satu `--alerts` MEMBUKA satu blok fase baru;
  # flag kelompok setelahnya berlaku untuk blok itu.
  python3 eval_ronde_v3.py \\
    --ronde "H0' 2026-12-20" \\
    --alerts  bukti/.../alerts.json \\
    --archives bukti/.../archives.json \\
    --jendela bukti/.../f2_jendela.tsv \\
    --markers bukti/.../f2_markers_v3.tsv \\
    --fase 2 --jenis benign \\
    --pad-start 0 --pad-end 5 --pad-tele-start 0 --pad-tele-end 0 \\
    --level 5 --mitre-mode strict --ruleset default \\
    --agent-id 001 --agent-name target-server-01

  # Fase T1059.004 (Fase 3)
  python3 eval_ronde_v3.py --ronde "H0' 2026-12-20" \\
    --alerts .../alerts.json --archives .../archives.json \\
    --jendela .../f3_jendela.tsv --markers .../f3_markers_v3.tsv \\
    --fase 3 --jenis t1059 --teknik T1059.004

  # Metrik post-hoc (dilarang dipakai sebagai hasil pra-registrasi)
  python3 eval_ronde_v3.py ... --include-posthoc --pad-end-extra 0,5,30,60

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
  - Skrip ini TIDAK memutuskan sah/tidaknya sebuah ronde; ia melaporkan
    indikator (unattributed, status jendela, bukti telemetri) apa adanya.
  - Status telemetri per iterasi HANYA dinyatakan "TERBUKTI" bila ada bukti
    dari `jendela.tsv` (status=OK, delta>=1) DAN dari `archives.json`
    (record auditd dengan key `exec_detection` di jendela telemetri) DAN tidak
    ada penanda `audit_enabled=0`. Selain itu dicetak "TIDAK TERBUKTI".
  - Tanpa `--archives`, bukti telemetri selalu "TIDAK TERBUKTI".
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone

NAMA_BERKAS = "skrip/eval_ronde_v3.py"
VERSI = "1.0.0-beku-2026-12-19"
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
    """Kembalikan epoch (float) atau None bila timestamp tanpa zona/tak terbaca."""
    if not isinstance(teks, str):
        return None
    m = RE_TS.match(teks.strip())
    if not m:
        return None
    dasar = datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")
    pecahan = float(m.group(2)) if m.group(2) else 0.0
    tanda = -1 if m.group(3) == "-" else 1
    offset = tanda * (int(m.group(4)) * 3600 + int(m.group(5)) * 60)
    return dasar.replace(tzinfo=timezone(timedelta(seconds=offset))).timestamp() + pecahan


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
    """True bila alert berasal dari agen target yang dikonfigurasi.

    `--agent-id ''` atau `--agent-name ''` menonaktifkan pemeriksaan field itu.
    Bila keduanya kosong, tidak ada alert yang dianggap target.
    """
    aid, anama = info_agen(r)
    dipakai = False
    cocok = True
    if agent_id:
        dipakai = True
        cocok = cocok and (aid == agent_id)
    if agent_name:
        dipakai = True
        cocok = cocok and (anama == agent_name)
    return cocok if dipakai else False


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
            hasil.setdefault(it, {})[kol[3].strip().upper()] = int(ep)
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
    if jenis == "t1059":
        if not grp["teknik"]:
            keluar("[GALAT] jenis=t1059 memerlukan --teknik (mis. T1059.004).")
            return 2
        keluar(f"teknik={grp['teknik']}")

    # ---- D1: sumber jendela -------------------------------------------------
    jendela, catatan_jendela = baca_jendela(grp["jendela"])
    keluar("")
    keluar("[D1] SUMBER JENDELA (ronde_v3.sh:1006-1007; 7 kolom)")
    keluar(f"  jendela      = {grp['jendela']}")
    keluar(f"  sha256       = {sha256_berkas(grp['jendela'])}")
    keluar(f"  baris_data   = {len(jendela)}")
    for c in catatan_jendela:
        keluar(f"  catatan      = {c}")
    if not jendela:
        keluar("[GALAT] jendela.tsv tidak berisi baris data yang sah.")
        return 2
    fase_di_jendela = sorted({j["fase"] for j in jendela})
    keluar(f"  kolom_fase   = {','.join(fase_di_jendela)} (argumen --fase={fase})")

    if grp["markers"]:
        mk = baca_markers(grp["markers"])
        beda = []
        for j in jendela:
            m = mk.get(j["iterasi"], {})
            for nama, nilai in (("START", j["t0"]), ("END", j["t1"])):
                if nama in m:
                    d = abs(m[nama] - nilai)
                    if d > opt["toleransi_marker"]:
                        beda.append(f"iter {j['iterasi']} {nama}: marker={m[nama]} jendela={nilai} selisih={d}s")
        keluar(f"  markers      = {grp['markers']} (sha256 {sha256_berkas(grp['markers'])})")
        keluar(f"  cek_silang   = {'COCOK' if not beda else 'SELISIH: ' + '; '.join(beda)}")
    else:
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

    # telemetri: indeks ringkas dari archives.json
    ars_ep = []
    ars_tz_err = 0
    ars_tz_err_baris = []
    for idx_rec, r in enumerate(archives):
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
            }
        )
    keluar(f"  tz_err archives (timestamp tanpa zona/tak terbaca, DITOLAK) = {ars_tz_err}")
    if ars_tz_err:
        keluar(f"  tz_err_archives_baris = {fmt_daftar_nomor(ars_tz_err_baris)}")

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
        elif execdet_total < 1:
            alasan.append("tidak ada record auditd key=exec_detection di jendela telemetri")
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
    keluar(f"  status_semua_OK        = {'YA' if semua_ok else 'TIDAK'}  (§2.5 baris 32)")
    keluar(f"  jendela_status!=OK_atau_lost>0 = {len(tidak_sah)}  (§2.5 baris 32; wajib 0)")
    for x in tidak_sah:
        keluar(f"    JENDELA_TIDAK_SAH {x}")
    keluar(f"  alert_tak_teratribusi  = {len(tak_teratribusi)}  (§2.4 baris 31)")
    keluar(
        "  bukti_telemetri        = "
        + ("TERBUKTI untuk semua iterasi" if semua_telemetri_terbukti else "TIDAK TERBUKTI pada sebagian/semua iterasi")
    )

    # ---- gerbang ketidakabsahan: status != OK, lost > 0, atau tak teratribusi > 0
    # Menahan SEMUA blok metrik (default, --core-only, --include-posthoc).
    if tidak_sah or tak_teratribusi:
        keluar("")
        keluar("[SKOR — PRAREGISTRASI_H0 §2.4 baris 31 + §2.5 baris 32]")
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
        keluar("  Tidak ada skor parsial (TP/FN/FP/TN/recall/FPR/CI/E-FP-311) yang dihitung maupun dicetak.")
        return 0

    # ---- metrik -------------------------------------------------------------
    if jenis == "t1059":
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
            raise SystemExit("[GALAT] setiap blok memerlukan --jenis {benign,t1059}")
        if g["jenis"] not in ("benign", "t1059"):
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
    keluar(f"EVAL RONDE v3 — {NAMA_BERKAS} versi {VERSI}")
    keluar(f"ronde = {opt['ronde']}")
    keluar("flag boolean aktif: "
           f"core_only={'YA' if opt['core_only'] else 'TIDAK'} "
           f"include_posthoc={'YA' if opt['include_posthoc'] else 'TIDAK'} "
           f"uji_regresi_posthoc={'YA' if opt['uji_regresi'] else 'TIDAK'}")
    keluar(f"agen target: --agent-id={opt['agent_id']!r} --agent-name={opt['agent_name']!r} "
           "(alert agen non-target dilaporkan terpisah, tidak dihitung TP/FP)")
    keluar("catatan default: pad_end=5 dan pad_tele_start=0/pad_tele_end=0 berasal dari deklarasi D2 "
           "parser ini (BUKAN konstanta angka di PRAREGISTRASI_H0); nilai efektif per blok dicetak di [D2].")
    keluar("catatan tz_err: dilaporkan, TIDAK menahan skor (alert ber-tz_err DITOLAK dari atribusi; lihat D6). "
           "Gate ketidakabsahan hanya status!=OK, lost>0, atau alert tak teratribusi>0.")
    keluar("deklarasi RB19-09 D1-D8: lihat docstring berkas ini (satu berkas tunggal)")
    keluar(f"klausul beku: berkas dibekukan dengan commit + {NAMA_BERKAS}.sha256;")
    keluar("  perubahan setelah data H0' dilihat = DEVIASI dan hasilnya wajib dilabeli 'post-hoc'.")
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
    keluar("SELESAI")
    if opt["uji_regresi"]:
        # syarat RB19: baris TERAKHIR stdout persis frasa wajib
        keluar(FRASA_UJI_REGRESI)
    return kode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
