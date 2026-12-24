#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bandingkan_D_T.py — DRAF (belum beku). Membandingkan arm D (ruleset default) dan arm T
(ruleset tuned) dari berkas `--json-out` eval_ronde_v4.py. Tidak membaca alerts.json.

  python3 bandingkan_D_T.py D.json T.json [--pelengkap-makro]

Aturan:
- Wajib: setiap blok ber-`status_beku: true`; blok yang dibandingkan wajib
  `telemetri_terbukti: true`, `ruleset` D=`default`/T=`tuned`, parameter sama
  (`level`/`ambang`, `mitre_mode`, `pad`, `pad_tele`, `agent_id`, `agent_name`,
  `n`, `n_harap`, `fase_arg`, `versi_parser`), `n` D == T == 10, dan marker
  diberikan dengan status `COCOK`. Pelanggaran dicetak `[GALAT]` dan kode keluar != 0.
- Blok berstatus `GALAT`/`TIDAK_SAH` atau tanpa `x`/`n` TIDAK dibandingkan.
- Pasangan blok menurut (fase, jenis, teknik) setelah normalisasi fase. Duplikat
  kunci blok ditolak keras. Selisih = T - D dengan CI Newcombe 95% (hybrid score,
  Wilson); aturan klaim (Wilson D/T tidak tumpang tindih DAN Newcombe tidak memuat
  0) dievaluasi dan dicetak `[KLAIM-TIDAK-DIPENUHI]` bila tidak terpenuhi.
- Fungsi Wilson/pct/fmt_ci/norm_fase disalin lokal agar skrip ini tidak bergantung
  pada impor eval_ronde_v4.py.
- Rata-rata lintas teknik hanya dicetak dengan --pelengkap-makro dan berlabel
  "pelengkap, post-hoc, tidak dipra-registrasi".
- Data 26 Nov/B12/H0U/H1 tidak boleh dimasukkan ke D atau T kecuali pra-registrasi
  Ronde Final menyatakannya.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys

Z95 = 1.959963984540054


# --- salinan lokal util CI (tidak mengimpor eval_ronde_v4.py; K-24-04g) --------
def pct(x: float) -> str:
    return f"{x * 100:.1f}".replace(".", ",")


def fmt_ci(ci) -> str:
    return f"[{pct(ci[0])}; {pct(ci[1])}]%"


def wilson(x: int, n: int, z: float = Z95):
    """CI Wilson 95% (dua sisi)."""
    if n <= 0:
        return (0.0, 1.0)
    p = x / n
    den = 1.0 + z * z / n
    pusat = p + z * z / (2 * n)
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (pusat - hw) / den), min(1.0, (pusat + hw) / den))


def norm_fase(nilai):
    s = str(nilai).strip()
    try:
        return int(s)
    except ValueError:
        return s


