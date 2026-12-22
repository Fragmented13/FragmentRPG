#!/usr/bin/env python3
"""The band's story: design/story/{people.json, keeper.txt, barks.txt, scenes.txt} -> src/main/resources/rpg/story.json, checked.

    python3 tools/story_rpg.py                 writes story.json and checks it
    python3 tools/story_rpg.py check           checks it, and that the committed file is what the sources make
    python3 tools/story_rpg.py run [seed=1] [party=coop] [who=Nell,Hester,Quince,Linnet] [runs=1]
                                               a whole run of the rules as it would be heard, in order (needs mvn test-compile)

stage/Story.java reads the file and stage/Voice.java says it. A line that is changed is a new line to every player."""
import itertools
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "design/story", ROOT / "src/main/resources/rpg/story.json"
KEEPER, BARK, TALK, CHOICE, CARD = 48, 40, 60, 26, 64          # the most letters of a line
WORDS = 8                                                      # the most words of a line at the gate and on the road
AT_THE_GATE = ("near", "join", "wait", "hello", "again", "who", "what", "fall", "road")
HIS_AT_THE_GATE = ("gate", "tell_who", "tell_what", "tell_fall", "first_win", "first_camp")
WAITS = (("sit", "talk", "watch", "guard", "low"), ("you", "road", "aside", "away"))
SIG = {"Mage": "Inferno", "Warrior": "Execute", "Healer": "Revival", "Tank": "Bastion", "Ranger": "Skyfall"}


def rows(name):
    return [l for l in (SRC / name).read_text(encoding="utf-8").split("\n") if l and l[0] != "#"]


def keeper():
    out, now = {}, None
    for l in rows("keeper.txt"):
        if l[0] == "@":
            name, *rule = l[1:].split()
            now = out[name] = {"rule": [int(x) for x in rule], "lines": []}
            continue
        m = re.match(r"^(.*?) \[([^\]]+)\]$", l)
        now["lines"].append([m[1]] + m[2].split(", ") if m else l)
    return out


def barks():
    rules, who, now = {}, {}, None
    for l in rows("barks.txt"):
        if l[0] == "@":
            now = None if l == "@rules" else who.setdefault(l[1:], {})
        elif now is None:
            name, *rule = l.split()
            rules[name] = [int(x) for x in rule]
        else:
            k, t = l.split(": ", 1)
            m = re.match(r"^(.*?) \[((?:(?:walks|hero|nights|runs)[<>=]|new\b|friends\b)[^\]]*)\]$", t)
            now.setdefault(k, []).append([m[1]] + m[2].split(", ") if m else t)
    return rules, who


def talks():
    out, s = [], None
    for l in rows("scenes.txt"):
        if l[0] == "=":
            i, who, acts, likes = l[2:].split(" | ")
            s = {"id": i, "who": who.split()}
            s.update({"end": True, "thing": likes} if acts == "end" else {"first": True, "likes": likes.split()} if acts == "first"
                     else {"acts": [int(a) for a in acts.split()], "likes": likes.split()})
            s["lines"] = []
            out.append(s)
        elif l[0] == "?":
            m = re.match(r"\? (.+?) -> (\w+): (.+?) \| (\S+)$", l)
            s.setdefault("choice", []).append({"text": m[1], "reply": [m[2], m[3]], "do": m[4]})
        else:
            n, t = l.lstrip("+ ").split(": ", 1)
            s.setdefault("if_there" if l[0] == "+" else "lines", []).append([n, t])
    return out


def make():
    p = json.loads((SRC / "people.json").read_text(encoding="utf-8"))
    rules, who = barks()
    heroes = {n: {"cls": h["cls"], "pronoun": h["pronoun"], "age": h["age"], "lost": h["lost"], "line": h["line"], "colour": h["colour"], "waits": h["waits"],
                  "barks": who[n]} for n, h in p["people"].items()}
    voice = {k: v for k, v in p["voice"].items() if k != "about"}
    k = p["keeper"]
    return {"about": "The band's story, written by tools/story_rpg.py from design/story: edit it there. stage/Story.java reads it, stage/Voice.java says it.",
            "voice": voice, "keeper": {"name": k["name"], "found": k["found"], "colour": k["colour"], "says": keeper()},
            "barks": rules, "heroes": heroes, "pairs": p["pairs"], "talks": talks(), "questions": p["questions"], "bets": p["bets"]}


def text(s):
    """The file: one line a row of it, so that a change reads as one."""
    t = json.dumps(s, indent=1, ensure_ascii=False)
    t = re.sub(r"\[\s*((?:\"(?:[^\"\\]|\\.)*\"|-?\d+)(?:,\s*(?:\"(?:[^\"\\]|\\.)*\"|-?\d+)){0,3})\s*\]", lambda m: "[" + re.sub(r"\n\s*", " ", m[1]) + "]", t)
    return t + "\n"


