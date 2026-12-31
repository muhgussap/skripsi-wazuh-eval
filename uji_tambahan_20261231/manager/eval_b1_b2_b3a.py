import json
from collections import Counter
from datetime import datetime

JENDELA = [
    ("B1_SHELL", 1, 1798716452, 1798716455),
    ("B1_SHELL", 2, 1798716705, 1798716708),
    ("B1_SHELL", 3, 1798716958, 1798716961),
    ("B1_SHELL", 4, 1798717211, 1798717214),
    ("B1_SHELL", 5, 1798717465, 1798717468),
    ("B2_PORT", 1, 1798717684, 1798717687),
    ("B2_PORT", 2, 1798717937, 1798717940),
    ("B2_PORT", 3, 1798718190, 1798718193),
    ("B2_PORT", 4, 1798718443, 1798718446),
    ("B2_PORT", 5, 1798718696, 1798718699),
    ("B3A_SSH4_TUNED", 1, 1798719303, 1798719310),
    ("B3A_SSH4_TUNED", 2, 1798719560, 1798719567),
    ("B3A_SSH4_TUNED", 3, 1798719817, 1798719823),
    ("B3A_SSH4_TUNED", 4, 1798720073, 1798720080),
    ("B3A_SSH4_TUNED", 5, 1798720330, 1798720337),
]

T_MIN = 1798716450
T_MAX = 1798720350

def parse_ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%f%z").timestamp()

alerts = []
with open("/var/ossec/logs/alerts/alerts.json", encoding="utf-8", errors="ignore") as f:
    for line in f:
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("agent", {}).get("id") != "001":
            continue
        ts = parse_ts(d["timestamp"])
        if T_MIN <= ts <= T_MAX:
            r = d.get("rule", {})
            alerts.append((ts, int(r.get("level", 0)), str(r.get("id", "")), r.get("mitre", {}).get("id", [])))

arch = []
with open("/var/ossec/logs/archives/archives.json", encoding="utf-8", errors="ignore") as f:
    for line in f:
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("agent", {}).get("id") != "001":
            continue
        ts = parse_ts(d["timestamp"])
        if T_MIN <= ts <= T_MAX:
            fl = d.get("full_log", "")
            arch.append((ts, fl))

for grup in ("B1_SHELL", "B2_PORT", "B3A_SSH4_TUNED"):
    print(f"\n=== {grup} (agent=001, pad_end=5, pad_tele_end=0) ===")
    hit_ge5 = 0
    for u, it, t0, t1 in [x for x in JENDELA if x[0] == grup]:
        a_win = [a for a in alerts if t0 <= a[0] <= t1 + 5]
        ge5 = Counter(f"{a[2]}/L{a[1]}" for a in a_win if a[1] >= 5)
        lt5 = Counter(f"{a[2]}/L{a[1]}" for a in a_win if a[1] < 5)
        if ge5:
            hit_ge5 += 1
        if grup == "B1_SHELL":
            t_cnt = sum(1 for ts, fl in arch if t0 <= ts <= t1 and "exec_detection" in fl)
            t_lbl = f"exec_detection={t_cnt}"
        elif grup == "B2_PORT":
            t_cnt = sum(1 for ts, fl in arch if t0 <= ts <= t1 and "IPT-SCAN-IN IN=" in fl)
            t_pad = sum(1 for ts, fl in arch if t1 < ts <= t1 + 5 and "IPT-SCAN-IN IN=" in fl)
            t_lbl = f"ipt_tele={t_cnt}(+pad:{t_pad})"
        else:
            t_cnt = sum(1 for ts, fl in arch if t0 <= ts <= t1 and "Failed password for" in fl)
            t_pad = sum(1 for ts, fl in arch if t1 < ts <= t1 + 5 and "Failed password for" in fl)
            t_lbl = f"ssh_fail_tele={t_cnt}(+pad:{t_pad})"
        print(f"  iter {it}: {t_lbl} | alert>=5={dict(ge5)} | sub_ambang<5={dict(lt5)}")
    print(f"  RINGKASAN {grup}: iterasi_dengan_alert>=5 = {hit_ge5}/5")
