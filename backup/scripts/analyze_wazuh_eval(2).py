#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
analyze_wazuh_eval.py
Klasifikasi alert Wazuh menjadi Confusion Matrix sesuai metodologi skripsi:
unit analisis = per iterasi eksekusi (jendela marker START/END dari `logger`),
ambang deteksi positif = alert level >= 5.

CARA PAKAI
1) Di Wazuh Manager (setelah fase pengujian selesai):
     sudo cp /var/ossec/logs/alerts/alerts.json /tmp/alerts_faseX.json
2) Di target server (ekspor marker ground-truth — pencocokan menerima baik
   'BENIGN-iter…' maupun 'BENIGN-WORKLOAD-iter…'):
     sudo journalctl -o short-precise --since "<mulai run resmi>" | \
       grep -E "(TEST|BENIGN)-[A-Za-z0-9._-]*-iter[0-9]+-(START|END)" > /tmp/markers_faseX.txt
3) Salin kedua file ke satu mesin, lalu:
     python3 analyze_wazuh_eval.py --alerts alerts_faseX.json \
         --markers markers_faseX.txt --year 2026 --outdir hasil_faseX

ASUMSI PENTING
- Jam kedua VM harus sinkron (chrony / Guest Additions time sync). Bila tahu
  selisih jam antara target dan manager, berikan --tolerance <detik>.
- Timestamp dibandingkan sebagai wall-clock; kedua VM diasumsikan satu zona waktu.

