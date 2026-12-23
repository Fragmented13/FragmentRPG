"""Turns a saved read of a design-doc tab (JSON holding the tab's xml) into Markdown, for the copies kept in the repo.
python3 xml2md.py <saved read.json> <out.md>"""
import json
import sys
import xml.etree.ElementTree as ET


def load(path):
    raw = open(path, encoding="utf-8").read()
    arr = json.loads(raw)
    for part in arr:
        t = part.get("text", "")
        if t.lstrip().startswith("{"):
            obj, _ = json.JSONDecoder().raw_decode(t.lstrip())
            if "data" in obj and "xml" in obj["data"]:
                if obj["data"].get("complete") is False:        # a long tab comes in parts: a copy made of the first would lose the rest
                    raise SystemExit("only a part of the tab was read; go on with " + json.dumps(obj["data"].get("next")) + ", or make the same edits in the copy")
                return obj["data"]["xml"], obj["data"]["rev"]
    raise SystemExit("no xml in " + path)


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
    return "".join(inline(c) + (c.tail or "") for c in el).strip() if len(el) else (el.text or "").strip()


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


xml, rev = load(sys.argv[1])
root = ET.fromstring(xml)
out = []
for el in root:
    block(el, out)
open(sys.argv[2], "w", encoding="utf-8").write("\n\n".join(out) + "\n")
print(sys.argv[2], "rev", rev, len(out), "blocks")
