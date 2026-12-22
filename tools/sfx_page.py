"""The page to listen to (tools/sfx_rpg.py page out.html): every sound of ours with a button, on a phone, in one file.

Nothing of the game's is in it: where an event has a layer of Hytale's own, the page plays our part alone and says so. The
first section puts whole blows together as the fight mixes them (world/SoundBook's sums), without what was hit, which is
always the game's. Sounds are MP3 in here, because every phone plays that; the pack's own files are Ogg.
"""
import base64
import html
import json
import os
import subprocess

import numpy as np

import sfx_kit as K

HERE = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.join(os.path.dirname(HERE), "src", "main", "resources", "rpg", "look.json")

GROUPS = [      # the list's group, its title, a line about it
    ("hits", "The parts of a hit", "A fight mixes these together: the swing, what it lands with, the weight under it."),
    ("die", "The die", "It rolls in the hand, lands, and rings for a 20."),
    ("interface", "Turns and buttons", "These are quiet in the game, so they never tire you."),
    ("spells", "Spells", "Each element gathers, flies and lands."),
    ("status", "What stays on a fighter", "Burn, Chill, Stagger, Buffet, Dazzle, Numb: how each begins, and how it ends."),
    ("shields", "Shields and healing", "A shield goes up, takes a hit, breaks. A wound closes."),
    ("moments", "Big moments", "A boss winds up. A fight is won or lost. A spell evolves."),
    ("cards", "Cards and finds", "Dealt, turned, taken. Coins, and something worth having."),
    ("evolutions", "What an evolution does", "Something set down that waits, a hole, a hawk of fire, a wall, a giant, a sun."),
    ("camp", "The camp", "One for each thing a hero can do in the night."),
    ("way", "The way on foot", "The camp's fire a good way off, the night round it, and what calls in it."),
]
WEAPONS = [("blade", "A sword"), ("axe", "An axe"), ("club", "A club"), ("fist", "A fist"), ("shield", "A shield"), ("claw", "Claws"), ("bite", "Teeth"), ("arrow", "An arrow")]
RESULTS = [("miss", "misses"), ("light", "light"), ("heavy", "hard"), ("crit", "critical"), ("kill", "last blow")]
LOUD = -18.0        # what every button plays at when all are as loud as each other


def mp3(x):
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes()
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(K.SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "80k", "-map_metadata", "-1",
                          "-f", "mp3", "-"], input=pcm, capture_output=True, check=True).stdout
    return base64.b64encode(out).decode()


def level(x, lufs):
    """To a loudness, but never over the top: the first instant of a blow is pressed instead."""
    y = np.r_[np.zeros(K.n_(0.02)), x, np.zeros(K.n_(0.05))] * K.db(lufs - K.loud(x))
    top = np.max(np.abs(y))
    return K.press(y, 20 * np.log10(top / 0.92)) if top > 0.92 else y


def write(out, js, folder):
    import sfx_rpg as S
    snd = json.load(open(LOOK))["sounds"]
    events, files = js["events"], js["files"]
    cache = {}

    def take(stem, i=1):
        n = "%s_%d" % (stem, i)
        if n not in cache:
            cache[n] = S.read_ogg(os.path.join(folder, n + ".ogg"))
        return cache[n]

    def part(event, lufs):          # our layer of an event alone, at a loudness
        stem = events[event]["ours"][0]
        x = take(stem)
        return x * K.db(lufs - files[stem + "_1"]["lufs"])

    def blow(weapon, result):
        mix, w, heavy = snd["mix"], snd["weapons"], result in ("heavy", "crit", "kill")
        y = np.zeros(K.n_(1.5))
        hit = 0.30
        swing = w[weapon].get("swing")
        if swing:
            lead = (events[swing]["top"] + mix["early"]) / 1000
            K.put(y, part(swing, mix["swingHeavy" if heavy else "swing"]), hit - lead)
        elif weapon == "arrow":
            K.put(y, part(w["arrow"]["looseHeavy" if heavy else "loose"], mix["loose"]), 0.0)
        if result == "miss":
            e = snd["layers"]["miss"]
            K.put(y, part(e, mix["miss"]), hit - (events[e]["top"] + mix["early"]) / 1000)
            return y
        sh = mix["share"]
        parts = [(w[weapon]["heavy" if heavy else "light"], sh["contact"]), (snd["layers"]["heavy" if heavy else "light"], sh["weight"])]
        if result in ("crit", "kill"):
            parts.append((snd["layers"][result], sh[result]))
        tot = sum(p for _, p in parts)
        for e, p in parts:
            K.put(y, part(e, mix[result] + 10 * np.log10(p / tot)), hit)
        return y

    body = []
    data = []

    def button(label, takes, aim, note=""):
        n = len(data)
        data.append([mp3(level(x, LOUD)) for x in takes])
        vol = min(1.0, K.db(aim - LOUD + 4))
        body.append('<button class=b data-i=%d data-v=%.3f><span class=p></span><span class=t><b>%s</b>%s</span>%s</button>'
                    % (n, vol, html.escape(label), "<small>%s</small>" % html.escape(note) if note else "", "<i>%d takes</i>" % len(takes) if len(takes) > 1 else ""))

    body.append("<h2>Whole hits</h2><p>Swing, contact and weight together, as a fight plays them. In the game you also hear what was hit: bone, iron, stone, fur.</p>")
    for w, name in WEAPONS:
        body.append("<h3>%s</h3><div class=row>" % name)
        for r, word in RESULTS:
            n = len(data)
            y = blow(w, r)
            data.append([mp3(level(y[:np.flatnonzero(np.abs(y) > 1e-4)[-1] + 1], snd["mix"][r] + 6))])
            body.append('<button class=s data-i=%d data-v=1><span class=p></span>%s</button>' % (n, word))
        body.append("</div>")
    for group, title, line in GROUPS:
        rows = [(n, e) for n, e in events.items() if e["group"] == group and e["ours"]]
        if not rows:
            continue
        body.append("<h2>%s</h2><p>%s</p>" % (title, line))
        for n, e in rows:
            stem = e["ours"][0]
            takes = [take(stem, i) for i in range(1, 40) if "%s_%d" % (stem, i) in files]
            what = e["what"][0].upper() + e["what"][1:]
            button(what, takes, e["lufs"], "In the game one of Hytale's own sounds plays with it." if e["game"] else "")
    page = PAGE % (len(events), "\n".join(body), json.dumps(data, separators=(",", ":")))
    with open(out, "w") as f:
        f.write(page)
    print("%s: %d buttons, %.1f MB" % (out, len(data), os.path.getsize(out) / 1e6))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FragmentRPG: the sounds</title>
