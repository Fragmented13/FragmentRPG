#!/usr/bin/env python3
"""What in this pack has his client never read from us?

    python3 tools/new_to_client.py [<commit whose build he has seen in his game>]      (default: the line "Seen by his client" of docs/status.md)

The server checks every asset at a boot, but his client reads the .ui files, the models, clips, pictures and sounds by itself, and one word it does not know in a
.ui file throws him out of the world. So before a build goes to him: every construct of this tree beside those of the build he has seen, and beside the fishing
game's, which runs in the same client (the checkout next to this one, if it is there). A line marked NEW is nothing wrong; it is what to look at first, and what
to suspect first when he is thrown out. Names of our own (nodes, clips, ids) do not count.
"""
import collections
import io
import json
import os
import re
import struct
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FISHING = "/home/claude/fragment-fishing/fishplugin"
JSONS = (".json", ".blockymodel", ".blockyanim", ".particlesystem", ".particlespawner")
OURS = {"Animations", "AnimationSets", "nodeAnimations", "Definitions"}          # what stands under these are names we chose
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\$?@?[A-Za-z_]\w*|#[0-9A-Fa-f]{3,8}(?:\([\d.]+\))?|#\w+|-?\d+(?:\.\d+)?|\.\.\.|[{}()\[\]:;,=.%+*/<>!|&-]')


def markup(text):
    """Every construct of a .ui file: the element, the property (with the tuple it stands in) and what kind of value it has; a bare word counts as itself."""
    t = TOKEN.findall(re.sub(r"/\*.*?\*/", "", re.sub(r"//[^\n]*", "", text), flags=re.S))
    out, stack = set(), []
    for i, a in enumerate(t):
        n = t[i + 1] if i + 1 < len(t) else ""
        if a == "{":
            j = i - 1
            if j >= 0 and t[j].startswith("#"):
                j -= 1
            stack.append(("E", t[j] if j >= 0 else "?"))
            out.add("element " + stack[-1][1])
        elif a == "(":
            j = i - 2 if i > 0 and t[i - 1] == ":" else i - 1
            stack.append(("T", t[j] if j >= 0 else ""))
        elif a in "})":
            if stack:
                stack.pop()
        elif n == ":" and re.match(r"[A-Za-z_]\w*$", a):
            of = next((x[1] for x in reversed(stack) if x[0] == "E"), "?")
            inside = "".join(x[1] + "." for x in stack if x[0] == "T")
            v = t[i + 2] if i + 2 < len(t) else ""
            kind = ("bool" if v in ("true", "false") else "word " + v if re.match(r"[A-Za-z_]\w*$", v) else "text" if v.startswith('"') else "colour" if v.startswith("#")
                    else "tuple" if v == "(" else "number" if re.match(r"-?\d", v) else v)
            out.add(f"{of} {{ {inside}{a}: {kind} }}")
    return out


def sent(java):
    """The properties the server sets at run time: the ends of the selectors in the Java files that build the interface."""
    out = set()
    for m in re.finditer(r"\.(?:set|setObject|setNull)\(([^;\n]{0,220})", java):
        for q in re.findall(r'"([^"]*)"', m.group(1)):
            out.update(re.findall(r"\.([A-Z][A-Za-z]+(?:\.[A-Z][A-Za-z]+)*)$", q))
    return out


def keys(o, pre, out, ours=False):
    if isinstance(o, dict):
        for k, v in o.items():
            k = "*" if ours or not re.match(r"^[A-Za-z][A-Za-z]{1,40}$", k) else k
            out.add(pre + "." + k)
            keys(v, pre + "." + k, out, k in OURS)
    elif isinstance(o, list):
        for v in o:
            keys(v, pre + "[]", out)


def sound(data):
    """Channels and rate of an .ogg."""
    i = data.find(b"\x01vorbis")
    return "?" if i < 0 else "%d channel(s), %d Hz" % (data[i + 11], struct.unpack("<I", data[i + 12:i + 16])[0])


def scan(root):
    """What a tree holds: kind of thing -> construct -> a file that has it."""
    found = collections.defaultdict(dict)
    pack = os.path.join(root, "assets")
    for at, _, names in os.walk(pack):
        for n in names:
            full = os.path.join(at, n)
            rel = os.path.relpath(full, pack).split(os.sep)
            end = os.path.splitext(n)[1]
            kind = "/".join(rel[:3] if rel[0] == "Server" and len(rel) > 3 and rel[1] not in ("Particles", "Models", "Weathers", "Instances") else rel[:2]) + " *" + end
            found["kinds of file"].setdefault(kind, n)
            data = open(full, "rb").read()
            if end == ".ui":
                for c in markup(data.decode("utf-8")):
                    found["markup (.ui)"].setdefault(c, n)
            elif end == ".ogg":
                found["sounds (.ogg)"].setdefault(sound(data[:200]), n)
            elif end in JSONS:
                out = set()
                keys(json.loads(data), "", out)
                for c in out:                           # (a model is one grammar wherever it lies, and a part within a part is no news)
                    c = re.sub(r"(\.children\[\])+", ".children[]", c)
                    found["keys of " + ("the models" if end == ".blockymodel" else "the clips" if end == ".blockyanim" else kind)].setdefault(c, n)
    for at, _, names in os.walk(os.path.join(root, "src", "main", "java")):
        for n in names:
            if n.endswith(".java"):
                text = open(os.path.join(at, n), encoding="utf-8").read()
                if "UICommandBuilder" in text:
                    for c in sent(text):
                        found["set at run time"].setdefault(c, n)
    return found


def main():
    commit = sys.argv[1] if len(sys.argv) > 1 else None
    if commit is None:
        m = re.search(r"Seen by his client[^`]*`([0-9a-f]{7,40})`", open(ROOT + "/docs/status.md", encoding="utf-8").read())
        if not m:
            sys.exit("name the commit whose build he has seen, or write it into docs/status.md: Seen by his client: `<commit>`")
        commit = m.group(1)
    with tempfile.TemporaryDirectory() as old:
        tar = subprocess.run(["git", "archive", commit, "assets", "src/main/java"], cwd=ROOT, check=True, capture_output=True).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(old, filter="data")
        seen = [scan(old)] + ([scan(FISHING)] if os.path.isdir(FISHING + "/assets") else [])
    now, news = scan(ROOT), 0
    print(f"this tree beside {commit}" + (" and the fishing game" if len(seen) > 1 else " (no fishing checkout here)"))
    for part in sorted(now):
        if not any(part in s for s in seen):
            news += 1
            print(f"{part}: a kind of its own, all NEW ({', '.join(sorted(set(now[part].values()))[:3])})")
            continue
        new = [c for c in sorted(now[part]) if not any(c in s.get(part, {}) for s in seen)]
        print(f"{part}: {len(now[part])}, {'nothing new' if not new else str(len(new)) + ' NEW'}")
        for c in new:
            news += 1
            print(f"    NEW  {c}    ({now[part][c]})")
    print(f"{news} things his client has never read from us")


if __name__ == "__main__":
    main()