OUTPUT
- <outdir>/summary.txt          : confusion matrix + metrik + tabel per skenario
- <outdir>/classification_audit.csv : jejak audit per alert (bukti klasifikasi)
- <outdir>/window_units.csv     : satu baris per unit analisis (iterasi)
"""
import argparse
import csv
import json
import os
import re
import sys
from datetime import datetime, timedelta

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}

SYSLOG_RE = re.compile(
    # menerima 'Nov 25 09:00:00 host ...' (journalctl -o short) MAUPUN
    # 'Nov 25 09:00:00.914020 host ...' (journalctl -o short-precise)
    r"^([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?\s+\S+\s+(.*)$")
# Contoh marker: TEST-T1110.001-iter3-START | BENIGN-WORKLOAD-iter1-END | BENIGN-iter1-START
MARKER_RE = re.compile(
    r"((?:TEST|BENIGN)(?:-[A-Za-z0-9.\-_]+)*?)-iter(\d+)-(START|END)")
ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})")


def parse_syslog_ts(line, year):
    m = SYSLOG_RE.match(line.strip())
    if not m:
        return None
    mon, day, hh, mm, ss, _rest = m.groups()
    if mon not in MONTHS:
        return None
    try:
        return datetime(year, MONTHS[mon], int(day), int(hh), int(mm), int(ss))
    except ValueError:
        return None


def parse_alert_ts(ts):
    m = ISO_RE.match(str(ts))
    if not m:
        return None
    y, mo, d, hh, mm, ss = map(int, m.groups())
    try:
        return datetime(y, mo, d, hh, mm, ss)
    except ValueError:
        return None


def load_markers(path, year):
    """Kembalikan windows: {(scenario, iter): [start, end]} dan daftar marker mentah."""
    windows = {}
    raw = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            mm = MARKER_RE.search(line)
            if not mm:
                continue
            ts = parse_syslog_ts(line, year)
            if ts is None:
                continue
            scenario, it, kind = mm.group(1), int(mm.group(2)), mm.group(3)
            raw.append((ts, scenario, it, kind))
            key = (scenario, it)
            if kind == "START":
                if key in windows and windows[key][0] is None:
                    windows[key][0] = ts
                else:
                    windows[key] = [ts, None]
            else:
                if key in windows:
                    windows[key][1] = ts
                else:
                    windows[key] = [None, ts]
    # tutup window yang END-nya hilang (+10 menit) atau START-nya hilang
    fixed = {}
    for (scen, it), (start, end) in windows.items():
        if start is not None and end is None:
            end = start + timedelta(minutes=10)
        elif start is None:
            continue  # tidak bisa diatribusikan tanpa START
        fixed[(scen, it)] = (start, end)
    return fixed, raw


def scenario_type(scenario):
    return "benign" if scenario.startswith("BENIGN") else "attack"


def base_technique(scenario):
    """TEST-T1110.001 -> T1110 ; TEST-T1059.004 -> T1059 ; TEST-T1046.12 -> T1046"""
    token = scenario.split("-", 1)[1] if "-" in scenario else scenario
    return token.split(".")[0]


def load_alerts(path):
    alerts = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                print(f"  [skip] baris {n}: bukan JSON valid", file=sys.stderr)
                continue
            rule = obj.get("rule", {}) or {}
            mitre = (rule.get("mitre") or {}).get("id") or []
            alerts.append({
                "ts_raw": obj.get("timestamp", ""),
                "ts": parse_alert_ts(obj.get("timestamp", "")),
                "rule_id": rule.get("id", ""),
                "level": int(rule.get("level", 0) or 0),
                "desc": rule.get("description", ""),
                "mitre": ",".join(mitre) if mitre else "",
                "agent": (obj.get("agent") or {}).get("name", ""),
                "full_log": (obj.get("full_log") or "")[:180],
            })
    return alerts


def metrics(tp, fp, fn, tn):
    dr = tp / (tp + fn) if (tp + fn) else 0.0          # = Recall
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    f1 = (2 * prec * dr / (prec + dr)) if (prec + dr) else 0.0
    return dr, fpr, prec, f1


def parse_arg_time(s):
    """'YYYY-MM-DD HH:MM[:SS]' atau 'YYYY-MM-DD' -> naive datetime, atau exit."""
    if s is None:
        return None
    s = s.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    sys.exit("Format waktu harus 'YYYY-MM-DD HH:MM[:SS]' atau 'YYYY-MM-DD': %r" % s)


def main():
    ap = argparse.ArgumentParser(description="Evaluasi confusion matrix alert Wazuh")
    ap.add_argument("--alerts", required=True, help="alerts.json (satu JSON per baris)")
    ap.add_argument("--markers", required=True, help="marker logger dari syslog target")
    ap.add_argument("--year", type=int, default=2026, help="tahun log syslog (syslog tidak mencantumkan tahun)")
    ap.add_argument("--level", type=int, default=5, help="ambang level alert positif (default 5)")
    ap.add_argument("--tolerance", type=int, default=0,
                    help="koreksi drift jam target->manager dalam detik (waktu alert + tolerance)")
    ap.add_argument("--strict-mitre", action="store_true",
                    help="alert di jendela serangan hanya dihitung bila MITRE id-nya cocok dengan teknik skenario")
    ap.add_argument("--since", default=None,
                    help="abaikan marker & alert SEBELUM waktu ini: 'YYYY-MM-DD HH:MM[:SS]' — "
                         "untuk membuang sisa pilot/uji coba dari file yang sama")
    ap.add_argument("--until", default=None,
                    help="abaikan marker & alert SETELAH waktu ini (opsional)")
    ap.add_argument("--outdir", default="hasil_evaluasi")
    args = ap.parse_args()
    since = parse_arg_time(args.since)
    until = parse_arg_time(args.until)

    windows, raw_markers = load_markers(args.markers, args.year)
    # marker di luar rentang eksperimen resmi dibuang (mis. sisa pilot lama)
    if since:
        windows = {k: v for k, v in windows.items() if v[0] >= since}
    if until:
        windows = {k: v for k, v in windows.items() if v[0] <= until}
    alerts = load_alerts(args.alerts)
    if not windows:
        sys.exit("TIDAK ADA marker valid di file markers — periksa grep syslog / nilai --since.")
    if not alerts:
        sys.exit("TIDAK ADA alert terbaca — periksa format alerts.json.")

    scen_iter = sorted({(s, i) for (s, i) in windows.keys()},
                       key=lambda k: windows[k][0])
    tol = timedelta(seconds=args.tolerance)

    # --- atribusi alert -> jendela ---
    audit = []
    window_hits = {k: [] for k in scen_iter}
    unattributed, below, pre_exp = [], 0, 0
    for a in alerts:
        if a["ts"] is None:
            unattributed.append((a, "timestamp tak terbaca"))
            continue
        t = a["ts"] + tol
        if (since and t < since) or (until and t > until):
            pre_exp += 1
            audit.append([a["ts_raw"], a["rule_id"], a["level"], a["mitre"],
                          a["desc"], "-", "-", "PRA/POST-EKSPERIMEN (diabaikan)"])
            continue
        if a["level"] < args.level:
            below += 1
            audit.append([a["ts_raw"], a["rule_id"], a["level"], a["mitre"],
                          a["desc"], "-", "-", "DIABAIKAN (level<%d)" % args.level])
            continue
        matched = [k for k in scen_iter if windows[k][0] <= t <= windows[k][1]]
        if not matched:
            unattributed.append((a, "di luar semua jendela marker"))
            audit.append([a["ts_raw"], a["rule_id"], a["level"], a["mitre"],
                          a["desc"], "-", "-", "TAK TERATRIBUSI"])
            continue
        for k in matched:
            window_hits[k].append(a)
            scen = k[0]
            if scenario_type(scen) == "benign":
                role = "FP-EVIDENCE"
            else:
                ok = True
                if args.strict_mitre:
                    base = base_technique(scen)
                    ok = any(m.startswith(base) for m in a["mitre"].split(",") if m)
                role = "TP-EVIDENCE" if ok else ("MATCH-TANPA-MITRE (hanya non-strict)" if not args.strict_mitre else "MITRE-TIDAK-COCOK")
            audit.append([a["ts_raw"], a["rule_id"], a["level"], a["mitre"],
                          a["desc"], scen, "iter%d" % k[1], role])

    # --- hitung per unit analisis ---
    per_scen = {}
    units = []
    tp = fp = fn = tn = 0
    for (scen, it) in scen_iter:
        hits = window_hits[(scen, it)]
        stype = scenario_type(scen)
        if stype == "attack":
            ok = bool(hits)
            if args.strict_mitre:
                base = base_technique(scen)
                ok = any(any(m.startswith(base) for m in h["mitre"].split(",") if m)
                         for h in hits)
            cls = "TP" if ok else "FN"
            tp += 1 if ok else 0
            fn += 0 if ok else 1
        else:
            ok = bool(hits)
            cls = "FP" if ok else "TN"
            fp += 1 if ok else 0
            tn += 0 if ok else 1
        units.append([scen, it, stype, len(hits), cls])
        s = per_scen.setdefault(scen, {"TP": 0, "FN": 0, "FP": 0, "TN": 0})
        s[cls] += 1

    dr, fpr, prec, f1 = metrics(tp, fp, fn, tn)

    os.makedirs(args.outdir, exist_ok=True)
    lines = []
    lines.append("HASIL EVALUASI (unit analisis = iterasi, ambang level >= %d)" % args.level)
    lines.append("=" * 64)
    lines.append("TP=%d  FN=%d  FP=%d  TN=%d" % (tp, fn, fp, tn))
    lines.append("Detection Rate / Recall : %.2f%%" % (dr * 100))
    lines.append("False Positive Rate     : %.2f%%" % (fpr * 100))
    lines.append("Precision               : %.2f%%" % (prec * 100))
    lines.append("F1-Score                : %.2f%%" % (f1 * 100))
    lines.append("")
    lines.append("Per skenario:")
    lines.append("%-24s %5s %5s %5s %5s" % ("Skenario", "TP", "FN", "FP", "TN"))
    for scen in sorted(per_scen):
        s = per_scen[scen]
        lines.append("%-24s %5d %5d %5d %5d" % (scen, s["TP"], s["FN"], s["FP"], s["TN"]))
    lines.append("")
    lines.append("Total alert dibaca           : %d" % len(alerts))
    lines.append("Alert pra/post-eksperimen    : %d (diabaikan via --since/--until)" % pre_exp)
    lines.append("Alert di bawah ambang        : %d (diabaikan)" % below)
    lines.append("Alert tak teratribusi        : %d  <-- HARUS 0; bila >0 berarti" % len(unattributed))
    lines.append("                               ada alert di luar jendela marker / jam VM tidak sinkron")
    summary = "\n".join(lines)
    with open(os.path.join(args.outdir, "summary.txt"), "w", encoding="utf-8") as f:
        f.write(summary + "\n")

    with open(os.path.join(args.outdir, "classification_audit.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["timestamp", "rule_id", "level", "mitre", "description",
                    "skenario", "iterasi", "peran"])
        w.writerows(audit)

    with open(os.path.join(args.outdir, "window_units.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["skenario", "iterasi", "tipe", "jumlah_alert_level>=", "klasifikasi"])
        w.writerows(units)

    print(summary)
    print("\nFile output: %s/{summary.txt,classification_audit.csv,window_units.csv}" % args.outdir)


if __name__ == "__main__":
    main()
