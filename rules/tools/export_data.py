"""Writes the plugin's default data files from the reference model, so the Java rules read the model's own numbers:
rules.json (every constant of K that v0.3 uses, and the numbers the model keeps in its code), skills.json,
classes.json (heroes and allies) and creatures.json (enemies).

    python3 rules/tools/export_data.py        from the repository's root; run it again whenever rules_v0.py changes

A field left out of a skill takes the default S() gives it in the model."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules_v0 as R

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "main", "resources", "rpg")
# left out with the v0, v0.1 and v0.2 presets: switches and numbers only those versions read
LEGACY = {"RHYTHM", "CAMP_EVERY", "BREATHER", "MIN_BREATHER", "POTION_EVERY", "SMART", "FOCUS", "FOCUS_FLOW", "SIG_FOCUS",
          "POTION_QUICK"}
# numbers the model has in its code and not in K, under the line of rules_v0.py that holds each
IN_CODE = dict(
    EVENT_AFTER=list(R.EVENT_AFTER),
    ACTS=3, ACT_STAGES=9, MINI_AT=5, BOSS_AT=9,     # plan(): 27 stages, pos 5 and pos 9
    ACT_LEVELS=5, LEVEL_EVERY=2,                    # plan(): 5 * (act - 1) + 1 + (pos - 1) // 2
    NORMAL_COUNT=[3, 4, 4], ESCORTS=2,              # encounter(): 3 if act == 1 else 4; two beside a mini-boss or a boss
    REVIVE_HP=0.3,                                  # act(): a revived member stands at this share of health
    HURT_BELOW=0.7,                                 # choose_intent(): "hurt" means an ally under this share of health
)
DEFAULTS = R.S("")
TIMED = ("shield", "cover", "taunt", "bulwark", "bastion", "rally")
USES_MULT = ("attack", "heal", "shield", "bulwark", "cover", "bastion", "revive")


def rows(items):
    return "[\n" + ",\n".join(" " + json.dumps(i) for i in items) + "\n]\n"


def write(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(text)


def skill(s):
    d = dict(name=s["name"], cost=s["cost"])
    if s["kind"] != "attack":
        d["kind"] = s["kind"]
    if s["stat"] != "power":
        d["stat"] = s["stat"]
    if s["kind"] in USES_MULT:
        d["mult"] = s["mult"]
    if s["target"] != "one":
        d["target"] = s["target"]
    if s["kw"]:
        d.update(kw=s["kw"], chance=s["chance"])
    if s["kw"] or s["kind"] in TIMED:
        d["turns"] = s["turns"]
    for key in ("payoff", "aim"):
        if s[key]:
            d[key] = s[key]
    back = dict(DEFAULTS, **d)                      # what a reader with S()'s defaults gets must be the model's skill
    assert back == s, (back, s)
    return d


def unit(name, t, seat=None, extra=None):
    d = dict(name=name)
    if seat:
        d["seat"] = seat
    d.update(w=list(t["w"]), resolve=t["resolve"])
    for key in ("threat", "sig", "drop", "heals"):
        if key in t:
            d[key] = t[key]
    if "kit" in t:
        d["kit"] = [dict(level=lv, skill=n) for lv, n in t["kit"]]
    if "ai" in t:
        d["ai"] = [dict(move=m, weight=wt, **({"when": c} if c else {})) for m, wt, c in t["ai"]]
    d.update(extra or {})
    return d


k = {key: val for key, val in R.K.items() if key not in LEGACY}
k.update(IN_CODE)
write("rules.json", "{\n" + ",\n".join(" %s: %s" % (json.dumps(key), json.dumps(val)) for key, val in k.items()) + "\n}\n")
write("skills.json", rows([skill(s) for s in R.SK.values()]))
write("classes.json", rows([unit(n, t, "hero") for n, t in R.HEROES.items()] + [unit(n, t, "ally") for n, t in R.ALLIES.items()]))
# encounter(): the pool of normal enemies in the model's order, the witch from stage 4, one mini-boss and one boss
ROLE = {n: dict(role="normal") for n in R.POOL}
ROLE["Trork Doctor Witch"] = dict(role="normal", fromStage=4)
ROLE["Aberrant Brute"] = dict(role="mini")
ROLE["Trork Chieftain"] = dict(role="boss")
assert list(R.ENEMIES)[:5] == R.POOL and set(ROLE) == set(R.ENEMIES)
write("creatures.json", rows([unit(n, t, extra=ROLE[n]) for n, t in R.ENEMIES.items()]))
print("wrote", ", ".join(sorted(os.listdir(OUT))), "from rules v" + R.VERSION)
