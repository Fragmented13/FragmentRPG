"""Turns a saved docs read (JSON with an xml string) into compact text: one line a block, with its full id and hash."""
import json, sys
import xml.etree.ElementTree as ET

raw = json.load(open(sys.argv[1]))
xml = None
for part in raw:
    t = part.get("text", "")
    if t.startswith("{"):
        j, _ = json.JSONDecoder().raw_decode(t)
        xml = j["data"]["xml"]
        print("# rev", j["data"]["rev"], "complete", j["data"].get("complete"))
root = ET.fromstring(xml)
last = [""]


def full(i):
    if i is None:
        return ""
    if i.startswith("."):
        return last[0] + i
    last[0] = i.split(".")[0]
    return i


def text(el):
    out = []
    if el.tag == "text":
        full(el.get("id"))
        out.append("".join(el.itertext()))
    elif el.tag == "date":
        full(el.get("id")); out.append("<date %s>" % el.get("value"))
    elif el.tag == "mention":
        full(el.get("id")); out.append("<mention %s>" % (el.get("label") or el.get("ref") or el.get("user") or ""))
    elif el.tag == "dropdown":
        full(el.get("id")); out.append("<dd %s>" % (el.get("label") or el.get("index") or ""))
    elif el.tag in ("embed", "image", "widget", "pending", "break"):
        full(el.get("id")); out.append("<%s %s>" % (el.tag, " ".join("%s=%s" % kv for kv in el.attrib.items() if kv[0] not in ("id", "h"))))
    else:
        full(el.get("id"))
        for c in el:
            out.append(text(c))
    return "".join(out)


def block(el, depth=0):
    i = full(el.get("id"))
    pad = "  " * depth
    tag = el.tag
    if tag == "paragraph":
        marks = "".join(" %s=%s" % (k, el.get(k)) for k in ("heading",) if el.get(k))
        print("%s[%s h=%s%s] %s" % (pad, i, el.get("h"), marks, text(el)))
    elif tag in ("list", "blockquote"):
        print("%s[%s h=%s] <%s %s>" % (pad, i, el.get("h"), tag, el.get("kind") or ""))
        for c in el:
            block(c, depth + 1)
    elif tag == "listItem":
        print("%s[%s h=%s%s] -" % (pad, i, el.get("h"), " checked" if el.get("checked") == "true" else ""))
        for c in el:
            block(c, depth + 1)
    elif tag == "table":
        print("%s[%s h=%s] <table>" % (pad, i, el.get("h")))
        for r in el:
            ri = full(r.get("id"))
            cells = []
            for c in r:
                full(c.get("id"))
                cells.append(" / ".join(text(p) for p in c))
            print("%s  [%s] | %s" % (pad, ri, " | ".join(cells)))
    else:
        print("%s[%s h=%s] <%s %s> %s" % (pad, i, el.get("h"), tag, " ".join("%s=%s" % kv for kv in el.attrib.items() if kv[0] not in ("id", "h")), text(el)[:200]))


for el in root:
    block(el)