def check(s):
    bad, seen = [], Counter()

    def line(what, t, most):
        if len(t) > most:
            bad.append("%s is %d letters, %d at most: %s" % (what, len(t), most, t))
        if t != t.strip() or "  " in t or not re.match(r"^[\x20-\x7e]+$", t):
            bad.append("%s has a letter the game may not draw, or a stray space: %s" % (what, t))

    def short(what, t):
        if len(t.split()) > WORDS:
            bad.append("%s is %d words, %d at most: %s" % (what, len(t.split()), WORDS, t))

    for k, v in s["keeper"]["says"].items():
        if len(v["rule"]) != 4:
            bad.append("the keeper's " + k + " needs four numbers")
        plain = [l for l in v["lines"] if isinstance(l, str)]
        if len(v["lines"]) < 2 and k not in HIS_AT_THE_GATE:                    # said once in a player's life
            bad.append("the keeper has only %d lines for %s" % (len(v["lines"]), k))
        if not plain and k not in ("greet", "boss_dice"):
            bad.append("no line for %s holds always" % k)
        for l in v["lines"]:
            line("the keeper's " + k, l if isinstance(l, str) else l[0], KEEPER)
            if k in HIS_AT_THE_GATE:
                short("the keeper's " + k, l if isinstance(l, str) else l[0])
            seen[l if isinstance(l, str) else l[0]] += 1
    skills = {c["name"]: c for c in json.load(open(ROOT / "src/main/resources/rpg/classes.json"))}
    for n, h in s["heroes"].items():
        line(n + "'s card", h["line"], CARD)
        c = skills[h["cls"]]
        need = [x["skill"] for x in c["kit"] if x["skill"] != "Strike"] + [c["sig"], c["power"], c["reaction"]]
        need += [k for k in s["barks"] if k not in ("move", "sig", "power", "react")]
        bad += ["%s has no line for %s" % (n, k) for k in need if not h["barks"].get(k)]
        bad += ["%s has lines for %s, which is nothing" % (n, k) for k in h["barks"] if k not in need and k not in s["barks"]]
        for k, v in h["barks"].items():
            if all(not isinstance(t, str) for t in v):
                bad.append("%s's %s has no line that holds always" % (n, k))
            for t in v:
                about = [] if isinstance(t, str) else [c[5:] for c in t[1:] if c.startswith("hero=")]
                t = t if isinstance(t, str) else t[0]
                line("%s's %s" % (n, k), t, TALK if k in AT_THE_GATE else BARK)
                if k in AT_THE_GATE:
                    short("%s's %s" % (n, k), t)
                for a in about:
                    if a == n or a not in s["heroes"]:
                        bad.append("%s's %s is about %s: %s" % (n, k, a, t))
                seen[t] += 1
        if h["waits"][0] not in WAITS[0] or h["waits"][1] not in WAITS[1]:
            bad.append("%s waits at the gate as %s, which nobody can" % (n, h["waits"]))
    bad += ["said twice: " + t for t, c in seen.items() if c > 1]
    cls = {n: h["cls"] for n, h in s["heroes"].items()}
    pairs = {frozenset(p) for p in itertools.combinations(cls, 2) if cls[p[0]] != cls[p[1]]}
    bad += ["no pair of " + " and ".join(sorted(p)) for p in pairs - {frozenset(p["who"]) for p in s["pairs"]}]
    for word, some in (("first", [t for t in s["talks"] if t.get("first")]), ("second", [t for t in s["talks"] if t.get("acts") and len(t["who"]) == 2])):
        bad += ["no %s talk of %s" % (word, " and ".join(sorted(p))) for p in (pairs | {frozenset((n, "you")) for n in cls}) - {frozenset(t["who"]) for t in some}]
    for t in s["talks"]:
        if not (2 if "you" in t["who"] else 3) <= len(t["lines"]) <= 6 and "Tally" not in t["who"]:
            bad.append("the talk %s has %d lines, not 3 to 6" % (t["id"], len(t["lines"])))
        for n, l in t["lines"] + t.get("if_there", []) + [c["reply"] for c in t.get("choice", [])]:
            line("the talk " + t["id"], l, TALK)
            if n not in cls and n not in ("Tally", "you"):
                bad.append("the talk %s has nobody called %s" % (t["id"], n))
        for c in t.get("choice", []):
            line("a choice of " + t["id"], c["text"], CHOICE)
    for q in s["questions"]:
        for t in [q["ask"]] + q["says"]:
            line("a question", t, TALK)
    for b in s["bets"]:
        line("the bet " + b["id"], b["offer"], KEEPER)
    # a keeper's thing the code never asks for is a line nobody hears: stage/Voice.java and foot/Meeting.java name them all
    code = "".join((ROOT / "src/main/java/dev/fragment/rpg" / f).read_text(encoding="utf-8") for f in ("stage/Voice.java", "foot/Meeting.java"))
    for k in s["keeper"]["says"]:
        if not ('"' + k + '"' in code or any(k.startswith(a) and '"' + a + '"' in code for a in ("spend_", "place_", "at_", "act"))):
            bad.append("nothing in the game asks the keeper for " + k)
    return bad


def main(argv):
    s = make()
    bad = check(s)
    if argv[:1] == ["run"]:
        cp = os.pathsep.join(["target/classes", "target/test-classes"] + [str(p) for p in Path.home().glob(".m2/repository/com/google/code/gson/gson/*/gson-*.jar")])
        java = next((p for p in ("/opt/jdk25dl/jdk-25.0.5+8/bin/java", os.path.join(os.environ.get("JAVA_HOME", ""), "bin", "java")) if os.path.exists(p)), "java")
        env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
        return subprocess.run([java, "-cp", cp, "dev.fragment.rpg.rules.sim.VoiceRun"] + argv[1:], cwd=ROOT, env=env).returncode
    if argv[:1] == ["check"]:
        if OUT.read_text(encoding="utf-8") != text(s):
            bad.append("story.json is not what its sources make: run tools/story_rpg.py")
    else:
        OUT.write_text(text(s), encoding="utf-8")
    k, b = s["keeper"]["says"], s["heroes"]
    print("the keeper %d lines for %d things; the band %d barks; %d talks (%d with a choice), %d at the shelf; %d questions, %d bets" % (
        sum(len(v["lines"]) for v in k.values()), len(k), sum(len(v) for h in b.values() for v in h["barks"].values()),
        sum(not t.get("end") for t in s["talks"]), sum("choice" in t for t in s["talks"]), sum(bool(t.get("end")) for t in s["talks"]), len(s["questions"]), len(s["bets"])))
    for x in bad:
        print("  " + x)
    print("%d faults" % len(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
