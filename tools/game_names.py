#!/usr/bin/env python3
"""Which of the game's own names does the plugin use, and are they all still in the game's files?

After a Hytale update (tech notes, "The game's update of 2026-12-12") run it in the PC's VM, where Assets.zip is:

    python3 game_names.py <our jar> <Assets.zip> [names.txt]

It reads every JSON file the jar carries (our data under rpg/, our asset pack under Server/ and Common/) and, if
given, a list of names taken from the Java code (one a line: `python3 game_names.py --java src/main/java > names.txt`
in the cloud), keeps every string that looks like an asset's id (Word_Word...) or a path to a file, and looks each up
among the game's files: an id by the name of a file without its extension, a path by the end of a file's path. What
is ours (a file in our jar) is left out. It prints what it found and what it did not; a name it did not find is
either one the update removed or renamed, or a word that only looks like an id (a unit's name, a key): read each.
"""
import json
import re
import sys
import zipfile

ID = re.compile(r"^[A-Z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+$")
PATH = re.compile(r"^[A-Za-z0-9_./-]+/[A-Za-z0-9_.-]+\.(?:png|json|blockymodel|blockyanim|ogg|particlesystem|particlespawner)$")
JAVA_STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')


def strings(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            strings(k, out)
            strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)
    elif isinstance(o, str):
        out.add(o)


def java_names(root):
    import pathlib
    out = set()
    for p in sorted(pathlib.Path(root).rglob("*.java")):
        for m in JAVA_STRING.finditer(p.read_text(encoding="utf-8")):
            s = m.group(1)
            if ID.match(s) or PATH.match(s):
                out.add(s)
    return out


def main():
    if sys.argv[1] == "--java":
        for s in sorted(java_names(sys.argv[2])):
            print(s)
        return
    ours, game = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
    our_files = [n for n in ours.namelist() if not n.endswith("/")]
    game_files = [n for n in game.namelist() if not n.endswith("/")]
    stem = lambda n: n.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    our_stems = {stem(n) for n in our_files}
    game_stems = {}
    for n in game_files:
        game_stems.setdefault(stem(n), []).append(n)
    found = set()
    for n in our_files:
        if n.endswith(".json") and (n.startswith("rpg/") or n.startswith("Server/") or n.startswith("Common/")):
            try:
                strings(json.loads(ours.read(n).decode("utf-8")), found)
            except ValueError:
                print("could not read", n)
    if len(sys.argv) > 3:
        found |= {line.strip() for line in open(sys.argv[3], encoding="utf-8") if line.strip()}
    ids = sorted(s for s in found if ID.match(s) and s not in our_stems)
    paths = sorted(s for s in found if PATH.match(s) and stem(s) not in our_stems)
    hit, miss = [], []
    for s in ids:
        (hit if s in game_stems else miss).append(s)
    for s in paths:
        tail = s.lstrip("/")
        (hit if any(n.endswith(tail) for n in game_stems.get(stem(s), [])) else miss).append(s)
    print("%d names of the game's used and found, %d not found" % (len(hit), len(miss)))
    for s in hit:
        print("  found    ", s, "->", game_stems[stem(s) if "/" in s else s][0])
    for s in miss:
        print("  NOT FOUND", s)


if __name__ == "__main__":
    main()