<style>
:root{--bg:#f5f1e8;--ink:#23211c;--dim:#6d675a;--line:#ddd5c4;--card:#fffdf7;--go:#2f6f62;--on:#c2542d}
@media (prefers-color-scheme:dark){:root{--bg:#15171b;--ink:#ece7db;--dim:#a19a8a;--line:#2b2f37;--card:#1d2026;--go:#5cb8a4;--on:#e8895f}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:640px;margin:0 auto;padding:20px 16px 90px}
h1{font-size:24px;line-height:1.2;margin:4px 0 8px}
h2{font-size:20px;margin:34px 0 2px}
h3{font-size:16px;margin:16px 0 6px;color:var(--dim);font-weight:600}
p{margin:0 0 10px;color:var(--dim)}
button{font:inherit;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
button:focus-visible{outline:3px solid var(--go);outline-offset:2px}
.b{display:flex;align-items:center;gap:12px;width:100%%;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:0 0 8px;min-height:58px}
.t{flex:1;min-width:0}.t b{display:block;font-weight:600}.t small{display:block;color:var(--dim);font-size:13px}
.b i{font-style:normal;color:var(--dim);font-size:13px;white-space:nowrap}
.p{flex:none;width:34px;height:34px;border-radius:50%%;background:var(--go);position:relative}
.p:after{content:"";position:absolute;left:13px;top:10px;border-left:11px solid var(--card);border-top:7px solid transparent;border-bottom:7px solid transparent}
.on .p{background:var(--on)}
.row{display:flex;flex-wrap:wrap;gap:8px}
.s{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 14px 6px 6px;min-height:46px}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px;display:flex;justify-content:center;gap:8px}
.bar button{border:1px solid var(--line);background:transparent;border-radius:999px;padding:9px 16px}
.bar [aria-pressed=true]{background:var(--go);border-color:var(--go);color:var(--card);font-weight:600}
</style></head><body><main>
<h1>How the game sounds</h1>
<p>Tap to listen. Where it says takes, tap again and you hear the next one: the game mixes them so the same sound never comes twice in a row. All %d were made for us from scratch, and nobody has listened to them yet, so say what feels wrong.</p>
%s
</main><div class="bar"><button id="same" aria-pressed="true">All equally loud</button><button id="game" aria-pressed="false">As loud as in the game</button></div>
<script>
const D=%s;const at={};let now=null,low=false;
document.querySelectorAll('[data-i]').forEach(b=>b.addEventListener('click',()=>{
  const i=b.dataset.i,n=D[i].length;at[i]=((at[i]===undefined?-1:at[i])+1)%%n;
  if(now){now.a.pause();now.b.classList.remove('on')}
  const a=new Audio('data:audio/mpeg;base64,'+D[i][at[i]]);a.volume=low?Math.min(1,+b.dataset.v):1;
  now={a,b};b.classList.add('on');a.onended=()=>b.classList.remove('on');a.play().catch(()=>b.classList.remove('on'));
}));
const s=document.getElementById('same'),g=document.getElementById('game');
function set(v){low=v;s.setAttribute('aria-pressed',!v);g.setAttribute('aria-pressed',v)}
s.onclick=()=>set(false);g.onclick=()=>set(true);
</script></body></html>
"""
