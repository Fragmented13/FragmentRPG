#!/usr/bin/env python3
"""The scenes of check_foes_d20.py written down for the Java twin: rules/results/d20/foes_scenes.jsonl, one scene a line (a check has
several). Each is played once by the model; what it does is recorded step by step: what the check set by hand since the step before, the
call (a round's start, a member's action, a creature's turn), its dice, the log lines it wrote, how every body stands after it (with the
state of its trick and the word on its plate), and whom each member can then reach with a Strike, a Cleave and an Explosion, at what
odds and for how much. The Java test plays the same steps on the same dice and holds all of it to these (rules.foes.FoesScenesTest).
Its last lines are the sentences of every creature at two stages.

  python3 rules/tools/foes_scenes_d20.py            writes the file (Python 3.12 or later)
  python3 rules/tools/foes_scenes_d20.py --check    writes nothing; fails if the file is not what the model plays
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_foes_d20 as C              # noqa: E402

M, F, SK, D = C.M, C.F, C.SK, C.D
OUT = os.path.join(HERE, "..", "results", "d20", "foes_scenes.jsonl")
_Scene = C.Scene                        # the checks' own, before they get one that is told
SCENES, DEPTH, NOW = [], [0], [None]    # every scene played; inside a recorded step nothing else is one; the check being played
REACHES = ("Strike", "Cleave", "Explosion")


def slot(u):
    return None if u is None else u.slot


def number(x):
    """A whole number as one, whatever type it came in; a long one to nine places."""
    if isinstance(x, bool) or (isinstance(x, float) and x == int(x) and abs(x) < 1e15):
        return int(x)
    return round(x, 9) if isinstance(x, float) else x


def shown(u, it):
    """A shown move: its name, at whom; and of a told one its pips, what it had, its turns, is it broken."""
    st = u.omen_state.get(id(it)) if u.omen_state else None
    return [it[0]["name"], slot(it[1])] + ([[st["pips"], st["brace"], st["wind"], int(st["broken"])]] if st else [])


def body(u):
    """How a body stands, in the words both sides use. What is not there is None, 0 or empty."""
    t = u.tk
    what = None if t is None else sorted(t.what) if isinstance(t.what, set) else t.what
    out = dict(
        name=u.name, big=u.big, hp=u.hp, max_hp=u.max_hp, mana=u.mana, flow=u.flow, power=u.power, magic=u.magic, armour=u.armour, ward=u.wardn,
        burn_t=u.burn_t, burn_d=u.burn_d, burn_by=u.burn_by, chill=u.chill, buffet=u.buffet, buffet_by=u.buffet_by, stag=u.stag, steady=u.steady,
        skip=u.skip, cower=u.cower, taunt=u.taunt, guard=u.guard, aura=u.aura, enrage=u.enrage, sigc=u.sigc, gone=u.gone, order=u.order, rank=u.rank, at=u.at,
        intents=[shown(u, it) for it in u.intents], trick=u.trk, n=t.n if t else 0, on=t.on if t else 0, who=slot(t.who) if t else None,
        left=t.left if t else 0, what=what, fed=t.fed if t else 0, tied=slot(F.tied(u)) if u.side == 0 else None, pulled=u.pulled, lit=u.lit, called=u.called, left_us=u.left_us,
        word=F.word(u) if u.side == 1 else None, worn=sorted(u.worn), weak=sorted(u.weak), resist=sorted(u.resist),
        aimed=slot(u.aimed), hpx=u.hpx if u.hpx != 1.0 else 0)
    return {k: number(v) if isinstance(v, (float, bool)) else v for k, v in out.items()}


class Told(_Scene):
    """A scene that writes down what it is told."""
    def __init__(self, heroes, foes, potions=0, growth=0, *dice):
        self.steps, self.was, self.heard, self.had, self.pots = [], None, 0, {}, potions
        self.doc = dict(check=NOW[0], heroes=heroes.split(), foes=[w.strip() for w in foes.split(",")], potions=potions, growth=growth, steps=self.steps)
        _Scene.__init__(self, heroes, foes, potions, growth, *dice)
        SCENES.append(self)

    def snap(self):
        return [body(u) for u in self.p + self.e]

    def sees(self):
        """Whom each member can reach, at what odds (crit, hit, graze, miss) and for how much: what is new since the step before."""
        out = {}
        for u in self.p:
            if u.hp <= 0:
                continue
            live = [e for e in self.e if e.hp > 0]
            if not live:
                continue
            for name in REACHES:
                s = M.G.full(SK[name]) if D["GROWTH"] else SK[name]
                sets = M.areas(u, s, self.e) if s["target"] == "all" else [M.cands(u, s, self.e)]
                out["%d %s" % (u.slot, name)] = [[x.slot for x in g] for g in sets]
                for x in {id(x): x for g in sets for x in g}.values():
                    out["%d %s %d" % (u.slot, name, x.slot)] = [number(float(v)) for v in M.odds(u, x, s)[1][:4]] + [number(float(M.damage(u, x, s)))]
        new = {k: v for k, v in out.items() if self.had.get(k) != v}
        self.had = out
        return new

    def step(self, what, call, **words):
        """One recorded step: call() plays it."""
        if DEPTH[0]:
            return call()
        now, hand = self.snap(), []
        if self.was is None:                    # the scene begins
            self.doc["start"] = [{k: v for k, v in b.items() if v not in (0, None, [], "")} for b in now]
            self.doc["ring"] = self.shared()
            self.doc["stage"] = [self.e[0].made[0][k] for k in ("stage", "act", "pos", "kind", "level")]
        else:
            for i, (a, b) in enumerate(zip(self.was, now)):
                hand += [[i, k, b[k]] for k in b if a[k] != b[k]]
        rules = {k: v for k, v in D.items() if v != BASE_D[k] and k != "GROWTH"}
        self.doing = dict(do=what, **words)
        DEPTH[0] += 1
        try:
            got = call()
        finally:
            DEPTH[0] -= 1
        d = self.doing
        if hand:
            d["set"] = hand
        if self.state["potions"] != self.pots and what == "potions":
            d["potions"] = self.state["potions"]
        if rules:
            d["rules"] = rules
        d["log"], self.heard = self.log[self.heard:], len(self.log)
        after = self.snap()
        d["after"] = [[i, k, b[k]] for i, (a, b) in enumerate(zip(now, after)) for k in b if a[k] != b[k]]
        for i in range(len(now), len(after)):   # who joined
            d.setdefault("joined", []).append({k: v for k, v in after[i].items() if v not in (0, None, [], "")})
        d["ring"], d["sees"] = self.shared(), self.sees()
        self.was, self.pots = after, self.state["potions"]
        self.steps.append(d)
        return got

    def shared(self):
        """What the fight has in common: who fell in order, who moved last, who freed the giant, the potions."""
        r = self.ring
        return [[f.slot for f in r.fallen], slot(r.mover), slot(r.giant), self.state["potions"]]

    def round(self, *dice):
        return self.step("round", lambda: _Scene.round(self, *dice), dice=list(dice))

    def does(self, i, name, tgt=None, *dice, starts=False, ends=True):
        at = None if tgt is None else [len(self.p) + t for t in (tgt if isinstance(tgt, list) else [tgt])]
        return self.step("does", lambda: _Scene.does(self, i, name, tgt, *dice, starts=starts, ends=ends), who=i, move=name, at=at, starts=int(starts),
                         ends=int(ends), dice=list(dice))

    def acts(self, i, *dice):
        return self.step("acts", lambda: _Scene.acts(self, i, *dice), who=len(self.p) + i, dice=list(dice))


def wrap(module, name, scene, words):
    """A function of the rules the checks call themselves is a step of its scene; inside a step it is what it is."""
    fn = getattr(module, name)

    def call(*a, **k):
        s = scene(*a) if not DEPTH[0] else None
        if s is None:
            return fn(*a, **k)
        return s.step(name, lambda: fn(*a, **k), **words(*a))
    setattr(module, name, call)


def scene_of(u):
    return next((s for s in reversed(SCENES) if s.ring is u.ring), None)


wrap(F, "turn_starts", scene_of, lambda u: dict(who=u.slot))
wrap(F, "turn_ends", scene_of, lambda u: dict(who=u.slot))
wrap(F, "join", lambda ring, name, like: next((s for s in reversed(SCENES) if s.ring is ring), None), lambda ring, name, like: dict(who=like.slot, move=name))
wrap(M.G, "put", lambda u, t, rank, f, src: scene_of(u), lambda u, t, rank, f, src: dict(who=t.slot, by=u.slot, rank=rank, src=src))
C.Scene = Told                          # (a check asks for "Scene" by name)
BASE_D = {}


def texts():
    """The sentences of every creature, as a player reads them at the first stage and the last."""
    M.setting("SET", M.BEFORE)
    out = []
    for st in (M.plan()[0], M.plan()[26]):
        for name in F.T:
            u = M.foe(name, st, 1.0, D["BOSS"] if name in ("Trork Chieftain", "Feastmaster", "Void Guardian") else None)
            out.append(dict(texts=name, stage=[st[k] for k in ("stage", "act", "pos", "kind", "level")], max_hp=u.max_hp, power=number(u.power), magic=number(u.magic),
                            armour=u.armour, ward=u.wardn, rank=u.rank, speed=u.speedn, enrage=u.enrage, text=F.says(u), more=F.says(u, "more")))
            if "spread" in F.T[name]:
                D["AIM_SPREAD"] = 1
                out[-1]["spread"] = F.says(u)
                D["AIM_SPREAD"] = 0
            if "then" in F.T[name]:
                if u.trk == "kneel":
                    u.tk.n = 2
                else:
                    u.tk.on = True
                out[-1]["then"] = F.says(u)
    return out


STOPPED = []        # checks whose own numbers no longer hold (check_foes_d20.py fails on them): their scenes are kept up to there


def play():
    """Every check's scenes, as they were played."""
    was = dict(D)
    C.CLEAN()
    BASE_D.clear()
    BASE_D.update(D)
    BASE_D["GROWTH"] = 0
    try:
        for name, fn in C.CHECKS:
            NOW[0] = name
            try:
                fn()
            except Exception as e:      # what the scene did until then is the model's all the same
                STOPPED.append("%s: %s" % (name, e))
            D["GROWTH"] = 0
        last = texts()
    finally:
        D.clear()
        D.update(was)
        M._CH.clear()
    out = []
    for s in SCENES:
        s.doc["tally"] = dict(sorted(s.res.get("fo", {}).items()))
        out.append(json.dumps(s.doc, ensure_ascii=False, separators=(",", ":")))
    return out + [json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in last]


if __name__ == "__main__":
    lines = play()
    text = "\n".join(lines) + "\n"
    if STOPPED:
        print("%d checks stopped on a number of their own, their scenes end there:\n  %s" % (len(STOPPED), "\n  ".join(STOPPED)))
    if "--check" in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("foes_scenes.jsonl: %s" % ("as the model plays them" if same else "NOT what the model plays: run this without --check"))
        sys.exit(not same)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("foes_scenes.jsonl: %d scenes of %d checks, %d steps, %d KB" % (len(SCENES), len({s.doc["check"] for s in SCENES}), sum(len(s.steps) for s in SCENES), len(text) // 1024))
