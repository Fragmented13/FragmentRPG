#!/usr/bin/env python3
"""The scenes of check_points_d20.py written down for the Java twin, as growth_scenes_d20.py writes growth's: rules/results/d20/points_scenes.jsonl,
a scene a line, step by step (dev.fragment.rpg.rules.points.PointsScenesTest plays them again).

  python3 rules/tools/points_scenes_d20.py            writes the file
  python3 rules/tools/points_scenes_d20.py --check    writes nothing; fails if the file is not what the model plays
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growth_scenes_d20 as S           # noqa: E402  (it gives the checks a scene that is told)
import check_points_d20 as Q            # noqa: E402

M, G, P, C = S.M, S.G, S.M.P, S.C
OUT = os.path.join(HERE, "..", "results", "d20", "points_scenes.jsonl")
_body = S.body


def body(u):
    """How a body stands, with what the points count on it."""
    return dict(_body(u), arm=u.arm, mail=u.mail, streak=u.gn.get("streak", 0), spells=u.gn.get("spells", 0), last_spell=u.gn.get("last spell"))


def step(name, fn, words):
    """A function of points.py the checks call themselves is a step of the scene in hand."""
    def call(*a, **k):
        s = S.told(a[1] if name == "guards" else a[0].f if name == "more_actions" else a[0][0].f)
        return fn(*a, **k) if S.DEPTH[0] or s is None else s.step("points " + name, lambda: fn(*a, **k), **words(*a))
    setattr(P, name, call)


step("guards", P.guards, lambda u, f: dict(who=u.slot))
step("more_actions", P.more_actions, lambda u, rnd, first: dict(who=u.slot, round=rnd, first=int(first)))
step("after_fight", P.after_fight, lambda party: {})
_again = Q.again
Q.again = lambda s, i, e: s.step("points again", lambda: _again(s, i, e), who=i, at=len(s.p) + e)


def play():
    was, checks = dict(M.D), S.C.CHECKS
    S.body = body
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    M.setting("POINTS", "1")
    S.BASE_D.clear()
    S.BASE_D.update(M.D)
    S.SCENES.clear()
    S.C.CHECKS = Q.CHECKS
    try:
        for fn in Q.CHECKS:
            S.NOW[0] = fn.__name__
            fn()
    finally:
        S.C.CHECKS, S.body = checks, _body
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()
    if C.FAILED:
        raise SystemExit("the model's own checks fail: " + "; ".join(C.FAILED[:5]))
    out = []
    for s in S.SCENES:
        s.doc["tally"] = dict(sorted(s.res.get("g", {}).items()))
        s.doc["result"] = dict(flips=s.res["flips"], **{k: s.res["re"][k] for k in ("side", "step", "payback", "afterglow", "vigil")})
        out.append(json.dumps(s.doc, ensure_ascii=False, separators=(",", ":")))
    return out


if __name__ == "__main__":
    lines = play()
    text = "\n".join(lines) + "\n"
    if "--check" in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("points_scenes.jsonl: %s" % ("as the model plays them" if same else "NOT what the model plays: run this without --check"))
        sys.exit(not same)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("points_scenes.jsonl: %d scenes, %d steps" % (len(lines), sum(len(s.steps) for s in S.SCENES)))
