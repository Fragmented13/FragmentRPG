"""Prints pace.py's JSON lines as a compact table."""
import json, sys
print("%-12s %-5s | normal: rnd  min win left rep plain lock | mini: rnd win | boss: rnd  min  p90 win rep plain lock mkinds | run: act1 act2 full  min" % ("set", "party"))
for line in sys.stdin:
    r = json.loads(line)
    for kind in ("coop", "solo"):
        f, u = r["fights"], r["runs"]
        n, m, b = f[kind + " normal"], f[kind + " mini"], f[kind + " boss"]
        print("%-12s %-5s |        %4.1f %4.1f %3.0f %4d %3d %5d %4d |      %4.1f %3.0f |      %4.1f %4.1f %4.1f %3.0f %3d %5d %4d %6.1f |      %4.0f %4.0f %4.0f %4.0f" % (
            r["name"], kind, n["rounds"], n["min"], n["win"], n["left"], n["repeat"], n["plain"], n["locked"],
            m["rounds"], m["win"], b["rounds"], b["min"], b["p90"], b["win"], b["repeat"], b["plain"], b["locked"], b["mage_kinds"],
            u[kind]["act1"], u[kind]["act2"], u[kind]["full"], u[kind]["min_full"]))
