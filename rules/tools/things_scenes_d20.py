#!/usr/bin/env python3
"""The scenes of check_things_d20.py written down for the Java twin, as growth_scenes_d20.py does it for growth's: rules/results/d20/things_scenes.jsonl,
one scene a line, step by step, with the dice, the log's lines and how every body stands after each (dev.fragment.rpg.rules.growth.ThingsScenesTest).

  python3 rules/tools/things_scenes_d20.py            writes the file (Python 3.12 or later)
  python3 rules/tools/things_scenes_d20.py --check    writes nothing; fails if the file is not what the model plays
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growth_scenes_d20 as S           # noqa: E402
import check_things_d20 as CT           # noqa: E402

M, G, T = S.M, S.G, S.M.T
OUT = os.path.join(HERE, "..", "results", "d20", "things_scenes.jsonl")


def step(where, name, scene, words):
    """A function of the model that the checks call themselves is a step of its scene; inside a step it is what it is."""
    fn = getattr(where, name)

    def call(*a, **k):
        s = scene(*a)
        if S.DEPTH[0] or s is None:
            return fn(*a, **k)
        return s.step(name, lambda: fn(*a, **k), **words(*a))
    setattr(where, name, call)


step(T, "starts", S.told, lambda f: {})
step(T, "rounds", S.told, lambda f: {})
step(T, "rushes", lambda u, r, f: S.told(f), lambda u, r, f: dict(who=u.slot, round=r))
step(T, "rests", lambda u, r, f: S.told(f), lambda u, r, f: dict(who=u.slot, round=r))
step(T, "sip", lambda u, f: S.told(f), lambda u, f: dict(who=u.slot))
step(G, "free_blow", lambda f, *a: S.told(f), lambda f, p, src, share=1.0, t=None, *a: dict(who=p.slot, src=src, share=share, at=S.slot(t)))

_use = T.use


def use(u, name, at, f):
    """A bottle: which, off which belt, at the rank it is thrown at or the fallen it is for."""
    s = S.told(f)
    if S.DEPTH[0] or s is None:
        return _use(u, name, at, f)
    had = list(f.state["belt"])

    def play():
        _use(u, name, at, f)
        s.doing["belt"] = [had, list(f.state["belt"])]
    return s.step("use", play, who=u.slot, bottle=name, **({"rank": at} if isinstance(at, str) else {"at": S.slot(at)} if at is not None else {}))


T.use = use

if __name__ == "__main__":
    lines = S.play(CT.CHECKS, THINGS=1)
    text = "\n".join(lines) + "\n"
    if "--check" in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("things_scenes.jsonl: %s" % ("as the model plays them" if same else "NOT what the model plays: run this without --check"))
        sys.exit(not same)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("things_scenes.jsonl: %d scenes of %d checks, %d steps" % (len(lines), len(CT.CHECKS), sum(len(s.steps) for s in S.SCENES)))
