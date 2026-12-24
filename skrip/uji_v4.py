#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uji_v4.py — DATA SINTETIS — UJI UNIT PARSER (bukan hasil ronde, tanpa angka H0/H1).
Menjalankan eval_ronde_v3.py (beku) dan eval_ronde_v4.py pada data sintetis dan menguji:
  R1/R2  regresi: keluaran v4 minus baris "[V4]" dan baris kepala == keluaran v3 (t1059, benign)
  U1..U8 perilaku baru (t1110, t1046, filter fase, marker per fase, gerbang, agen non-target)
  C1     bandingkan_D_T.py
Pemakaian: python3 uji_v4.py   (berkas v3/v4/bandingkan di direktori yang sama)
"""
import json, os, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import eval_ronde_v4 as ev4  # noqa: E402
import bandingkan_D_T as bdmod  # noqa: E402
TZ = timezone(timedelta(hours=8))
GAGAL = []


def iso(ep):
    return datetime.fromtimestamp(ep, TZ).strftime("%Y-%m-%dT%H:%M:%S.123+0800")


def alert(ep, rid, lvl, mitre, agent="001", nama="target-server-01"):
    return {"timestamp": iso(ep), "agent": {"id": agent, "name": nama},
            "rule": {"id": str(rid), "level": lvl, "mitre": {"id": mitre} if mitre else {}}}


def arsip_audit(ep):
    return {"timestamp": iso(ep), "agent": {"id": "001"}, "decoder": {"name": "auditd", "parent": "auditd"},
            "data": {"audit": {"key": "exec_detection"}}, "full_log": "type=SYSCALL msg=audit(1:1): key=exec_detection"}


def tulis_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def windows(fase, base, kelas=None, n=10, jarak=270, dur=14):
    return [(fase, i, base + (i - 1) * jarak, base + (i - 1) * jarak + dur, kelas(i) if kelas else "-") for i in range(1, n + 1)]


def tulis_jendela(path, wins):
    with open(path, "w") as f:
        for fase, i, t0, t1, k in wins:
            f.write(f"{fase}\t{i}\t{t0}\t{t1}\t{k}\t49\tOK\n")


def tulis_markers(path, wins):
    with open(path, "w") as f:
        for fase, i, t0, t1, k in wins:
            f.write(f"{iso(t0)[:19]}+08:00\t{fase}\t{i}\tSTART\tSES\n{iso(t1)[:19]}+08:00\t{fase}\t{i}\tEND\tSES\n")


def jalan(skrip, args):
    p = subprocess.run([sys.executable, os.path.join(AQUI, skrip)] + args, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def v4(args):
    return jalan("eval_ronde_v4.py", args)


def cek(nama, kondisi, info=""):
    print(("PASS " if kondisi else "FAIL ") + nama + (f"  [{info}]" if (info and not kondisi) else ""))
    if not kondisi:
        GAGAL.append(nama)


def inti(teks):
    """Bandingkan mulai dari baris 'BLOK ' pertama (kepala memang berbeda) dan buang baris [V4]."""
    out, mulai = [], False
    for b in teks.splitlines():
        if b.startswith("BLOK "):
            mulai = True
        if not mulai or b.strip().startswith("[V4]"):
            continue
        out.append(b)
    return "\n".join(out)


def main():
    import hashlib
    v3 = os.path.join(AQUI, "eval_ronde_v3.py")
    if not os.path.exists(v3):
        print("GALAT: eval_ronde_v3.py (beku) harus berada di direktori yang sama dengan uji_v4.py.")
        return 3
    h = hashlib.sha256(open(v3, "rb").read()).hexdigest()
    print("sha256 eval_ronde_v3.py =", h)
    if not h.startswith("339cf43e"):
        print("GALAT: eval_ronde_v3.py bukan versi beku (339cf43e...). Uji dihentikan.")
        return 3
    d = tempfile.mkdtemp(prefix="uji_v4_")
    P = lambda n: os.path.join(d, n)
    base = 1797987192
    # ---------- R1: regresi t1059 (jendela/markers asli H1 Fase 3, alert sintetis) ----------
    w3 = windows(3, base, n=10, jarak=270)
    tulis_jendela(P("j3.tsv"), w3); tulis_markers(P("m3.tsv"), w3)
    al = []
    for _, i, t0, t1, _k in w3:
        al += [alert(t0 + 8, 100311, 8, ["T1059.004"]), alert(t0 + 4, 100310, 3, ["T1059.004"])]
    al.append(alert(base + 5, 5710, 10, ["T1110.001"], agent="000", nama="wazuh-manager"))
    tulis_jsonl(P("a3.json"), al)
    tulis_jsonl(P("ar3.json"), [arsip_audit(t0 + 2) for _, _, t0, _, _ in w3])
    arg = ["--ronde", "SINTETIS", "--alerts", P("a3.json"), "--archives", P("ar3.json"), "--jendela", P("j3.tsv"),
           "--markers", P("m3.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004",
           "--ruleset", "tuned", "--include-posthoc", "--pad-end-extra", "0,5,30,60"]
    r3, o3 = jalan("eval_ronde_v3.py", arg); r4, o4 = v4(arg)
    cek("R1 regresi t1059: kode keluar sama dan 0", r3 == r4 == 0, f"{r3},{r4}")
    cek("R1 regresi t1059: keluaran identik di luar baris [V4]/kepala", inti(o3) == inti(o4))
    cek("R1 v4 menambah baris [V4] (atribusi per iterasi)", "[V4] ATRIBUSI PER RULE ID" in o4 and "TP_unit_kustom  = 10/10" in o4)
    # ---------- R2: regresi benign ----------
    w2 = windows(2, base, kelas=lambda i: "B_murni" if i <= 5 else "B_near_miss")
    tulis_jendela(P("j2.tsv"), w2)
    al = []
    for _, i, t0, t1, k in w2:
        if k == "B_near_miss":
            al += [alert(t0 + 3, 5760, 5, ["T1110.001", "T1021.004"]), alert(t0 + 4, 5760, 5, ["T1110.001", "T1021.004"]),
                   alert(t0 + 5, 5503, 5, ["T1110.001"])]
    tulis_jsonl(P("a2.json"), al)
    tulis_jsonl(P("ar2.json"), [arsip_audit(t0 + 2) for _, _, t0, _, _ in w2])
    arg = ["--ronde", "SINTETIS", "--alerts", P("a2.json"), "--archives", P("ar2.json"), "--jendela", P("j2.tsv"),
           "--fase", "2", "--jenis", "benign", "--ruleset", "default", "--include-posthoc", "--pad-end-extra", "0,5,30"]
    r3, o3 = jalan("eval_ronde_v3.py", arg); r4, o4 = v4(arg)
    cek("R2 regresi benign: keluaran identik di luar baris [V4]/kepala", r3 == r4 == 0 and inti(o3) == inti(o4))
    cek("R2 hasil benign: B_murni 0/5, B_near_miss 5/5", "B_murni" in o4 and "= 0/5 unit FP" in o4 and "= 5/5 unit FP" in o4)
    # ---------- U1: benign arm T (5760/5503 level 4) ----------
    al = []
    for _, i, t0, t1, k in w2:
        if k == "B_near_miss":
            al += [alert(t0 + 3, 5760, 4, ["T1110.001"]), alert(t0 + 4, 5760, 4, ["T1110.001"]), alert(t0 + 5, 5503, 4, ["T1110.001"])]
    tulis_jsonl(P("a2t.json"), al)
    arg = ["--alerts", P("a2t.json"), "--archives", P("ar2.json"), "--jendela", P("j2.tsv"), "--fase", "2",
           "--jenis", "benign", "--ruleset", "tuned", "--json-out", P("b_T.json")]
    r, o = v4(arg)
    cek("U1 benign tuned: FP 0/10 dan sub-ambang tercetak (konstruksi)", "FP_unit       = 0" in o and "'5760/L4': 10" in o and "karena AMBANG" in o)
    # ---------- U2/U3: T1110 default dan tuned ----------
    w1 = windows(1, base)
    tulis_jendela(P("j1.tsv"), w1); tulis_markers(P("m1.tsv"), w1)
    ar1 = [arsip_audit(t0 + 2) for _, _, t0, _, _ in w1]
    # default: 5760 level 5 x5 per iterasi (mitre strict cocok)
    al = [alert(t0 + 2 + k, 5760, 5, ["T1110.001", "T1021.004"]) for _, i, t0, t1, _k in w1 for k in range(5)]
    tulis_jsonl(P("a1d.json"), al)
    for _, i, t0, t1, _k in w1:
        n = 5
        ar1 += [{"timestamp": iso(t0 + 2 + k), "agent": {"id": "001"}, "decoder": {"name": "sshd"},
                 "full_log": f"sshd[1]: Failed password for targetuser from 127.0.0.1 port {40000 + i * 10 + k} ssh2"} for k in range(n)]
    tulis_jsonl(P("ar1d.json"), ar1)
    base_arg = ["--alerts", P("a1d.json"), "--archives", P("ar1d.json"), "--jendela", P("j1.tsv"), "--markers", P("m1.tsv"),
                "--fase", "1", "--jenis", "t1110", "--teknik", "T1110.001"]
    r, o = v4(base_arg + ["--ruleset", "default", "--json-out", P("d1_D.json")])
    cek("U2 t1110 default: TP 10/10, kustom nol secara konstruksi", "TP_unit       = 10" in o and "TP_unit_kustom  = 0/10" in o and "secara KONSTRUKSI" in o)
    # tuned: 5760 lvl4; 100320 pada iterasi 1..8; iterasi 9,10 hanya 4 event; 5763 (T1110) bising
    al = []
    ar1 = [arsip_audit(t0 + 2) for _, _, t0, _, _ in w1]
    for _, i, t0, t1, _k in w1:
        n = 5 if i <= 8 else 4
        al += [alert(t0 + 2 + k, 5760, 4, ["T1110.001", "T1021.004"]) for k in range(n)]
        if i <= 8:
            al.append(alert(t0 + 6, 100320, 10, ["T1110.001"]))
        if i == 2:
            al.append(alert(t0 + 7, 5763, 10, ["T1110"]))
        ar1 += [{"timestamp": iso(t0 + 2 + k), "agent": {"id": "001"}, "decoder": {"name": "sshd"},
                 "full_log": f"sshd[1]: Failed password for targetuser from 127.0.0.1 port {40000 + i * 10 + k} ssh2"} for k in range(n)]
    tulis_jsonl(P("a1t.json"), al); tulis_jsonl(P("ar1t.json"), ar1)
    arg = ["--alerts", P("a1t.json"), "--archives", P("ar1t.json"), "--jendela", P("j1.tsv"), "--markers", P("m1.tsv"),
           "--fase", "1", "--jenis", "t1110", "--teknik", "T1110.001", "--ruleset", "tuned", "--json-out", P("d1_T.json")]
    r, o = v4(arg)
    cek("U3 t1110 tuned: TP 8/10 (iterasi 9,10 FN)", "TP_unit       = 8   FN_unit = 2" in o)
    cek("U3 atribusi: hanya_kustom 8/10, 5763 (T1110 tanpa .001) = bising 1 dan tidak dihitung TP", "hanya_kustom = 8/10" in o and "tak cocok T1110.001; bukan TP, bukan gerbang) = 1" in o and "5763/L10/T1110" in o)
    cek("U3 telemetri event: iterasi 9,10 KURANG", "iterasi_event_kurang = [9, 10]" in o)
    # ---------- U4/U5: T1046 ----------
    w4 = windows(4, base + 4000)
    tulis_jendela(P("j4.tsv"), w4); tulis_markers(P("m4.tsv"), w4)
    ar4 = [arsip_audit(t0 + 2) for _, _, t0, _, _ in w4]
    for _, i, t0, t1, _k in w4:
        ar4 += [{"timestamp": iso(t0 + 1 + (k // 60)), "agent": {"id": "001"}, "decoder": {"name": "kernel"},
                 "full_log": f"kernel: IPT-SCAN-IN IN=lo OUT= SRC=127.0.0.1 DST=127.0.0.1 PROTO=TCP SPT={50000 + k} DPT={k + 1}"} for k in range(122)]
    tulis_jsonl(P("ar4.json"), ar4)
    with open(P("bukti4.txt"), "w") as f:
        f.write("[FASE] fase=4 nama=T1046_nmap_loopback mulai=x\n")
        for _, i, t0, t1, _k in w4:
            f.write(f"[TELEMETRI] iter={i} t0={t0} t1={t1} detik=17 execve_kerja_delta=3 ipt=122 exit_kerja=0 status=OK\n")
    tulis_jsonl(P("a4t.json"), [alert(t0 + 3, 100211, 8, ["T1046"]) for _, _, t0, _, _ in w4] + [alert(t0 + 1, 100210, 3, None) for _, _, t0, _, _ in w4])
    tulis_jsonl(P("a4d.json"), [])
    a4 = ["--archives", P("ar4.json"), "--jendela", P("j4.tsv"), "--markers", P("m4.tsv"), "--fase", "4", "--jenis", "t1046",
          "--teknik", "T1046", "--bukti", P("bukti4.txt")]
    r, o = v4(["--alerts", P("a4t.json")] + a4 + ["--ruleset", "tuned", "--json-out", P("d4_T.json")])
    cek("U4 t1046 tuned: TP 10/10 oleh rule kustom 100211; event CUKUP; ipt_bukti terbaca", "TP_unit       = 10" in o and "hanya_kustom = 10/10" in o and "-> CUKUP" in o and "ipt_bukti_ronde=122" in o)
    r, o = v4(["--alerts", P("a4d.json")] + a4 + ["--ruleset", "default", "--json-out", P("d4_D.json")])
    cek("U5 t1046 default tanpa alert: 0/10, event tetap CUKUP", "TP_unit       = 0   FN_unit = 10" in o and "-> CUKUP" in o)
    # ---------- U6: filter fase dan marker per fase ----------
    tulis_jendela(P("jgab.tsv"), w1 + w4)
    with open(P("mgab.tsv"), "w") as f:
        f.write(open(P("m1.tsv")).read() + open(P("m4.tsv")).read())
    gab = ["--alerts", P("a4t.json"), "--archives", P("ar4.json"), "--jendela", P("jgab.tsv"), "--markers", P("mgab.tsv"),
           "--fase", "4", "--jenis", "t1046", "--teknik", "T1046", "--ruleset", "tuned"]
    r, o = v4(gab)
    cek("U6 v4 memfilter fase 4 dari jendela gabungan; marker COCOK", "filter_fase=4: 10 dari 20" in o and "cek_silang   = COCOK" in o and "TP_unit       = 10" in o)
    gab3 = ["t1059" if a == "t1046" else a for a in gab]   # v3 hanya mengenal benign/t1059
    r, o3 = jalan("eval_ronde_v3.py", gab3)
    cek("U6 v3 (batasan yang diperbaiki): memuat 20 baris dan cek marker SELISIH", "baris_data   = 20" in o3 and "cek_silang   = SELISIH" in o3)
    # ---------- U7: gerbang tak teratribusi ----------
    tulis_jsonl(P("a1g.json"), [alert(w1[0][3] + 100, 100320, 10, ["T1110.001"])] + [alert(t0 + 6, 100320, 10, ["T1110.001"]) for _, _, t0, _, _ in w1])
    r, o = v4(["--alerts", P("a1g.json"), "--archives", P("ar1t.json"), "--jendela", P("j1.tsv"), "--fase", "1", "--jenis", "t1110",
               "--teknik", "T1110.001", "--ruleset", "tuned", "--json-out", P("g.json")])
    cek("U7 alert tak teratribusi -> SKOR=TIDAK SAH dan JSON status TIDAK_SAH", "SKOR=TIDAK SAH" in o and json.load(open(P("g.json")))[0]["status"] == "TIDAK_SAH")
    # ---------- U8: agen non-target tidak dihitung ----------
    tulis_jsonl(P("a1n.json"), [alert(w1[0][2] + 5, 100320, 10, ["T1110.001"], agent="000", nama="wazuh-manager")])
    r, o = v4(["--alerts", P("a1n.json"), "--archives", P("ar1t.json"), "--jendela", P("j1.tsv"), "--fase", "1", "--jenis", "t1110",
               "--teknik", "T1110.001"])
    cek("U8 alert agen 000 tidak dihitung TP (TP 0/10)", "TP_unit       = 0   FN_unit = 10" in o)
    # ---------- U9: validasi argumen ----------
    r, o = v4(["--alerts", P("a1t.json"), "--jendela", P("j1.tsv"), "--fase", "1", "--jenis", "t1110"])
    cek("U9 t1110 tanpa --teknik -> galat (kode 2)", r == 2 and "memerlukan --teknik" in o)
    # ============ TES PERBAIKAN v4 (D14) — setiap butir diverifikasi terhadap v3 ============
    ok3 = [alert(t0 + 8, 100311, 8, ["T1059.004"]) for _, _, t0, _, _ in w3]
    tulis_jsonl(P("ar3.json"), [arsip_audit(t0 + 2) for _, _, t0, _, _ in w3])
    a3 = ["--archives", P("ar3.json"), "--jendela", P("j3.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004",
          "--ruleset", "tuned"]
    # B1: timestamp mustahil -> tz_err dan SKOR TIDAK SAH, tanpa crash (v3 crash)
    bad = ok3 + [{"timestamp": "2026-99-99T00:00:00.000+0800", "rule": {"id": "1", "level": 9}, "agent": {"id": "001", "name": "target-server-01"}},
                 {"timestamp": "2026-12-23T08:00:00.000+9999", "rule": {"id": "1", "level": 9}, "agent": {"id": "001", "name": "target-server-01"}}]
    tulis_jsonl(P("b1.json"), bad)
    r3b, o3b = jalan("eval_ronde_v3.py", ["--alerts", P("b1.json")] + a3)
    r4b, o4b = v4(["--alerts", P("b1.json")] + a3)
    cek("B1 v3 crash pada timestamp mustahil (bukti klaim)", r3b != 0 and "ValueError" in o3b)
    cek("B1 v4 tidak crash: tz_err=2 dan SKOR TIDAK SAH", r4b == 0 and "tz_err alerts (timestamp tanpa zona/tak terbaca, DITOLAK) = 2" in o4b and "SKOR=TIDAK SAH" in o4b and "alerts.json: tz_err=2" in o4b)
    # B1b: akhiran Z diterima (UTC)
    t0z = w3[0][2]
    zulu = datetime.fromtimestamp(t0z + 8, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.123Z")
    tulis_jsonl(P("b1z.json"), ok3[1:] + [{"timestamp": zulu, "rule": {"id": "100311", "level": 8, "mitre": {"id": ["T1059.004"]}}, "agent": {"id": "001", "name": "target-server-01"}}])
    r, o = v4(["--alerts", P("b1z.json")] + a3)
    cek("B1b akhiran Z diterima sebagai UTC (TP 10/10, tz_err 0)", "TP_unit       = 10" in o and "= 0\n" in o.split("tz_err alerts")[1][:140] + "\n")
    # B2: marker kosong -> TIDAK LENGKAP + gerbang (v3: COCOK)
    open(P("kosong.tsv"), "w").write("")
    tulis_jsonl(P("b2.json"), ok3)
    r3b, o3b = jalan("eval_ronde_v3.py", ["--alerts", P("b2.json"), "--markers", P("kosong.tsv")] + a3)
    r4b, o4b = v4(["--alerts", P("b2.json"), "--markers", P("kosong.tsv")] + a3)
    cek("B2 v3 mencetak COCOK pada marker kosong (bukti klaim)", "cek_silang   = COCOK" in o3b)
    cek("B2 v4: TIDAK LENGKAP dan SKOR TIDAK SAH", "cek_silang   = TIDAK LENGKAP" in o4b and "SKOR=TIDAK SAH" in o4b and "markers tidak lengkap" in o4b)
    # B3: validasi jendela
    baris = open(P("j3.tsv")).read().splitlines()
    open(P("jdup.tsv"), "w").write("\n".join(baris + [baris[0]]) + "\n")
    open(P("j9.tsv"), "w").write("\n".join(baris[:9]) + "\n")
    f = baris[0].split("\t"); f[2], f[3] = f[3], f[2]
    open(P("jrev.tsv"), "w").write("\n".join(["\t".join(f)] + baris[1:]) + "\n")
    tulis_jendela(P("jov.tsv"), windows(3, base, jarak=10))
    aa = ["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004"]
    r3d, o3d = jalan("eval_ronde_v3.py", aa + ["--jendela", P("jdup.tsv")])
    cek("B3 v3 menerima duplikat jendela dan menghitung 11 unit (bukti klaim)", r3d == 0 and "baris_data   = 11" in o3d)
    for nama, berkas, frasa in (("duplikat", "jdup.tsv", "duplikat (fase,iterasi)"), ("t0>t1", "jrev.tsv", "t0>t1"),
                                ("tumpang tindih", "jov.tsv", "tumpang tindih"), ("jumlah", "j9.tsv", "jumlah jendela=9")):
        r, o = v4(aa + ["--jendela", P(berkas)])
        cek(f"B3 v4 menolak jendela {nama} (kode 2, tanpa skor)", r == 2 and frasa in o and "TP_unit" not in o, o[-300:])
    r, o = v4(aa + ["--jendela", P("j9.tsv"), "--n-harap", "9"])
    cek("B3 v4 menerima 9 jendela bila --n-harap 9", r == 0 and "JENDELA_TIDAK_VALID" not in o)
    # B4: agen non-target di arsip tidak mencemari telemetri
    ar_n = [arsip_audit(t0 + 2) for _, _, t0, _, _ in w3] + [{"timestamp": iso(w3[0][2] + 3), "agent": {"id": "000"}, "decoder": {"name": "x"}, "full_log": "audit_enabled=0 lost=7"}]
    tulis_jsonl(P("ar_n.json"), ar_n)
    ab = ["--alerts", P("b2.json"), "--archives", P("ar_n.json"), "--jendela", P("j3.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004"]
    r3n, o3n = jalan("eval_ronde_v3.py", ab); r4n, o4n = v4(ab)
    l3 = [l for l in o3n.splitlines() if "iter  1:" in l][0]; l4 = [l for l in o4n.splitlines() if "iter  1:" in l][0]
    cek("B4 v3 tercemar agen 000 (audit_enabled=0:1)", "audit_enabled=0:1" in l3 and "TIDAK TERBUKTI" in l3)
    cek("B4 v4 mengabaikan agen 000: audit_enabled=0:0, TERBUKTI, jumlah non-target dilaporkan", "audit_enabled=0:0" in l4 and "bukti_telemetri=TERBUKTI" in l4 and "agen non-target (tidak dipakai telemetri) = 1" in o4n)
    # B5: fase '03' dinormalkan
    tulis_jendela(P("j03.tsv"), [("03",) + w[1:] for w in w3])
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j03.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004"])
    cek("B5 fase '03' == '3' (tanpa galat)", r == 0 and "TP_unit       = 10" in o)
    # B6: telemetri per fase — F1/F4 tanpa event mentah -> TIDAK TERBUKTI
    tulis_jsonl(P("ar_audit_saja.json"), [arsip_audit(t0 + 2) for _, _, t0, _, _ in w1])
    tulis_jsonl(P("a1x.json"), [alert(t0 + 6, 100320, 10, ["T1110.001"]) for _, _, t0, _, _ in w1])
    r, o = v4(["--alerts", P("a1x.json"), "--archives", P("ar_audit_saja.json"), "--jendela", P("j1.tsv"), "--fase", "1", "--jenis", "t1110", "--teknik", "T1110.001", "--ruleset", "tuned"])
    cek("B6 F1: tanpa baris 'Failed password' bukti_telemetri = TIDAK TERBUKTI (exec_detection tidak cukup)", "bukti_telemetri=TIDAK TERBUKTI" in o and "tidak ada baris event mentah teknik (failed_password)" in o)
    # B7: id 001 + nama berbeda tetap target (id utama), konsistensi nama dilaporkan
    tulis_jsonl(P("a7.json"), [alert(t0 + 8, 100311, 8, ["T1059.004"], nama="nama-lain") for _, _, t0, _, _ in w3])
    r, o = v4(["--alerts", P("a7.json")] + a3)
    cek("B7 id=001 dengan nama berbeda tetap target; konsistensi nama dilaporkan", "TP_unit       = 10" in o and "agent.name != 'target-server-01' = 10" in o)
    # B8: json_err menggerbang; baris kosong tidak
    with open(P("a8.json"), "w") as fh:
        for r_ in ok3: fh.write(json.dumps(r_) + "\n")
        fh.write("{rusak\n")
    r, o = v4(["--alerts", P("a8.json")] + a3)
    cek("B8 baris JSON rusak -> SKOR TIDAK SAH (alasan json_err)", "SKOR=TIDAK SAH" in o and "alerts.json: json_err=1" in o)
    with open(P("a8b.json"), "w") as fh:
        for r_ in ok3: fh.write(json.dumps(r_) + "\n")
        fh.write("\n")
    r, o = v4(["--alerts", P("a8b.json")] + a3)
    cek("B8 baris kosong di akhir TIDAK menggerbang", "TP_unit       = 10" in o and "SKOR=TIDAK SAH" not in o)
    # B9: sensitivitas pad disaring teknik (v3 tidak)
    al9 = [alert(t0 + 8, 100311, 8, ["T1059.004"]) for _, i, t0, _, _ in w3 if i < 10]
    al9.append(alert(w3[9][3] + 20, 5710, 10, ["T1110.001"]))
    tulis_jsonl(P("a9.json"), al9)
    arg9 = ["--alerts", P("a9.json")] + a3 + ["--include-posthoc", "--pad-end-extra", "30"]
    r3s, o3s = jalan("eval_ronde_v3.py", arg9); r4s, o4s = v4(arg9)
    cek("B9 v3 menghitung alert teknik lain pada sensitivitas (iter 10 ikut; bukti klaim)", "iter_hit=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10] (n=10/10)" in o3s)
    cek("B9 v4 menyaring teknik: iterasi 10 tidak ikut", "[V4]   sensitivitas pad_end=+30s (DISARING teknik T1059.004" in o4s and "iter_hit=[1, 2, 3, 4, 5, 6, 7, 8, 9] (n=9/10)" in o4s)
    # B10: saturasi limiter ditandai
    r, o = v4(["--alerts", P("a4t.json")] + a4 + ["--ruleset", "tuned"])
    cek("B10 F4: anggaran limiter dan SATURASI_LIMITER dicetak (122 vs 120+14)", "anggaran_limiter=120+14=134" in o and "SATURASI_LIMITER" in o)

    # ============ TES PERBAIKAN REVIEW 24 DES (B-24/P-24/K-24) ============
    # K-24-01: parse_ts offset menit 60-99 ditolak
    cek("K-24-01 parse_ts menolak offset menit 60-99 (+08:99 -> None)",
        ev4.parse_ts("2026-12-23T08:00:00.000+08:99") is None
        and ev4.parse_ts("2026-12-23T08:00:00.000+08:59") is not None)
    # B-24-03: --fase salah pada jendela satu fase ditolak keras
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j3.tsv"),
               "--fase", "2", "--jenis", "benign", "--json-out", P("fase_salah.json")])
    jf = json.load(open(P("fase_salah.json")))[0]
    cek("B-24-03 --fase 2 pada jendela fase 3 ditolak keras kode 2, JSON GALAT + gate",
        r == 2 and "[GALAT] FASE_JENDELA_TIDAK_VALID" in o and "TP_unit" not in o
        and jf["status"] == "GALAT" and "x" not in jf and "n" not in jf
        and any("fase" in g for g in jf["gate"]), o[-300:])
    # B-24-03: multi-fase tanpa --fase numerik ditolak keras
    r, o = v4(["--alerts", P("a4t.json"), "--archives", P("ar4.json"), "--jendela", P("jgab.tsv"),
               "--fase", "F1", "--jenis", "t1046", "--teknik", "T1046", "--json-out", P("multi_fase.json")])
    jmf = json.load(open(P("multi_fase.json")))[0]
    cek("B-24-03 multi-fase tanpa filter numerik ditolak kode 2 (JSON GALAT)",
        r == 2 and ">1 fase" in o and "TP_unit" not in o and jmf["status"] == "GALAT", o[-300:])
    # B-24-04: jendela kosong -> GALAT tanpa x/n
    open(P("jkosong.tsv"), "w").write("")
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("jkosong.tsv"),
               "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004", "--json-out", P("jakosong.json")])
    jk = json.load(open(P("jakosong.json")))[0]
    cek("B-24-04 jendela kosong -> kode 2, JSON GALAT tanpa x/n, gate terisi",
        r == 2 and jk["status"] == "GALAT" and "x" not in jk and "n" not in jk
        and any("kosong" in g for g in jk["gate"]), o[-300:])
    # B-24-04: jendela kosong SETELAH filter fase
    open(P("j12.tsv"), "w").write(open(P("j1.tsv")).read() + open(P("j2.tsv")).read())
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j12.tsv"),
               "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004", "--json-out", P("jfilter_kosong.json")])
    jkf = json.load(open(P("jfilter_kosong.json")))[0]
    cek("B-24-04 jendela kosong setelah filter -> GALAT tanpa x/n, gate memuat fase",
        r == 2 and jkf["status"] == "GALAT" and "x" not in jkf and "n" not in jkf
        and any("fase" in g for g in jkf["gate"]), o[-300:])
    # B-24-02 fields JSON lengkap + P-24-03 tanpa --markers tercatat
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j3.tsv"),
               "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004", "--ruleset", "default",
               "--json-out", P("fields.json")])
    jb = json.load(open(P("fields.json")))[0]
    cek("B-24-02 JSON memuat field pembanding (agent_id/name, pad_tele, n_harap, level, fase_arg, markers_*)",
        jb.get("agent_id") == "001" and jb.get("agent_name") == "target-server-01"
        and jb.get("pad_tele") == [0, 0] and jb.get("n_harap") == 10
        and jb.get("level") == jb.get("ambang") == 5 and jb.get("fase") == 3 and jb.get("fase_arg") == 3
        and jb.get("markers_diberikan") is False and jb.get("markers_status") == "TIDAK_DIBERIKAN"
        and jb.get("markers_sha256") is None and jb.get("status") == "DIHITUNG"
        and jb.get("telemetri_terbukti") is True, str(jb)[:500])
    # P-24-01 jendela tidak valid -> JSON GALAT dengan gate kategori jendela_galat
    r, o = v4(aa + ["--jendela", P("jdup.tsv"), "--json-out", P("jerr.json")])
    jerr = json.load(open(P("jerr.json")))[0]
    cek("P-24-01 jendela tidak valid -> JSON GALAT, gate jendela_galat, tanpa x/n",
        r == 2 and jerr["status"] == "GALAT" and any("jendela_galat" in g for g in jerr["gate"])
        and "x" not in jerr and "n" not in jerr)
    # P-24-03 marker SELISIH masuk gate
    with open(P("mselisih.tsv"), "w") as f:
        for fase, i, t0, t1, k in w3:
            f.write(f"{iso(t0 + 10)[:19]}+08:00\t{fase}\t{i}\tSTART\tSES\n"
                    f"{iso(t1 + 10)[:19]}+08:00\t{fase}\t{i}\tEND\tSES\n")
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j3.tsv"),
               "--markers", P("mselisih.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004",
               "--ruleset", "default", "--json-out", P("mselisih.json")])
    jm = json.load(open(P("mselisih.json")))[0]
    cek("P-24-03 marker SELISIH -> SKOR TIDAK SAH, JSON markers_status SELISIH + gate",
        "cek_silang   = SELISIH:" in o and "SKOR=TIDAK SAH" in o and "TP_unit" not in o
        and jm["status"] == "TIDAK_SAH" and jm["markers_status"] == "SELISIH"
        and any("markers SELISIH" in g for g in jm["gate"]))
    # K-24-05 B5b: jendela fase '03' + marker fase '3' -> COCOK; marker fase lain -> TIDAK LENGKAP
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j03.tsv"),
               "--markers", P("m3.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004",
               "--ruleset", "default", "--json-out", P("b5b.json")])
    cek("K-24-05 B5b jendela '03' + marker '3' -> COCOK (fase dinormalkan)",
        r == 0 and "cek_silang   = COCOK" in o
        and json.load(open(P("b5b.json")))[0]["markers_status"] == "COCOK")
    with open(P("mbedafase.tsv"), "w") as f:
        for fase, i, t0, t1, k in w3:
            f.write(f"{iso(t0)[:19]}+08:00\t9\t{i}\tSTART\tSES\n"
                    f"{iso(t1)[:19]}+08:00\t9\t{i}\tEND\tSES\n")
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar3.json"), "--jendela", P("j3.tsv"),
               "--markers", P("mbedafase.tsv"), "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004",
               "--ruleset", "default", "--json-out", P("mbedafase.json")])
    cek("K-24-05 marker fase berbeda -> TIDAK LENGKAP + SKOR TIDAK SAH",
        "cek_silang   = TIDAK LENGKAP" in o and "SKOR=TIDAK SAH" in o
        and json.load(open(P("mbedafase.json")))[0]["markers_status"] == "TIDAK_LENGKAP")
    # P-24-02 B4b: agen non-target timestamp rusak tidak mematikan telemetri target
    ar_nb = ar_n + [{"timestamp": "BUKAN-TIMESTAMP", "agent": {"id": "000"},
                     "decoder": {"name": "x"}, "full_log": "x"}]
    tulis_jsonl(P("ar_nb.json"), ar_nb)
    r, o = v4(["--alerts", P("b2.json"), "--archives", P("ar_nb.json"), "--jendela", P("j3.tsv"),
               "--fase", "3", "--jenis", "t1059", "--teknik", "T1059.004", "--ruleset", "default",
               "--json-out", P("b4b.json")])
    cek("P-24-02 B4b record agen 000 timestamp rusak tidak menaikkan tz_err target (TERBUKTI)",
        "bukti_telemetri=TERBUKTI" in o
        and "tz_err archives (timestamp tanpa zona/tak terbaca, DITOLAK) = 0" in o
        and "tz_err_non_target=1" in o
        and json.load(open(P("b4b.json")))[0]["status"] == "DIHITUNG", o[-400:])
    # P-24-04: baris auditd/EXECVE berisi 'IPT-SCAN-IN IN=' tidak dihitung event firewall
    ar_p4 = ar4 + [{"timestamp": iso(w4[0][2] + 1), "agent": {"id": "001"},
                    "decoder": {"name": "auditd", "parent": "auditd"},
                    "data": {"audit": {"key": "exec_detection"}},
                    "full_log": 'type=EXECVE msg=audit(1:1): a0="grep" a1="IPT-SCAN-IN IN="'}]
    tulis_jsonl(P("ar4_p4.json"), ar_p4)
    r, o = v4(["--alerts", P("a4t.json"), "--archives", P("ar4_p4.json"), "--jendela", P("j4.tsv"),
               "--markers", P("m4.tsv"), "--fase", "4", "--jenis", "t1046", "--teknik", "T1046",
               "--ruleset", "tuned"])
    cek("P-24-04 baris auditd/EXECVE 'IPT-SCAN-IN IN=' tidak dihitung event firewall",
        "iter  1: ipt total=122 unik=122" in o and "iter  1: ipt total=123" not in o, o[-400:])

    # ---------- C1: pembanding ----------
    djson = json.load(open(P("d1_D.json"))) + json.load(open(P("d4_D.json")))
    tjson = json.load(open(P("d1_T.json"))) + json.load(open(P("d4_T.json")))
    for blok in djson + tjson:
        blok["status_beku"] = True  # fixture C1: JSON parser masih draf; pembanding mewajibkan True
    json.dump(djson, open(P("D.json"), "w"))
    json.dump(tjson, open(P("T.json"), "w"))
    rc, oc = jalan("bandingkan_D_T.py", [P("D.json"), P("T.json"), "--pelengkap-makro"])
    cek("C1 pembanding: pasangan T1110 dan T1046 tercetak dengan selisih Newcombe + hash + aturan klaim",
        rc == 0 and "teknik=T1110.001" in oc and "teknik=T1046" in oc and "CI Newcombe" in oc
        and "post-hoc" in oc and "sha256 D =" in oc and "sha256 T =" in oc and "aturan_klaim" in oc,
        oc[-500:])
    cek("C1 pembanding mengevaluasi aturan klaim (T1110 TIDAK-DIPENUHI; T1046 DIPENUHI)",
        "[KLAIM-TIDAK-DIPENUHI]" in oc and "klaim_selisih=DIPENUHI" in oc)

    def mutasi(nama, fn):
        dd = json.loads(json.dumps(djson))
        tt = json.loads(json.dumps(tjson))
        fn(dd, tt)
        json.dump(dd, open(P(nama + "_D.json"), "w"))
        json.dump(tt, open(P(nama + "_T.json"), "w"))
        return jalan("bandingkan_D_T.py", [P(nama + "_D.json"), P(nama + "_T.json")])

    rc2, oc2 = mutasi("g_beku", lambda dd, tt: dd[0].__setitem__("status_beku", False))
    cek("C2 pembanding menolak status_beku != True (kode keluar != 0)",
        rc2 != 0 and "status_beku" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_tele", lambda dd, tt: tt[0].__setitem__("telemetri_terbukti", False))
    cek("C2 pembanding menolak telemetri_terbukti != True",
        rc2 != 0 and "telemetri_terbukti" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_pad", lambda dd, tt: tt[0].__setitem__("pad", [0, 9]))
    cek("C2 pembanding menolak parameter pad berbeda D/T",
        rc2 != 0 and "pad" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_rule", lambda dd, tt: dd[0].__setitem__("ruleset", "tuned"))
    cek("C2 pembanding menolak ruleset D != default",
        rc2 != 0 and "ruleset" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_n", lambda dd, tt: tt[0].__setitem__("n", 9))
    cek("C2 pembanding menolak n D/T tidak sama / != 10",
        rc2 != 0 and "n=" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_dup", lambda dd, tt: dd.append(json.loads(json.dumps(dd[0]))))
    cek("K-24-04 pembanding mendeteksi duplikat kunci blok (kode keluar != 0)",
        rc2 != 0 and "duplikat" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_x", lambda dd, tt: dd[0].pop("x", None))
    cek("B-24-04 pembanding menolak blok DIHITUNG tanpa x/n",
        rc2 != 0 and "x/n" in oc2, oc2[-300:])
    rc2, oc2 = mutasi("g_sah", lambda dd, tt: dd[0].__setitem__("status", "TIDAK_SAH"))
    cek("B-24-01 blok TIDAK_SAH tidak dibandingkan (pesan TIDAK DIBANDINGKAN)",
        "TIDAK DIBANDINGKAN: status D=TIDAK_SAH" in oc2 and "selisih T-D" not in oc2.split("fase=4")[0],
        oc2[-400:])
    # K-24-04: guard n=0 & subkelas tidak sama / n subkelas beda
    cek("K-24-04 guard n=0: newcombe/baris tidak crash",
        bdmod.newcombe(0, 0, 0, 0) is None and "TIDAK DAPAT DIHITUNG" in bdmod.baris("D", 0, 0))
    blok_b = {
        "fase": 2, "fase_arg": 2, "jenis": "benign", "teknik": None, "status": "DIHITUNG",
        "status_beku": True, "telemetri_terbukti": True, "markers_diberikan": True,
        "markers_status": "COCOK", "markers_sha256": "0" * 64, "versi_parser": "x",
        "level": 5, "ambang": 5, "mitre_mode": "strict", "pad": [0, 5], "pad_tele": [0, 0],
        "agent_id": "001", "agent_name": "target-server-01", "n": 10, "n_harap": 10,
        "harap_event": None, "custom_min": 100000, "ruleset": "default", "x": 2,
        "subkelas": {"B_murni": [0, 5], "B_near_miss": [2, 5]},
    }
    blok_t = json.loads(json.dumps(blok_b))
    blok_t["ruleset"] = "tuned"
    blok_t["subkelas"] = {"B_near_miss": [1, 4], "B_extra": [0, 5]}
    json.dump([blok_b], open(P("sub_D.json"), "w"))
    json.dump([blok_t], open(P("sub_T.json"), "w"))
    rc3, oc3 = jalan("bandingkan_D_T.py", [P("sub_D.json"), P("sub_T.json")])
    cek("K-24-04 peringatan subkelas tidak sama dan n subkelas beda",
        rc3 == 0 and "[PERINGATAN] subkelas tidak sama" in oc3 and "n subkelas B_near_miss" in oc3,
        oc3[-400:])
    if GAGAL:
        print(oc if 'oc' in locals() else "")
    print()
    print("DATA SINTETIS — UJI UNIT PARSER | gagal:", GAGAL if GAGAL else "TIDAK ADA", "| direktori:", d)
    return 1 if GAGAL else 0


if __name__ == "__main__":
    sys.exit(main())
