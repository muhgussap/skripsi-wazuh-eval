import json
from collections import Counter
from datetime import datetime

JENDELA = [
    ("B3B_SSH4_DEFAULT", 1, 1798724814, 1798724821),
    ("B3B_SSH4_DEFAULT", 2, 1798725071, 1798725077),
    ("B3B_SSH4_DEFAULT", 3, 1798725327, 1798725334),
    ("B3B_SSH4_DEFAULT", 4, 1798725584, 1798725591),
    ("B3B_SSH4_DEFAULT", 5, 1798725841, 1798725847),
]

T_MIN = 1798724810
T_MAX = 1798725860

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
            arch.append((ts, d.get("full_log", "")))

print("=== B3B_SSH4_DEFAULT (agent=001, pad_end=5, pad_tele_end=0) ===")
hit_ge5 = 0
for u, it, t0, t1 in JENDELA:
    a_win = [a for a in alerts if t0 <= a[0] <= t1 + 5]
    ge5 = Counter(f"{a[2]}/L{a[1]}" for a in a_win if a[1] >= 5)
    lt5 = Counter(f"{a[2]}/L{a[1]}" for a in a_win if a[1] < 5)
    if ge5:
        hit_ge5 += 1
    t_cnt = sum(1 for ts, fl in arch if t0 <= ts <= t1 and "Failed password for" in fl)
    t_pad = sum(1 for ts, fl in arch if t1 < ts <= t1 + 5 and "Failed password for" in fl)
    print(f"  iter {it}: ssh_fail_tele={t_cnt}(+pad:{t_pad}) | alert>=5={dict(ge5)} | sub_ambang<5={dict(lt5)}")
print(f"  RINGKASAN B3B_SSH4_DEFAULT: iterasi_dengan_alert>=5 = {hit_ge5}/5")
