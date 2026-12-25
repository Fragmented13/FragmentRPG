"""Turns a saved read of a design-doc tab (JSON holding the tab's xml) into Markdown, for the copies kept in the repo.
python3 xml2md.py <saved read.json> [<the next part.json> ...] <out.md>
A long tab comes in parts: read on with the "next" each part names (first the rest of a list or a table, then the rest of the tab) and
give all of them, in order."""
import json
import sys
import xml.etree.ElementTree as ET


def load(path):
    """The xml of one part, its revision, and what comes after it (None: nothing)."""
    raw = open(path, encoding="utf-8").read()
    arr = json.loads(raw)
    for part in arr:
        t = part.get("text", "")
        if t.lstrip().startswith("{"):
            obj, _ = json.JSONDecoder().raw_decode(t.lstrip())
            if "data" in obj and "xml" in obj["data"]:
                return obj["data"]["xml"], obj["data"]["rev"], obj["data"].get("next") if obj["data"].get("complete") is False else None
    raise SystemExit("no xml in " + path)


def whole(el, last=None):
    """Ids are printed short after the first of a session (.90): all in full, so that a list which goes on in the next part is known again."""
    last = last if last is not None else [""]
    i = el.get("id")
    if i:
        if i.startswith("."):
            el.set("id", last[0] + i)
        else:
            last[0] = i.rsplit(".", 1)[0]
    for c in el:
        whole(c, last)
    return el


def together(paths):
    """The parts of a tab as one."""
    root, revs, rest = None, set(), None
    for path in paths:
        xml, rev, rest = load(path)
        el = whole(ET.fromstring(xml))
        revs.add(rev)
        blocks = [b for b in el if b.tag != "gap"]
        if root is None:
            root = ET.Element("doc")
        have = {b.get("id"): b for b in root}
        for b in blocks:
            old = have.get(b.get("id"))
            if old is None:
                root.append(b)
                continue
            for g in [g for g in old if g.tag == "gap"]:        # the list or table that was cut short goes on
                old.remove(g)
            items = {c.get("id") for c in old}
            for c in b:
                if c.tag != "gap" and c.get("id") not in items:
                    old.append(c)
    if rest is not None:            # a copy made of a part would lose the rest
        raise SystemExit("only a part of the tab was read; go on with " + json.dumps(rest))
    if len(revs) > 1:
        raise SystemExit("the parts are of different revisions, %s: read it again" % sorted(revs))
    left = [b.tag for b in root.iter() if b.tag == "gap"]
    if left:
        raise SystemExit("%d gaps are left: a part is missing" % len(left))
    return root, revs.pop()


def inline(el):
    """The words of one inline element, with its marks."""
    tag = el.tag
    if tag == "date":
        return el.get("value", "")
    if tag == "mention":
        return el.get("label") or ("@" + el.get("name", "someone"))
    if tag in ("pending",):
        return ""
    inner = (el.text or "") + "".join(inline(c) + (c.tail or "") for c in el)
    if tag == "bold":
        return "**" + inner + "**" if inner.strip() else inner
    if tag == "italic":
        return "*" + inner + "*" if inner.strip() else inner
    if tag == "code":
        return "`" + inner + "`"
    if tag == "link":
        return "[" + inner + "](" + el.get("href", "") + ")"
    return inner


def para(el):
    text = "".join(inline(c) + (c.tail or "") for c in el).strip() if len(el) else (el.text or "").strip()
    return text.replace("****", "")         # two bold runs side by side are one


def block(el, out, depth=0):
    tag = el.tag
    if tag == "paragraph":
        text = para(el)
        h = el.get("heading")
        if h:
            out.append("#" * int(h) + " " + text)
        elif text:
            out.append(text)
    elif tag == "list":
        kind = el.get("kind", "bullet")
        lines = []
        for n, item in enumerate(el, 1):
            box = "- [x]" if item.get("checked") == "true" else "- [ ]"       # a ticked item of a checklist
            mark = "%d." % n if kind == "ordered" else box if kind == "check" else "-"
            first = True
            for ch in item:
                sub = []
                block(ch, sub, depth + 1)
                for s in sub:
                    for i, ln in enumerate(s.split("\n")):
                        lines.append(("  " * depth) + ((mark + " ") if first and i == 0 else "  ") + ln)
                    first = False
        out.append("\n".join(lines))
    elif tag == "table":
        rows = []
        for r in el:
            cells = []
            for c in r:
                parts = []
                for ch in c:
                    sub = []
                    block(ch, sub)
                    parts.extend(sub)
                cells.append(" ".join(parts).replace("\n", " ").replace("|", "\\|"))
            rows.append(cells)
        if rows:
            lines = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join("---" for _ in rows[0]) + " |"]
            lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
            out.append("\n".join(lines))
    elif tag == "codeBlock":
        out.append("```\n" + "".join(el.itertext()).rstrip("\n") + "\n```")
    elif tag in ("picture", "image", "blob"):
        out.append("[picture: " + (el.get("alt") or "see the design doc") + "]")
    elif tag in ("widget", "embed"):
        out.append("[diagram: see the design doc]")
    elif tag == "pending":
        pass
    else:
        text = "".join(el.itertext()).strip()
        if text:
            out.append(text)


root, rev = together(sys.argv[1:-1])
out = []
for el in root:
    block(el, out)
open(sys.argv[-1], "w", encoding="utf-8").write("\n\n".join(out) + "\n")
print(sys.argv[-1], "rev", rev, len(out), "blocks")
