#!/usr/bin/env python3
"""The scenes of check_growth_d20.py written down for the Java twin: rules/results/d20/growth_scenes.jsonl, one scene a line
(a check has several). Each is played once by the model; what it does to a fight is recorded step by step: what the check set by
hand since the step before, the call (a move, an enemy's move, a turn's start ...), its dice, the log lines it wrote, and how
every body stands after it. The Java test plays the same steps on the same dice and holds the lines and the bodies to these
(dev.fragment.rpg.rules.growth.GrowthScenesTest).

  python3 rules/tools/growth_scenes_d20.py            writes the file (Python 3.12 or later)
  python3 rules/tools/growth_scenes_d20.py --check    writes nothing; fails if the file is not what the model plays
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_growth_d20 as C            # noqa: E402

M, G, SK = C.M, C.G, C.SK
OUT = os.path.join(HERE, "..", "results", "d20", "growth_scenes.jsonl")
_Scene = C.Scene                       # the checks' own, before they get one that is told
PLAIN = {k: dict(v) for k, v in SK.items()}     # the skills as they are, to see what a check changes of one
SCENES = []                             # every scene played, in order
DEPTH = [0]                             # inside a recorded step nothing else is one
NOW = [None]                            # the check being played


def slot(u):
    return None if u is None else u.slot


def number(x):
    """A whole number as one, whatever type it came in."""
    return int(x) if isinstance(x, bool) or (isinstance(x, float) and x == int(x) and abs(x) < 1e15) else x


def shown(u, it):
    """A shown move: its name, at whom; and of a told one its pips, what it had, its turns, is it broken."""
    st = u.omen_state.get(id(it)) if u.omen_state else None
    return [it[0]["name"], slot(it[1])] + ([[st["pips"], st["brace"], st["wind"], int(st["broken"])]] if st else [])


def body(u):
    """How a body stands, in the words both sides use."""
    g = u.gn
    q = g.get("ringed")
    out = dict(
        hp=u.hp, max_hp=u.max_hp, mana=u.mana, power=u.power, magic=u.magic, armour=u.armour, ward=u.wardn,
        shield=u.shield, shield_t=u.shield_t, burn_t=u.burn_t, burn_d=u.burn_d, burn_by=u.burn_by, chill=u.chill,
        chill_by=u.chill_by, buffet=u.buffet, buffet_by=u.buffet_by, stag=u.stag, stag_by=u.stag_by, dazzle=u.dazzle, steady=u.steady,
        skip=u.skip, cower=u.cower, topcut=u.topcut, taunt=u.taunt, guard=u.guard, flips=u.flips, flips_max=u.flips_max, sides=u.sides,
        fate=u.fate, sigc=u.sigc, at=u.at, goad_by=slot(u.goad_by), goad_n=u.goad_n, quarry=u.quarry, quarry_by=u.quarry_by,
        d4_owed=u.d4_owed, anthem=u.anthem, killdraw=u.killdraw, uses=u.cp_uses, uses_max=u.cp_max, order=u.order, numb=u.numb,
        undead=bool(u.t.get("undead")) if not hasattr(u, "undead") else bool(u.undead), gold=list(u.gold),
        plates=g.get("plates", 0), bared=g.get("bared", 0), stones=g.get("stones", 0), arrows=g.get("arrows", 0), flames=g.get("flames", 1),
        number=g.get("number", 0), scars=sorted(g.get("scars", ())), mark=g.get("mark"), free=bool(g.get("next free")),
        rings=g.get("rings", 0), ringed=slot(q), owed=list(g.get("owed", ())), beat=g.get("beat", 0), struck=g.get("struck", 0),
        felled=g.get("felled", 0), clung=g.get("clung", 0), loot=g["loot"]["name"] if g.get("loot") else None,
        worn={k: [w["turns"], number(w.get("x", 0)), w.get("n", 0), w["src"]] for k, w in u.worn.items()},
        aegis=None if u.aegis is None else [u.aegis["src"], number(u.aegis["took"]), number(u.aegis["full"])],
        things=[[t.kind, t.turns, t.n, number(t.x), number(t.amt), t.src, slot(t.body), slot(t.other), t.rank] for t in u.things],
        intents=[shown(u, it) for it in u.intents], trophy=u.grown.get("trophy") if u.grown else None)
    if M.D["THINGS"]:                     # (things_scenes_d20.py) what a thing counts on whoever wears it
        out.update(sparks=g.get("sparks", 0), empty=bool(g.get("empty")), candle=g.get("candle"), first=bool(g.get("first")),
                   bell=[number(x) for x in g.get("bell") or ()], bell_n=g.get("bell n", 0), max_mana=0 if u.side else u.max_mana)
    return {k: number(v) if isinstance(v, (float, bool)) else v for k, v in out.items()}


class Told(_Scene):
    """A scene that writes down what it is told."""
    def __init__(self, heroes, foes, grow="", dice=(), vigil=True):
        DEPTH[0] += 1
        try:
            _Scene.__init__(self, heroes, foes, grow, dice, vigil)
        finally:
            DEPTH[0] -= 1
        self.f.told = self
        self.steps, self.was, self.said = [], None, 0
        self.doc = dict(check=NOW[0], heroes=[u.name for u in self.p], foes=foes, vigil=vigil, plain={
            str(u.slot): dict(forms=dict(u.grown["forms"]), cards=dict(u.grown["cards"]), trophy=u.grown["trophy"],
                              **{k: u.grown[k] for k in M.T.WORN if M.D["THINGS"] and u.grown.get(k)}) for u in self.p if u.hero},
            steps=self.steps)
        if M.D["THINGS"]:
            self.doc["things"] = 1
        self.was = self.snap()
        self.doc["start"] = [{k: v for k, v in b.items() if v not in (0, None, [], {})} for b in self.was]       # (what is not there: 0, nobody or nothing)
        SCENES.append(self)

    def snap(self):
        return [body(u) for u in self.p + self.e]

    def dice(self, *d):
        self.laid = list(d)
        return _Scene.dice(self, *d)

    def step(self, what, call, **words):
        """One recorded step: call() plays it."""
        if DEPTH[0]:
            return call()
        now, hand = self.snap(), []
        for i, (a, b) in enumerate(zip(self.was, now)):
            hand += [[i, k, b[k]] for k in b if a[k] != b[k]]
        rules = {k: v for k, v in M.D.items() if v != BASE_D[k]}
        self.doing, self.orders, laid = dict(do=what, **words), [], list(self.rng.q)
        DEPTH[0] += 1
        try:
            got = call()
        finally:
            DEPTH[0] -= 1
        d = self.doing
        d["dice"] = laid if what not in ("cast", "foe", "turn") else self.laid
        d["left"] = len(self.rng.q)
        if hand:
            d["set"] = hand
        if rules:
            d["rules"] = rules
        if self.orders:
            d["orders"] = self.orders
        d["log"], self.said = self.log[self.said:], len(self.log)
        after = self.snap()
        d["after"] = [[i, k, b[k]] for i, (a, b) in enumerate(zip(now, after)) for k in b if a[k] != b[k]]
        self.was = after
        if isinstance(got, (bool, int)):
            d["got"] = int(got)
        self.steps.append(d)
        return got

    def cast(self, i, name, tgt=None, *dice, used=True):
        at = tgt                        # whom the scene's words mean: a slot, slots, or nobody
        if isinstance(tgt, int):
            at = self.e[tgt]
        elif isinstance(tgt, str) and tgt.startswith("p"):
            at = self.p[int(tgt[1:])]
        elif tgt in ("all", "front", "back") or (tgt is None and self.move(self.p[i], name)["kind"] == "attack"):
            at = [e for e in self.e if e.hp > 0 and (tgt in (None, "all") or G.standing(e) == tgt)]
        return self.step("cast", lambda: _Scene.cast(self, i, name, tgt, *dice, used=used), who=i, move=name, at=aimed(at), used=used)

    def foe(self, i, name="Bite", tgt=0, *dice):
        changed = {k: v for k, v in SK[name].items() if v != PLAIN[name].get(k)}
        return self.step("foe", lambda: _Scene.foe(self, i, name, tgt, *dice), who=len(self.p) + i, move=name, at=tgt, **(
            {"changed": changed} if changed else {}))

    def turn(self, u, *dice):
        return self.step("turn", lambda: _Scene.turn(self, u, *dice), who=int(u[1:]) if isinstance(u, str) else len(self.p) + u)

    def ends(self, i):
        return self.step("ends", lambda: _Scene.ends(self, i), who=i)

    def round(self):
        return self.step("round", lambda: _Scene.round(self))


def aimed(tgt):
    return [slot(t) for t in tgt] if isinstance(tgt, list) else slot(tgt)


def wrap(name, scene, words, do=None):
    """A function of growth.py the checks call themselves is a step of its scene; inside a step it is what it is."""
    fn = getattr(G, name)

    def call(*a, **k):
        s = scene(*a)
        if DEPTH[0] or s is None:
            return fn(*a, **k)
        return s.step(do or name, lambda: fn(*a, **k), **words(*a))
    setattr(G, name, call)


def told(f):
    return getattr(f, "told", None)


wrap("fight_starts", told, lambda f: {})
wrap("opens", told, lambda f: {})
wrap("daybreak", lambda u, t, f: told(f), lambda u, t, f: dict(who=u.slot, at=aimed(t)))
wrap("powered", lambda u, f: told(f), lambda u, f: dict(who=u.slot))
wrap("event", lambda u, when, b, f, only=None: told(f), lambda u, when, b, f, only=None: dict(who=u.slot, when=when))
wrap("fallen", lambda t, by, f, b=None: told(f), lambda t, by, f, b=None: dict(who=t.slot))
wrap("late", lambda u: told(u.f), lambda u: dict(who=u.slot))
wrap("more_actions", lambda u, felled: told(u.f), lambda u, felled: dict(who=u.slot, felled=felled))
wrap("regrow", lambda u: told(u.f) if u.f is not None else None, lambda u: dict(who=u.slot, grown=u.grown))

_quick = G.quick


def quick(u, party, foes, state, used, f):
    """The quick action the simulated player takes: what it was and at whom, for a twin that is told."""
    s = told(f)
    if s is None:
        return _quick(u, party, foes, state, used, f)
    had, power, got = dict(f.res.get("g", {})), f.res["power"]["Daybreak"], []
    names = ("cast", "play_support", "daybreak", "restore", "roll")
    own = {n: getattr(G, n) for n in names}

    def spy(n):
        def call(*a, **k):
            got.append((n, a))
            return own[n](*a, **k)
        return call

    def play():
        for n in names:
            setattr(G, n, spy(n))
        try:
            return _quick(u, party, foes, state, used, f)
        finally:
            for n in names:
                setattr(G, n, own[n])

    def which():
        now = f.res.get("g", {})
        new = [k for k in now if now[k] != had.get(k, 0)]
        first = got[0] if got else None
        if "loot used" in new:
            return dict(what="loot", at=aimed(first[1][2]))
        if f.res["power"]["Daybreak"] > power:
            return dict(what="Daybreak", at=None)
        if "potion thrown" in new:
            return dict(what="Potion", at=slot(first[1][1]) if first[0] == "restore" else slot(first[1][2][0]))
        q = [k for k in new if k.startswith("quick:")]
        return dict(what=first[1][1]["name"], at=aimed(first[1][2])) if q else None
    if DEPTH[0]:
        out = play()
        w = which()
        if w is not None:
            s.orders.append(dict(quick=w))
        return out

    def step():
        out = play()
        s.doing["quick"], s.doing["potions"] = which(), [had_potions, state["potions"]]
        return out
    had_potions = state["potions"]
    return s.step("quick", step, who=u.slot, used=used)


G.quick = quick
_choose = M.choose_action


def choose(u, party, foes, state, worth_only=False):
    got = _choose(u, party, foes, state, worth_only)
    s = told(u.f) if u.f is not None else None
    if s is not None and DEPTH[0] and not worth_only:
        v, _, kind, skl, tgt = got
        s.orders.append(dict(kind=kind, move=skl["name"] if skl else None, at=aimed(tgt)))
    return got


M.choose_action = choose
C.Scene = Told                          # (a check asks for "Scene" by name)
BASE_D = {}


def play(checks=C.CHECKS, **rules):
    """Every check's scenes, as they were played (rules: numbers beside growth's own)."""
    was = dict(M.D)
    M.setting("SET", M.BEFORE)
    M.setting("GROWTH", "2")
    for k, v in rules.items():
        M.setting(k, str(v))
    del SCENES[:]
    BASE_D.clear()
    BASE_D.update(M.D)
    try:
        for fn in checks:
            NOW[0] = fn.__name__
            fn()
    finally:
        M.D.clear()
        M.D.update(was)
        M._CH.clear()
        G.forget()
    if C.FAILED:
        raise SystemExit("the model's own checks fail: " + "; ".join(C.FAILED[:5]))
    out = []
    for s in SCENES:
        if any(e.name != "Trork Warrior" for e in s.e):     # a check that gives a body another name is the model's alone
            continue
        s.doc["tally"] = dict(sorted(s.res.get("g", {}).items()))
        s.doc["result"] = dict(flips=s.res["flips"], **{k: s.res["re"][k] for k in ("side", "step", "payback", "afterglow", "vigil")})
        out.append(json.dumps(s.doc, ensure_ascii=False, separators=(",", ":")))
    return out


if __name__ == "__main__":
    lines = play()
    text = "\n".join(lines) + "\n"
    if "--check" in sys.argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("growth_scenes.jsonl: %s" % ("as the model plays them" if same else "NOT what the model plays: run this without --check"))
        sys.exit(not same)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("growth_scenes.jsonl: %d scenes of %d checks, %d steps" % (len(lines), len(C.CHECKS), sum(len(s.steps) for s in SCENES)))