def sha256_berkas(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


# --- perbandingan ------------------------------------------------------------
def newcombe(x1, n1, x2, n2, z: float = Z95):
    """CI Newcombe (metode 10) untuk p2 - p1; None bila n<=0."""
    if n1 <= 0 or n2 <= 0:
        return None
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = wilson(x1, n1, z)
    l2, u2 = wilson(x2, n2, z)
    d = p2 - p1
    return d, d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def kunci(b):
    return (str(norm_fase(b.get("fase"))), b.get("jenis"), b.get("teknik") or "-")


def baris(label, x, n):
    if not isinstance(n, int) or n <= 0:
        return f"  {label}: {x}/{n} = TIDAK DAPAT DIHITUNG (n=0)"
    return f"  {label}: {x}/{n} = {pct(x / n)}%  CI Wilson 95% = {fmt_ci(wilson(x, n))}"


def cek_param(bd, bt):
    """Daftar pelanggaran parameter wajib (kosong = setara)."""
    galat = []
    for sisi, b in (("D", bd), ("T", bt)):
        if b.get("status_beku") is not True:
            galat.append(f"{sisi}: status_beku={b.get('status_beku')!r} (wajib True)")
        if b.get("telemetri_terbukti") is not True:
            galat.append(f"{sisi}: telemetri_terbukti={b.get('telemetri_terbukti')!r} (wajib True)")
        if b.get("markers_diberikan") is not True:
            galat.append(f"{sisi}: markers_diberikan={b.get('markers_diberikan')!r} (wajib True)")
        if b.get("markers_status") != "COCOK":
            galat.append(f"{sisi}: markers_status={b.get('markers_status')!r} (wajib 'COCOK')")
        sha = b.get("markers_sha256")
        if not (isinstance(sha, str) and len(sha) == 64):
            galat.append(f"{sisi}: markers_sha256={sha!r} (wajib 64 hex)")
        if not b.get("versi_parser"):
            galat.append(f"{sisi}: versi_parser kosong/hilang")
        if "level" not in b or "ambang" not in b:
            galat.append(f"{sisi}: field level/ambang hilang")
        else:
            if b.get("level") != b.get("ambang"):
                galat.append(f"{sisi}: level={b.get('level')!r} != ambang={b.get('ambang')!r}")
            if not isinstance(b.get("level"), int) or not isinstance(b.get("ambang"), int):
                galat.append(f"{sisi}: level/ambang harus int")
        for nama in ("pad", "pad_tele"):
            v = b.get(nama)
            if not (isinstance(v, list) and len(v) == 2):
                galat.append(f"{sisi}: {nama}={v!r} (wajib list 2 angka)")
        n = b.get("n")
        if not isinstance(n, int):
            galat.append(f"{sisi}: n={n!r} bukan int")
        elif n <= 0:
            galat.append(f"{sisi}: n={n} (guard n=0)")
        elif n != 10:
            galat.append(f"{sisi}: n={n} != 10 (pra-registrasi)")
        x = b.get("x")
        if not isinstance(x, int):
            galat.append(f"{sisi}: x={x!r} bukan int")
        elif isinstance(n, int) and not (0 <= x <= n):
            galat.append(f"{sisi}: x={x} di luar 0..n={n}")
        if "n_harap" not in b:
            galat.append(f"{sisi}: n_harap hilang")
    if bd.get("ruleset") != "default":
        galat.append(f"D: ruleset={bd.get('ruleset')!r} (wajib 'default')")
    if bt.get("ruleset") != "tuned":
        galat.append(f"T: ruleset={bt.get('ruleset')!r} (wajib 'tuned')")
    for nama in ("level", "ambang", "mitre_mode", "pad", "pad_tele", "agent_id", "agent_name",
                 "n", "n_harap", "fase_arg", "versi_parser", "harap_event", "custom_min"):
        vd, vt = bd.get(nama), bt.get(nama)
        if vd != vt:
            galat.append(f"{nama}: D={vd!r} != T={vt!r}")
    return galat


def evaluasi_klaim(xd, nd, xt, nt, d, lo, hi):
    l1, u1 = wilson(xd, nd)
    l2, u2 = wilson(xt, nt)
    tumpang = not (u1 < l2 or u2 < l1)
    memuat0 = lo <= 0 <= hi
    ok = (not tumpang) and (not memuat0)
    return tumpang, memuat0, ok


def bandingkan(bd, bt, keluar, kepala=True):
    if kepala:
        keluar(f"fase={bd['fase']} jenis={bd['jenis']} teknik={bd.get('teknik') or '-'} "
               f"metrik={'recall' if bd['jenis'] != 'benign' else 'FPR'}")
    pasangan = [("total", bd["x"], bd["n"], bt["x"], bt["n"])]
    if bd["jenis"] == "benign":
        sd = set((bd.get("subkelas") or {}).keys())
        st = set((bt.get("subkelas") or {}).keys())
        if sd != st:
            keluar(f"  [PERINGATAN] subkelas tidak sama: hanya D={sorted(sd - st)} hanya T={sorted(st - sd)}")
        for k in sorted(sd & st):
            vd, vt = bd["subkelas"][k], bt["subkelas"][k]
            if not (isinstance(vd, list) and len(vd) == 2 and isinstance(vt, list) and len(vt) == 2):
                keluar(f"  [GALAT] subkelas {k} bentuk tidak sah: D={vd!r} T={vt!r}")
                continue
            xd, nd = vd
            xt, nt = vt
            if nd != nt:
                keluar(f"  [PERINGATAN] n subkelas {k} tidak sama: D={nd} T={nt}")
            pasangan.append((k, xd, nd, xt, nt))
    hasil = None
    for nama, xd, nd, xt, nt in pasangan:
        if not all(isinstance(v, int) for v in (xd, nd, xt, nt)) or nd <= 0 or nt <= 0:
            keluar(f"  [{nama}] TIDAK DAPAT DIHITUNG: x/n tidak sah atau n=0 (D={xd}/{nd}, T={xt}/{nt})")
            continue
        hasil_nc = newcombe(xd, nd, xt, nt)
        if hasil_nc is None:
            keluar(f"  [{nama}] TIDAK DAPAT DIHITUNG: n=0")
            continue
        d, lo, hi = hasil_nc
        keluar(f"  [{nama}]")
        keluar("  " + baris("D", xd, nd))
        keluar("  " + baris("T", xt, nt))
        keluar(f"    selisih T-D = {d * 100:+.1f} pp  CI Newcombe 95% = [{lo * 100:+.1f}; {hi * 100:+.1f}] pp".replace(".", ","))
        tumpang, memuat0, ok = evaluasi_klaim(xd, nd, xt, nt, d, lo, hi)
        keluar(f"    aturan_klaim: Wilson_D_T_tumpang_tindih={'YA' if tumpang else 'TIDAK'} "
               f"Newcombe_memuat_0={'YA' if memuat0 else 'TIDAK'} -> "
               f"klaim_selisih={'DIPENUHI' if ok else 'TIDAK-DIPENUHI'}"
               + ("" if ok else " [KLAIM-TIDAK-DIPENUHI]"))
        if nama == "total":
            hasil = (xd / nd, xt / nt)
    if bd["jenis"] != "benign":
        keluar(f"  T: TP_kustom={bt.get('tp_kustom')} TP_bawaan={bt.get('tp_bawaan')} "
               f"hanya_kustom={bt.get('hanya_kustom')} bising_lintas_teknik={bt.get('bising_lintas_teknik')}")
        keluar(f"  D: TP_kustom={bd.get('tp_kustom')} TP_bawaan={bd.get('tp_bawaan')}")
    return hasil


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    makro = "--pelengkap-makro" in argv
    if len(args) != 2:
        print(__doc__)
        return 2
    path_d, path_t = args
    try:
        d = json.load(open(path_d, encoding="utf-8"))
        t = json.load(open(path_t, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"[GALAT] gagal membaca JSON masukan: {e}")
        return 2
    print("=" * 78)
    print("PERBANDINGAN ARM D (default) vs ARM T (tuned) — bandingkan_D_T.py DRAF")
    print(f"D = {path_d} | T = {path_t}")
    print(f"sha256 D = {sha256_berkas(path_d)}")
    print(f"sha256 T = {sha256_berkas(path_t)}")
    print("=" * 78)
    pelanggaran = []
    if not isinstance(d, list) or not isinstance(t, list):
        print("[GALAT] JSON masukan harus berupa list blok (--json-out eval_ronde_v4.py)")
        return 2
    md, mt = {}, {}
    for arm, blok_list, tujuan in (("D", d, md), ("T", t, mt)):
        for b in blok_list:
            if not isinstance(b, dict):
                msg = f"{arm}: elemen blok bukan objek ({type(b).__name__})"
                print(f"[GALAT] {msg}")
                pelanggaran.append(msg)
                continue
            k = kunci(b)
            if k in tujuan:
                msg = f"{arm}: duplikat kunci blok {k}"
                print(f"[GALAT] {msg}")
                pelanggaran.append(msg)
                continue
            tujuan[k] = b
            if b.get("status_beku") is not True:
                msg = f"{arm} blok {k}: status_beku={b.get('status_beku')!r} (wajib True)"
                print(f"[GALAT] {msg}")
                pelanggaran.append(msg)
    recall = {}
    for k in sorted(set(md) | set(mt)):
        print()
        if k not in md or k not in mt:
            print(f"fase={k[0]} jenis={k[1]} teknik={k[2]}: TIDAK ADA di salah satu arm (D={k in md} T={k in mt})")
            continue
        bd, bt = md[k], mt[k]
        if bd.get("status") != "DIHITUNG" or bt.get("status") != "DIHITUNG":
            print(f"  TIDAK DIBANDINGKAN: status D={bd.get('status')} T={bt.get('status')}")
            continue
        if not all(nm in bd for nm in ("x", "n")) or not all(nm in bt for nm in ("x", "n")):
            msg = f"blok {k} berstatus DIHITUNG tetapi x/n tidak lengkap (D={('x' in bd, 'n' in bd)} T={('x' in bt, 'n' in bt)})"
            print(f"[GALAT] {msg}")
            pelanggaran.append(msg)
            print(f"  TIDAK DIBANDINGKAN: {msg}")
            continue
        galat = cek_param(bd, bt)
        if galat:
            for g in galat:
                print(f"[GALAT] parameter blok {k}: {g}")
                pelanggaran.append(f"{k}: {g}")
            print("  TIDAK DIBANDINGKAN: pelanggaran parameter wajib")
            continue
        print(f"fase={bd['fase']} jenis={bd['jenis']} teknik={bd.get('teknik') or '-'} "
              f"metrik={'recall' if bd['jenis'] != 'benign' else 'FPR'}")
        r = bandingkan(bd, bt, print, kepala=False)
        if r and bd["jenis"] != "benign":
            recall[k] = r
    if makro and recall:
        print()
        print("[PELENGKAP — pelengkap, post-hoc, tidak dipra-registrasi]")
        print(f"  rata-rata recall lintas {len(recall)} teknik: "
              f"D={pct(sum(v[0] for v in recall.values()) / len(recall))}% "
              f"T={pct(sum(v[1] for v in recall.values()) / len(recall))}% "
              "(bukan metrik gabungan resmi; bergantung pada pilihan teknik)")
    print()
    if pelanggaran:
        print(f"GALAT: {len(pelanggaran)} pelanggaran wajib — perbandingan TIDAK SAH (kode keluar 1)")
    print("SELESAI")
    return 1 if pelanggaran else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
