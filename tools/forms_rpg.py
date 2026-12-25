"""What each evolution looks like in a fight: writes src/main/resources/rpg/forms.json.

A row a form (row), one for a card whose look its event alone does not give (card), and the tables both read: what flies whole
(SHOTS), who stands beside the band (GUESTS), the lines between two bodies (LINKS). What goes for every form, the kinds of
events, the states a body holds and the marks, stands in tools/forms_rpg.json. stage/Forms.java says what each word of a
line means.

    python3 tools/forms_rpg.py            writes the file
    mvn -o test -Dtest=TakesTest -Dtakes.write=true      then writes the film of them anew (rpg/takes.json, /rpg check 26)
    python3 design/render/forms_sheet.py  draws them (the pictures one looks at before a row is called done)
"""
import collections
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = collections.OrderedDict
ORDER = ("look", "on", "from", "where", "while", "kin", "n", "count", "size", "ms", "at", "each", "stays")
def L(do, look=None, **k):
    d = D([("do", do)])
    if look is not None: k["look"] = look
    k = {("from" if a == "from_" else a): v for a, v in k.items()}
    for a in k: assert a in ORDER, a
    for a in ORDER:
        if a in k: d[a] = k[a]
    return d
def H(state, do, look=None, **k):
    d = L(do, look, **k); return D([("while", state)]+list(d.items()))
def ground(look, where="spot", **k): return L("ground", look, where=where, **k)
def worn(look, **k): return L("worn", look, **k)
def mote(look, **k): return L("mote", look, **k)
def shot(look, where="straight", **k): return L("shot", look, where=where, **k)
def move(where, **k): return L("move", where=where, **k)
def hit(look, **k): return L("hit", look, **k)
def jolt(size, ms=133, **k): return L("jolt", size=size, ms=ms, **k)
def beat(ms, **k): return L("sky", "beat", ms=ms, **k)
def sound(word, **k):
    """What it is heard as: a word of look.json's sounds.forms (tools/sfx_rpg.py makes the sound). Once a moment, however many it happens to."""
    return L("sound", word, **k)
def hour(h, **k): return L("sky", "hour", size=h, **k)
P = "Rpg_Prop_"
FIRE, ICE, ARC, EARTH, STORM, LIGHT, BLADE, BLUNT, ARROW, CRIT, BITE, GUARD = (P+x for x in("Fire_Burst", "Ice_Impact", "Arcane_Hit", "Earth_Hit", "Storm_Hit", "Light_Hit", "Blade_Slash", "Blunt_Blow", "Arrow_Hit", "Crit", "Bite", "Guard"))
# what one of the band is given (design/render/wards6.py): each stands round a body and ends
HEAL_BIG, HEAL_SMALL, HEAL_LIGHT, HEAL_BLOOD, UNDO, RISE, FLIP, DIE, KEEN, MANA, TAUNT = (P+x for x in("Mend_Big", "Mend_Small", "Mend_Light", "Mend_Blood", "Undo", "Rise", "Flip", "Die", "Die_Keen", "Mana", "Taunt"))
def lands(p): return {"effects": {"land": p}}
rows = D()
def row(name, of, tells, plan=None, gap=None, die=None, on=None, **slots):
    d = D([("of", of), ("tells", tells)])
    if plan: d["plan"] = plan
    if gap: d["gap"] = gap
    if die: d["die"] = die
    for s in("gather", "lay", "fly", "hit", "beside", "miss", "crit", "kill", "whole", "holds"):
        if s in slots: d[s] = slots.pop(s)
    assert not slots, slots
    if on: d["on"] = D(on)
    assert name not in rows; rows[name] = d

# ------------------------------------------------------------------ Mage
row("Meteor", "Fireball", "Nothing lands when it is cast: a dark ring grows on their ground for a round. Then one rock falls out of the sky and leaves a crater, and fire under the whole rank.",
    {"reach": "drop", "windup": 60, "travel": 720, "hits": 200, "recoil": 440, "linger": 300, "settle": 600, **lands(FIRE), "lay": {"reach": "none", "windup": 600, "travel": 0, "hits": 100, "recoil": 0, "linger": 500, "settle": 600}},
    lay=[sound("fuse", on="by", at=350), shot("fireball", "up", on="by", ms=500)], fly=[sound("sky", on="by"), shot("rock", "slants", ms=720), hit(P+"Meteor_Falls", at=710)],
    whole=[sound("burst", on="by"), ground("crater", "rank", on="first", size=1.6, stays="fight"), jolt(2, 200, on="first")], holds=[H("cast", "ground", "shadow", where="rank", count="waits"), H("fire", "ground", "fire", where="rank"), H("fire", "guest", "fallen star", where="near")])
row("Ember Swarm", "Fireball", "Five wasps of fire leave the staff one after another, each weaving a way of its own, and sting it one by one.",
    {"windup": 400, "travel": 500, "hits": 80, "recoil": 300, "linger": 200, "settle": 600}, gap=130, fly=[shot("wasp", "weaves", ms=500)])
row("Fire Hawk", "Fireball", "A bird of fire flies there and stays, sitting on the body it burnt. It leaps to the next the moment that one falls.",
    {"travel": 440, "recoil": 300, "linger": 200}, fly=[sound("hawk", on="by"), shot("hawk", "curve", ms=440)], holds=[H("perch", "guest", "hawk", on="target", where="perch")],
    on=[("DIVES", [sound("hawk"), shot("hawk", "arc", from_="other", ms=420)])])
row("Ice Coffin", "Frost Bolt", "Walls of ice close round it and stand until it is struck or its turn is lost.",
    {"travel": 240}, hit=[sound("ice up", on="by"), jolt(1.2)], holds=[H("mark frozen", "ground", "coffin", where="around")], on=[("SHEDS", [sound("ice down", kin="frozen"), hit(ICE, kin="frozen"), jolt(1.2, kin="frozen")])])
row("Black Ice", "Frost Bolt", "The ground of the whole rank turns to a sheet of ice and stays so for two turns.",
    {"travel": 240}, holds=[H("ice", "ground", "frost", where="rank")],
    whole=[sound("ice up", on="by")])
row("Splinterfrost", "Frost Bolt", "For an instant it stands in one great crystal. That breaks, and shards as long as an arm fly from it into everyone beside it.",
    {"travel": 240}, on=[("HARM", [shot("splinter", from_="struck", ms=260, at=-240), hit(ICE)]), ("ILLS_END", [sound("ice down"), hit(P+"Ice_Breaks", at=-200), jolt(1.4), ground("ice", stays="round")])])
row("Slow Fuse", "Explosion", "A round iron bomb sits on one enemy and swells at each hit it takes, until fire shows in its seams. Then one blast goes off from that body.",
    {"reach": "drop", "windup": 300, "travel": 200, "hits": 260, "spread": [0, 110, 110, 110, 110], "recoil": 440, "linger": 260, "settle": 600, "lay": {"reach": "none", "windup": 400, "travel": 0, "hits": 100, "recoil": 0, "linger": 500, "settle": 600}},
    lay=[sound("fuse", on="by", at=400), shot("bomb", "arc", ms=420)], fly=[], hit=[jolt(1.8, 200)], whole=[sound("burst", on="by"), ground("burnt", "around", on="first", stays="fight")],
    holds=[H("cast", "worn", "bomb", on="target", count="told")])
row("Up in Flames", "Explosion", "First each burning enemy goes up by itself, a jet of fire out of teeth of black rock. Then the great blast.",
    {"windup": 600, "travel": 300}, on=[("BURNS", [hit(P+"Geyser"), jolt(1, 66)]), ("HARM", [mote("fire", from_="struck", ms=200, at=-160), hit(FIRE)])], whole=[ground("scorch", on="foes", stays="round")])
row("Heads or Tails", "Explosion", "Two great coins of fire turn through the air: a sun, all heads, at their front rank, and a flame in blue, all tails, at their back.",
    {"reach": "shot", "windup": 500, "travel": 480}, die="split", fly=[shot("heads", "arc", on="front", ms=480), shot("tails", "arc", on="behind", ms=480, at=-60)])
row("Obsidian Wall", "Lava Wave", "The lava stops before your band and stands as stakes of black glass that point at them, fire still at their feet. Each blow breaks a stand of them.",
    holds=[H("wall", "guest", "glass", on="band", where="before", count="n")], on=[("COUNTS", [hit(EARTH)])],
    whole=[sound("wall up", on="by", at=200)])
row("Ashfall", "Lava Wave", "A black cloud with embers in it stands over their side; ash comes down out of it and turns the ground and the bodies grey.",
    whole=[ground("ash", "side", stays="round"), L("guest", "ash cloud", on="front", where="over", stays="round")], holds=[H("mark clumsy", "worn", "ash"), H("mark clumsy", "body", "plain", where="tint")])
# what a Trophy takes from whom it fells: the names the rules give them (growth.json, trophies) and what flies to his hand for each (casts6.trophies)
TROPHIES = [("Grave Grip", "grip"), ("Numbing Claw", "claw"), ("Pack Fang", "fang"), ("Wild Tusk", "tusk"), ("Bone Quiver", "bone"), ("Witch's Rattle", "rattle"), ("Bursting Hide", "hide"), ("Chief's Rage", "crown")]
# whose colours borrowed arrows wear: the element of the last spell the band cast
BORROWED = [("arrow", "plain"), ("burning arrow", "fire"), ("frosted arrow", "ice"), ("copper arrow", "storm"), ("lit arrow", "light"), ("flint arrow", "earth"), ("void arrow", "void")]
row("Lava Wolf", "Lava Wave", "A wolf of fire climbs out of the lava, stands by your front rank and bites for three turns.",
    holds=[H("beast", "guest", "ember wolf", on="band", where="front")], on=[("STRIKES", [sound("ember wolf", on="by"), hit(BITE, at=300)])],
    whole=[sound("ember wolf", on="by", at=300)])
row("Landslide", "Earth Armor", "Broad slabs of rock circle the ally. When they break, boulders bound over the ground into the enemy's front rank and lie there.",
    holds=[H("shield", "worn", "slabs")], on=[("SHIELD_BURSTS", [sound("wall down"), hit(EARTH), ground("broken", "front", on="front", stays="round", at=200)]), ("HARM", [shot("boulder", "bounds", from_="struck", n=2, ms=420, at=-400), hit(EARTH), jolt(1.2)])])
row("Standing Stones", "Earth Armor", "A tall standing stone with moss on its head comes up out of the ground before each of your heroes, a spiral cut in it that glows.",
    holds=[H("shield", "worn", "menhir")],
    hit=[sound("wall up", on="by")])
row("Stone Fists", "Earth Armor", "Two fists of rock, each as large as a chest, hang at the ally's sides and punch the air, and each of its blows cracks the ground.",
    holds=[H("shield", "worn", "fists"), H("shield", "worn", "stone hands")], on=[("STATUS", [hit(EARTH), ground("cracked", stays="round"), jolt(1.2)])],
    hit=[sound("wall up", on="by")])
row("Sinkhole", "Black Hole", "The ground falls in before their front rank and the ones at the back are dragged to it along the floor.",
    {"element": "earth"}, fly=[ground("pit", "before", on="front", stays="round")], on=[("MOVED", [move("dragged", ms=520)])],
    whole=[sound("hole", on="by")])
row("Hungry Dark", "Black Hole", "The light goes, and a mouth full of teeth opens in the ground under them. It closes on whoever is nearly dead, who is gone with no fall.",
    {"element": "arcane"}, gather=[sound("dark", on="by"), beat(1100)], fly=[L("guest", "maw", on="front", where="over", stays="1700")], on=[("SWALLOWED", [sound("swallow"), mote("mana", from_="target", on="front", n=4), hit(P+"Kill")])])
row("Weightless", "Black Hole", "Every enemy rises off the ground and hangs there, turning, until its turn is over.",
    {"element": "wind"}, holds=[H("mark float", "move", where="lifted", size=1.5), H("mark clumsy", "move", where="lifted", size=0.5)],
    whole=[sound("float", on="by")])
row("Endless Fire", "Inferno", "The flames on them turn deep red and never go out.",
    {"windup": 900, "travel": 500, "hits": 900, "spread": [0, 350, 700, 700, 700], "linger": 500, "settle": 600}, holds=[H("endless burn", "worn", "deep burn")])
row("Home Fire", "Inferno", "A cottage no larger than a head, its windows lit, stands over whoever burns. Each time it burns them, a small warm flame flies from it to one of yours.",
    {"windup": 900, "travel": 500, "hits": 900, "spread": [0, 350, 700, 700, 700], "linger": 500, "settle": 600}, holds=[H("mark hearth", "worn", "hearth")], on=[("MENDED", [mote("fire", from_="turn", ms=420, at=-300), hit(HEAL_SMALL)])])
row("Ablaze", "Inferno", "The Mage herself stands in flames for three turns, and every spell of hers lands twice.",
    {"windup": 900, "travel": 500, "hits": 900, "spread": [0, 350, 700, 700, 700], "linger": 500, "settle": 600}, gather=[ground("burnt", "around", on="by", stays="round")],
    holds=[H("ablaze", "worn", "burn", on="by"), H("ablaze", "body", "fire", on="by", where="tint")])
# ------------------------------------------------------------------ Warrior
row("Avalanche", "Heavy Blow", "The one he fells tears a furrow along its rank, and boulders bound from it over the next one and the next.",
    {"windup": 450}, on=[("HARM", [ground("furrow", "line", from_="struck", stays="fight"), shot("boulder", "bounds", from_="struck", n=3, ms=360, at=-340), hit(EARTH), jolt(1.4)])])
row("Coiled Blow", "Heavy Blow", "He goes down on one knee and glows, his die open over him, and climbs turn by turn. Then one leap out of the dark and a crater.",
    {"reach": "leap", "windup": 300, "travel": 420, "recoil": 440, "linger": 200, "settle": 600, "lay": {"reach": "none", "windup": 500, "travel": 0, "hits": 100, "recoil": 0, "linger": 500, "settle": 600}},
    fly=[sound("leap", on="by")], hit=[ground("crater", stays="fight"), jolt(2.2, 266)], holds=[H("coil", "body", "fire", on="by", where="tint"), H("coil", "body", "kneel", on="by", where="pose"), H("coil", "worn", "die", on="by", count="n")], on=[("BLOW_FALLS", [sound("dark"), beat(500)])],
    lay=[sound("fuse", on="by", at=250)],
    whole=[sound("burst", on="by")])
row("Rodeo", "Heavy Blow", "He leaps in a high arc over their front rank and lands on the shoulders of any one of them.",
    {"reach": "mounts", "windup": 300, "travel": 620, "hits": 620, "recoil": 420}, fly=[sound("leap", on="by")], hit=[L("clip", "kneel", on="by", ms=600), jolt(1.4), ground("blown", stays="round")], holds=[H("mark clumsy", "worn", "dizzy")])
row("Whirlwind", "Cleave", "Blades of steel run round him in a ring as he spins, and spins again for as long as the next die beats the last. The ring swept into the ground is wider for each spin.",
    gap=330, fly=[sound("spin", on="by"), move("spins", on="by", ms=300), hit(P+"Steel_Whirl", on="by")], whole=[ground("swept", "around", on="first", count="throws", stays="fight")], on=[("SPINS", [sound("spin", n=2)]), ("SPIN_STOPS", [L("clip", "guard", on="by")])])
row("Red Harvest", "Cleave", "A red thread is pulled out of each enemy he hits and closes a wound of the hero it had hurt.",
    on=[("MENDED", [L("link", "red thread", from_="other", stays="700", kin="wound"), mote("blood", from_="other", n=2, kin="wound"), hit(HEAL_BLOOD, at=260)])], hit=[worn("petals", stays="round")])
row("Cross Cut", "Cleave", "Two swings, one after the other, cross on one body: an X of light stands on it and bursts, and a scorched one stays on the ground.",
    {"travel": 500, "hits": 100, "recoil": 300, "linger": 150, "settle": 600, **lands(BLADE)}, gap=350, whole=[hit(P+"Cross_X", on="first"), ground("cross", on="first", stays="fight"), jolt(1.4)])
row("Clash", "Shatter", "Two dice meet over two locked blades, his and its. The ground between them splits and stays split.",
    {"windup": 600, "travel": 500}, gather=[sound("wall down", on="by", at=250), ground("split", "line", from_="by", at=250, stays="fight")], on=[("CONTEST", [worn("die", on="by", count="n", stays="1100"), worn("die", count="m", stays="1100"), jolt(1.6, 200), hit(STORM), move("knockback", on="by", kin="lost", at=200, ms=300)])])
row("Broken Die", "Shatter", "Its die, split down the middle through its twenty, hangs over its head while its high rolls are lost, and splinters lie at its feet.",
    holds=[H("mark cracked", "worn", "cracked die"), H("mark cracked", "ground", "cracked", where="spot")])
row("Breaking Point", "Shatter", "Everything that clings to it bursts one after another, each in its own colour with a number of its own.",
    gap=190, on=[("ILL_BREAKS", [hit(FIRE, kin="burn"), hit(ICE, kin="chill"), hit(STORM, kin="buffet"), hit(EARTH, kin="stagger"), hit(LIGHT, kin="dazzle"), jolt(1.2, 66)])])
row("War Banner", "Rally", "He drives a banner into the ground. It stands beside the band and is taller each turn.",
    holds=[H("banner", "guest", "banner", on="by", where="beside", count="n"), H("banner", "ground", "cracked", on="by", where="beside")],
    hit=[sound("banner", on="by")])
row("Battle Cry", "Rally", "A great horn comes up over him and is blown at them, and every other hero strikes, one right after another.",
    {"windup": 350, "linger": 100, "settle": 600}, gap=350, gather=[hit(P+"War_Horn", on="by")], hit=[ground("burnt", "around", on="by", stays="round"), jolt(1.4, 200)])
row("One Die", "Rally", "One great die lies before the band with its number up. Whoever uses it takes it from there.",
    holds=[H("die", "guest", "great die", on="by", where="middle", count="n")], on=[("DIE_TAKEN", [mote("light", from_="by", n=3)])],
    hit=[sound("great die", on="by")])
row("Thunderclap", "Sunder", "Lightning stands between the body he strikes and every enemy that burns, freezes or reels, and leaves scorch marks.",
    lands(STORM), hit=[sound("thunder", on="by"), ground("scorch", stays="fight"), jolt(1.4)], beside=[L("link", "arc", from_="first", stays="650", at=-140), ground("scorch", stays="fight")])
row("Stolen Thunder", "Sunder", "A bolt of lightning, caught in a cage of copper, hangs at his side until he uses the blow he took.",
    lands(STORM), holds=[H("loot", "worn", "captured bolt")], on=[("STOLEN", [mote("storm", on="by", from_="target", n=5), hit(STORM)])])
row("Crackplate", "Sunder", "A slab of its armour comes off, flies to him and stays on his shoulder, one more for each hit.",
    lands(EARTH), holds=[H("plates", "worn", "plates", count="n"), H("bared", "worn", "bared", count="n")], on=[("PLATE", [mote("slab", on="by", from_="target"), jolt(1.2)])])
row("Trophy", "Execute", "The light goes for a moment. Something of the one he felled flies into his hand.",
    {"windup": 700, "linger": 300, "settle": 600}, gather=[sound("dark", on="by"), beat(1300)], on=[("TROPHY", [sound("coin", at=820)] + [mote(word, from_="other", ms=900, kin=name) for name, word in TROPHIES])])
row("Old Wounds", "Execute", "Five cuts open across the one body, one after another, in the colours of those who gave them, burn together, and burst.",
    {"windup": 700, "linger": 400, "settle": 600, **lands("none")}, on=[("HARM", [hit(P+"Old_Wounds", at=-600), mote("blood", on="by", from_="target", n=6), jolt(2.4, 266)])])
row("Dread", "Execute", "A horned shade as high as a house rises out of the one he fells and roars at the others, and a die rolls over each. Who rolls low turns round and runs away.",
    {"windup": 700, "linger": 300, "settle": 600}, gather=[sound("dark", on="by"), beat(1100)], kill=[hit(P+"Dread", at=160)], on=[("DARES", [L("clip", "hurt"), worn("die", count="n", stays="1100"), mote("mana", from_="struck")])])
# ------------------------------------------------------------------ Healer
row("Firefly", "Mend", "A small light stays over the band and darts to the most hurt at each of her turns.",
    holds=[H("cast", "guest", "firefly", on="by", where="over", count="turns")], on=[("COMES_AGAIN", [sound("firefly"), mote("light", ms=420)]), ("MENDED", [hit(HEAL_LIGHT, at=200)])],
    hit=[sound("firefly", on="by")])
row("High Hopes", "Mend", "A die rolls for the mend, and that light streams to the ally in many small motes.",
    lands("none"), on=[("MEND_ROLL", [worn("die", on="by", count="n", stays="1000")]), ("MENDED", [mote("light", n=8, ms=420, at=-260), hit(HEAL_BIG)])])
row("Undo", "Mend", "The blow runs backwards: the red drops fly out of the enemy and back into the wound, and a clock of light turns back round the body.",
    lands("none"), on=[("MENDED", [sound("undo", at=-240), mote("blood", from_="front", n=6, ms=360, at=-260), hit(UNDO)]), ("STANDS_UP", [sound("undo"), mote("blood", from_="front", n=6, ms=360)])])
row("Change of Heart", "Smite", "A heart hangs over its head and turns: red on one side, gold on the other, until it has struck its own.",
    holds=[H("mark turncoat", "worn", "turned")], on=[("TURNS_ON", [move("spins", ms=400)])])
row("Lantern", "Smite", "A small lantern hangs over it, and each blow knocks a drop of light out of it to the one who struck.",
    holds=[H("lantern", "worn", "lantern", on="target")], on=[("MENDED", [mote("light", from_="struck", n=2), hit(HEAL_LIGHT, at=300)])])
row("Reckoning", "Smite", "Lights rise from every one of the band and fall on it together as one column.",
    {"reach": "drop", "windup": 600, "travel": 300, "recoil": 440, **lands("none")}, gather=[mote("light", from_="band", n=2, ms=500)], fly=[sound("sun", on="by"), hit(P+"Sun_Falls", at=170)], hit=[ground("bloom", stays="round"), jolt(1.8, 200)])
row("Even Hands", "Circle", "A pair of golden scales hangs over the band and tips until it is level, threads of light join them, and all their health stands alike.",
    on=[("EVENED", [L("guest", "scales", on="by", where="over", stays="1800"), L("link", "thread", on="band", from_="next", stays="900"), mote("light", on="band", from_="next", n=2)])])
row("Ripple", "Circle", "A round wave of green light sets out from her feet and runs over the whole field, under friend and foe, and a second one after it.",
    gap=420, hit=[hit(P+"Ripple", on="by", at=-60), ground("hop", on="by", stays="700")], fly=[ground("hop", "side", size=1.7, on="front", stays="700")])
row("Sunny Spot", "Circle", "The ground of one rank turns to warm light, and sunflowers as high as a man stand in it for three turns.",
    holds=[H("light", "ground", "light", where="rank"), H("light", "guest", "sunflowers", where="near")])
row("Not Yet", "Ward", "A great hourglass hangs over the one she keeps, and every blow lies down in it as a layer of red sand. Then it tips, and they fall in together, or drop away.",
    holds=[H("mark waits", "worn", "hourglass", count="n")], on=[("WOUND_WAITS", [jolt(0.8)]), ("WOUNDS_LAND", [hit(BLUNT), jolt(1.6, 200)]), ("WOUNDS_GONE", [hit(HEAL_SMALL)])])
row("Soak", "Ward", "The shield is water in bronze, a drop on each plate: what strikes it is drunk up and runs into the body as light.",
    holds=[H("shield", "worn", "soak")], on=[("MENDED", [mote("light", from_="struck", n=4, ms=300, kin="soak"), hit(HEAL_LIGHT, at=200)])])
row("Brave Face", "Ward", "A lion's mane of gold stands round the head of the one she shields, and the shields have a face too.",
    holds=[H("shield", "worn", "face"), H("shield", "worn", "lion")])
row("Truce", "Sanctuary", "A pale ring lies round each enemy that is left alone, and breaks when it is hurt.",
    holds=[H("haven", "ground", "bloom", on="by", where="spot")], on=[("HOLDS_BACK", [ground("calm", "around", stays="turn")])])
row("Veil", "Sanctuary", "Mist stands round one rank until only outlines are left of it.",
    holds=[H("veil", "worn", "mist", on="ranked"), H("veil", "ground", "wet", on="band", where="rank")])
row("Shared Burden", "Sanctuary", "A golden chain joins the band for as long as it holds, and a blow runs along it to all.",
    holds=[H("shared", "link", "chain", on="all", from_="chain")], on=[("SPLIT", [mote("light", on="band", from_="target", ms=220)])])
row("Undying Light", "Revival", "A sun stands over the band. Who comes to the last of their health burns gold and stays up.",
    {"windup": 900, "linger": 700, "settle": 600}, holds=[H("undying", "guest", "sun", on="by", where="over")], on=[("CAUGHT", [hit(RISE), jolt(1)])],
    hit=[sound("sun", on="by")])
row("New Friend", "Revival", "The last one that fell gets up again and stands with your band.",
    {"windup": 900, "linger": 700, "settle": 600}, holds=[H("beast", "guest", on="band", where="front")])
# (no beat of dark in it: at midnight the place's own lamps colour the whole ground, green, yellow and blue: seen in his game, Dec 24; and all of its light is one gold)
row("Noon", "Revival", "The light goes up from the band, it is noon for a moment, and it comes down on every enemy.",
    {"windup": 900, "linger": 300, "settle": 600, "effects": {"gather": "Rpg_Cast_Light", "land": HEAL_LIGHT}}, gap=500, gather=[sound("sun", on="by", at=400), mote("light", from_="band", n=3, ms=620, at=120), hour(12, at=350, ms=1100)], fly=[hit(P+"Sun_Falls")], on=[("MENDED", [hit(HEAL_LIGHT)])])
# ------------------------------------------------------------------ Tank
row("Battering Ram", "Shield Bash", "A ram's head of bronze bursts out of his shield. It flies over its friends' heads and lands on its back behind them, and has to walk home.",
    lands("none"), hit=[hit(P+"Ram_Head", at=-110), ground("blown", stays="round"), jolt(1.8, 200)], on=[("MOVED", [move("thrown", ms=560)])])
row("Body Shield", "Shield Bash", "He drags it before him and holds it there until the next blow lands on it.",
    holds=[H("held", "move", on="target", where="held", ms=420)], on=[("IN_THE_WAY", [jolt(1.4)])])
row("Shield Throw", "Shield Bash", "The shield itself flies: to one enemy, past a friend, on to the next, and back to his arm.",
    {"reach": "shot", "travel": 300, "hits": 80, "recoil": 300, "linger": 300, "settle": 600}, gap=360, fly=[sound("shield flies", on="by"), shot("shield", "curve", from_="struck", ms=300)], whole=[sound("shield flies", on="by", at=120), shot("shield", "curve", on="by", from_="struck", ms=320, at=120)],
    on=[("SHIELDED", [mote("slab", from_="struck", ms=240)])])
row("Red Rag", "Taunt", "He shakes a great red cloth beside him, and they all run at him at once, one right after another.",
    {"windup": 350, "linger": 0, "settle": 600, **lands(TAUNT)}, gap=300, hit=[worn("red rag", on="by", stays="2400"), ground("swept", "around", on="by", stays="round")])
row("Laughing Stock", "Taunt", "He wears a jester's cap with bells. Whoever swings at him and misses spins round and stands there dizzy.",
    lands(TAUNT), holds=[H("mark jeer", "worn", "jester")], hit=[ground("bloom", "around", on="by", stays="round"), jolt(1)], on=[("STATUS", [move("spins", ms=400), hit(EARTH)])])
row("Leap Behind", "Taunt", "He vaults over their heads and stands behind them, and they turn their backs to the band.",
    on=[("RUNS_OUT", [sound("leap"), move("behind", from_="front", ms=700)]), ("RUNS_HOME", [sound("leap"), move("back", ms=600)])], hit=[jolt(1)])
row("Beat That", "Bulwark", "The last die thrown at him glows on his shield, and each new one has to beat it.",
    holds=[H("shut to him", "worn", "die", on="by", count="face")], on=[("COUNTS", [hit(GUARD, on="by")])])
row("Living Stone", "Bulwark", "Stone grows up his body, a row more each turn, until it is broken off.",
    holds=[H("shield", "worn", "stoneskin", count="n")], on=[("SHIELD_GROWS", [jolt(0.8)])],
    hit=[sound("wall up", on="by")])
row("Wide Shield", "Bulwark", "One great shield of light stands before the whole band and cracks with each blow.",
    holds=[H("pool", "guest", "great shield", on="band", where="before", count="left")], on=[("COUNTS", [jolt(1)])])
row("Tremor", "Slam", "The ground rolls: one row of earth after another is thrown up under both their ranks, as a wave runs.",
    fly=[ground("hop", "side", size=1.7, on="front", stays="900"), hit(P+"Earth_Rolls", on="front")], hit=[jolt(1.4, 200)],
    whole=[sound("hole", on="by")])
row("Upheaval", "Slam", "One great slab of ground tips up under them. Their front rank slides to the back and their back rank to the front.",
    fly=[ground("sink", "side", on="front", stays="900"), hit(P+"Slab_Tips")], on=[("MOVED", [move("dragged", ms=600)]), ("STANDS_IN", [move("dragged", ms=600)])], hit=[jolt(1.6, 200)],
    whole=[sound("hole", on="by")])
row("Broken Ground", "Slam", "The blocks under their front rank crack and sink and stay so for three turns.",
    holds=[H("broken", "ground", "broken", where="rank")], on=[("LOSES_TURN", [move("slips", ms=900), hit(EARTH)])],
    whole=[sound("hole", on="by")])
row("Unbroken Line", "Hold the Line", "Three great stone heads stand side by side before the band, their eyes alight, and his die over him, until a die beats it.",
    holds=[H("wall of faces", "guest", "stone faces", on="band", where="before"), H("wall of faces", "worn", "die", on="by", count="face")], on=[("WALL_BEATEN", [sound("wall down"), jolt(1.8, 200), mote("stone", on="band", n=2)])],
    hit=[sound("wall up", on="by")])
row("Answer in Kind", "Hold the Line", "A hedge of briars with red roses grows up before the band, and thorns stand round every hero: whoever breaks on them is struck back at once.",
    holds=[H("wall of faces", "guest", "briars", on="band", where="before"), H("answer", "worn", "thorns", on="all")],
    hit=[sound("wall up", on="by")])
row("Through Me", "Hold the Line", "A great red magnet stands over him alone, and every blow bends in to him.",
    holds=[H("shut to him", "ground", "bricks", on="by", where="across"), H("behind_me", "worn", "magnet", on="by")], on=[("TAKES_ALONE", [hit(GUARD)])],
    hit=[sound("wall up", on="by")])
row("Fortress", "Bastion", "A tower of stone stands round him, and each turn rows of it crumble away.",
    {"windup": 800, "linger": 600, "settle": 600}, holds=[H("shut to him", "ground", "tower", on="by", where="around", count="n")],
    hit=[sound("wall up", on="by")])
row("Falling Wall", "Bastion", "One high wall stands before him for a round. Then it tips forward and comes down on their front rank.",
    {"windup": 800, "linger": 600, "settle": 600}, holds=[H("shut to him", "ground", "bricks", on="band", where="before", count="n")], on=[("HARM", [sound("wall down"), hit(P+"Wall_Falls", on="front", at=-450), hit(EARTH), jolt(2, 200), ground("broken", "front", stays="round")])],
    hit=[sound("wall up", on="by")])
row("Giant", "Bastion", "He grows to twice his size and stays so for three turns.",
    {"windup": 800, "linger": 600, "settle": 600}, holds=[H("giant", "body", on="by", where="grow", size=1.7), H("shut to him", "ground", "cracked", on="by", where="around")], hit=[sound("giant", on="by"), jolt(1.8, 266)])
# ------------------------------------------------------------------ Ranger
row("Bullseye", "Aimed Shot", "A painted target of three rings hangs on the enemy, and each shot takes the outer ring away.",
    {"travel": 300}, holds=[H("rings", "worn", "target", count="n")])
row("Long Shot", "Aimed Shot", "A long draw, and the die is half gold, half black. It hits like a line of light, or it flies over its head.",
    {"windup": 700, "travel": 260, "recoil": 440, "linger": 200, "settle": 600}, die="half", fly=[shot("arrow", size=1.7, ms=260)], crit=[L("link", "thread", from_="by", stays="450"), jolt(1.8, 200)], miss=[shot("arrow", "over", size=1.7, ms=400)])
row("Ricochet", "Aimed Shot", "A shot that fails springs off the armour and turns in the air to the next one, with a new die.",
    {"travel": 300, "hits": 80, "recoil": 300, "linger": 200, "settle": 600}, gap=380, fly=[shot("arrow", "low", from_="struck", ms=300)], miss=[hit(STORM)])
row("Harpoon", "Pinning Shot", "A barbed iron with a rope flies out. The rope goes tight, and the body slides through its own front line to within reach.",
    {"travel": 300}, fly=[shot("harpoon", ms=300)], hit=[sound("rope", on="by"), L("link", "rope", from_="by", stays="turn")], on=[("MOVED", [move("dragged", ms=620)])])
row("Pitfall", "Pinning Shot", "She shoots the ground: a pit opens before the band and is covered over with branches, and a haunch of roast meat lies on them. The first to charge drops in.",
    lands("none"), lay=[], hit=[sound("hole", on="by"), shot("arrow", "arc", on="guard", ms=250), ground("pit", "before", on="guard", stays="400")], holds=[H("snare", "ground", "cover", on="band", where="before"), H("snare", "guest", "bait", on="band", where="before")],
    on=[("FALLS_IN", [sound("swallow"), move("pit", ms=1500, at=-260), ground("pit", "before", on="guard", stays="1300", at=-120), jolt(1.4)])])
row("Dead Last", "Pinning Shot", "A snail as large as a hat sits on its head for the rest of the fight, and its place in the order is the last.",
    {"travel": 300}, holds=[H("mark nailed", "worn", "snail"), H("mark nailed", "worn", "nail")])
row("Long Rain", "Arrow Rain", "The arrows stand in the ground under the rank, more of them each turn it rains.",
    {"reach": "drop", "travel": 300}, fly=[sound("rain", on="by"), shot("arrow", "sky", n=3, ms=300)], holds=[H("cast", "guest", "standing arrows", where="rank", count="aged")])
row("Borrowed Fire", "Arrow Rain", "The arrows leave the bow in the colour of the last spell the band cast, and land as that.",
    {"reach": "drop", "travel": 300}, fly=[sound("rain", on="by")] + [shot(look, "sky", n=2, ms=300, kin=kin) for look, kin in BORROWED],
    on=[("BORROWS", [mote("fire", on="by", from_="other", n=3, kin="fire"), mote("mana", on="by", from_="other", n=3, kin="ice"), mote("storm", on="by", from_="other", n=3, kin="storm"), mote("light", on="by", from_="other", n=3, kin="light"), mote("stone", on="by", from_="other", n=3, kin="earth"), mote("mana", on="by", from_="other", n=3, kin="void")])])
row("Pincushion", "Arrow Rain", "Every arrow goes into one body, one after another, and they stay in it.",
    {"template": "bolt", "reach": "shot", "element": "plain", "windup": 400, "travel": 420, "hits": 100, "recoil": 440, "linger": 200, "settle": 600}, fly=[shot("arrow", "arc", n=6, ms=420)], holds=[H("arrows", "worn", "pins", count="n")])
row("Pack Hunt", "Quarry", "A red ribbon is tied to the quarry. Each time a friend hits it, her arrow follows at once.",
    gap=280, holds=[H("quarry pack", "worn", "ribbon")])
row("Blood Trail", "Quarry", "The quarry drips, and each blow at it sends a blue thread back to the one who struck.",
    holds=[H("quarry trail", "worn", "trail")], on=[("MANA", [mote("mana", from_="struck", n=4), hit(MANA, at=300)])])
row("Bounty", "Quarry", "A gold coin turns over the quarry and flies to whoever fells it.",
    holds=[H("quarry bounty", "worn", "coin")], on=[("FLIP_BACK", [sound("coin", at=500), mote("coin", from_="struck", ms=560), hit(FLIP, at=500)])])
row("There and Back", "Piercing Shot", "A great curved blade of wood and steel spins through them, turns round behind and comes back through them to her hand.",
    {"travel": 300, "hits": 160, "spread": [0, 90, 90, 90], "recoil": 300, "linger": 200, "settle": 600}, gap=460, fly=[shot("boomerang", "through", ms=300)], on=[("BACK", [shot("boomerang", "back", on="by", from_="struck", ms=600)])])
row("Skewer", "Piercing Shot", "One long shaft goes through two bodies and stays. When one is struck, both jerk.",
    {"travel": 360}, fly=[shot("long shaft", "through", ms=360)], holds=[H("link", "link", "shaft", on="target")], on=[("HARM", [hit(ARROW, kin="link"), mote("blood", from_="struck", ms=200, kin="link", at=-160)])])
row("Stormshaft", "Piercing Shot", "A shaft of copper crackles in the body until the next blow calls lightning down on its rank.",
    {"travel": 360}, fly=[shot("copper arrow", "through", size=1.25, ms=360)], holds=[H("shaft", "worn", "copper", on="target")],
    on=[("LIGHTNING", [sound("thunder", at=180), beat(420), hit(P+"Sky_Bolt", on="hits", each=70), ground("scorch", "front", on="front", stays="round", at=300)])])
row("Night Watch", "Skyfall", "Night falls for the round and a full moon stands over the band. Whoever steps up is lit by one arrow out of the dark.",
    {"windup": 800, "linger": 500, "settle": 600}, holds=[H("watch", "sky", "hour", on="by", size=19.2), H("watch", "guest", "moon", on="by", where="over")], lay=[shot("lit arrow", "up", on="by", ms=620)], fly=[shot("lit arrow", size=1.3, ms=260)], on=[("WATCHED", [hit(LIGHT)])],
    gather=[sound("dark", on="by")])
row("Every Arrow", "Skyfall", "A whole sky of arrows hangs over them, points down, and falls, and every arrow that already stands in a body strikes again.",
    {"windup": 900, "travel": 400, "hits": 900, "spread": [0, 300, 600, 600, 600], "linger": 300, "settle": 600}, gather=[sound("dark", on="by"), beat(1000), L("guest", "arrow sky", on="front", where="over", stays="1000")], fly=[sound("rain", on="by"), shot("arrow", "sky", n=2, ms=400)], on=[("HARM", [hit(ARROW), hit(CRIT)])], holds=[H("arrows", "worn", "pins", count="n")])

# what stands there by itself needs no ring of light at the cast
NORING = ("Landslide", "Standing Stones", "Stone Fists", "Red Rag", "Laughing Stock", "Leap Behind", "Beat That", "Living Stone", "Wide Shield", "Unbroken Line", "Answer in Kind", "Through Me", "Fortress", "Falling Wall", "Giant", "Not Yet", "Brave Face", "Truce", "Veil", "Shared Burden")
for n in NORING:
    r = rows[n]; plan = r.get("plan", D()); plan = dict(plan); plan.setdefault("effects", {"land": "none"})
    d = D([("of", r["of"]), ("tells", r["tells"]), ("plan", plan)]); d.update((k, v) for k, v in r.items() if k not in d); rows[n] = d

# ------------------------------------------------------------------ what goes for all of them
base = json.load(open(os.path.join(REPO, "tools", "forms_rpg.json")), object_pairs_hook=D)
base["kinds"].update([("MOVED", [move("thrown", ms=520)]), ("STANDS_IN", [move("steps", ms=450)]), ("STEPS_BACK", [move("steps", ms=450)]), ("WALKS_BACK", [move("walks", ms=700)]), ("RUNS_OUT", [move("out", ms=700)]), ("RUNS_HOME", [move("back", ms=600)]),
    ("SLIPS", [move("slips", ms=900), ground("ice", stays="1200")]), ("FALLS_IN", [move("pit", ms=1500, at=-260), ground("pit", "before", on="guard", stays="1300", at=-120)])])

# ------------------------------------------------------------------ the cards whose event alone says too little
cards = D()
def card(name, **k):
    d = D()
    for s in("holds",):
        if s in k: d[s] = k.pop(s)
    if "on" in k: d["on"] = D(k.pop("on"))
    assert not k; cards[name] = d
card("Aftershock", holds=[H("cast", "ground", "cracked", where="spot")], on=[("LANDS", [jolt(1.2), ground("hop", stays="600")])])
card("Loose Stones", holds=[H("stones", "worn", "stone")], on=[("STONES_FLY", [mote("stone", on="target", from_="by", n=2)])])
card("Frozen Die", on=[("DIE_HELD", [hit(ICE)])])
card("Barbed Heads", holds=[H("mark barb", "worn", "thorns")])
card("Steam Burst", on=[("MOVED", [move("thrown", ms=520), hit(STORM)])])
card("Spreading Fire", on=[("BURN_JUMPS", [mote("fire", from_="other", n=2)])])
card("Twin Flame", on=[("EXTRA", [hit(FIRE, on="by")])])
card("Lucky Number", on=[("NUMBER", [hit(DIE)]), ("LUCKY", [hit(KEEN, on="by")])])
card("Radiance", on=[("MENDED", [mote("light", n=2), hit(HEAL_LIGHT, at=200)])])
card("Shared Grit", on=[("MENDED", [mote("light", n=1), hit(HEAL_LIGHT, at=200)])])
card("Rainbow", on=[("MENDED", [mote("light", n=1), hit(HEAL_LIGHT, at=200)])])

# ------------------------------------------------------------------ what flies, who stands there, what hangs between two
def S(model, clip=None, painted=False, size=1, turns=0):
    d = D([("model", model)])
    if clip: d["clip"] = clip
    if painted: d["painted"] = True
    if size != 1: d["size"] = size
    if turns: d["turns"] = turns
    return d
def paint(name, size=1, turns=0): return S(name, "Loop", True, size, turns)
ARROWS = [("arrow", ""), ("burning arrow", "_Fire"), ("frosted arrow", "_Ice"), ("copper arrow", "_Storm"), ("lit arrow", "_Light"), ("flint arrow", "_Earth"), ("void arrow", "_Void"), ("arcane arrow", "_Arcane"), ("long shaft", "_Long")]
# (Dec 24) what flies is ours: design/render/casts6.py; whoever sends it off holds it before that (stage/Casts.held)
SHOTS = [(word, S("Rpg_Cast_Arrow" + look, "Fly")) for word, look in ARROWS] + [("fireball", S("Rpg_Cast_Fire", "Fly")), ("hawk", D([*S("Rpg_Guest_Fire_Hawk", "Fly").items(), ("sits", [0.38, 0.05, 0.42])])), ("bomb", S("Rpg_Cast_Bomb", "Fly")), ("rock", S("Rpg_Shot_Rock", "Fly", size=1.25)), ("boulder", S("Rpg_Shot_Boulder", "Fly", size=1.3)), ("wasp", S("Rpg_Shot_Wasp", "Fly", size=1.1)), ("heads", S("Rpg_Shot_Heads", "Fly")), ("tails", S("Rpg_Shot_Tails", "Fly")),
         ("harpoon", S("Rpg_Shot_Harpoon", "Fly")), ("splinter", S("Rpg_Shot_Splinter", "Fly")), ("boomerang", S("Rpg_Shot_Boomerang", "Fly", size=1.1)), ("shield", S("Rpg_Cast_Shield", "Fly"))]
def G(model, size=1, clips=None, up=0, **k):
    d = D([("model", model)])
    if size != 1: d["size"] = size
    if up: d["up"] = up
    if clips: d["clips"] = D(clips)
    d.update(k); return d
OURS = [("comes", "On"), ("idle", "Loop"), ("goes", "Off")]
GUESTS = [("ember wolf", G("Rpg_Guest_Lava_Wolf", 1, [("comes", "On"), ("idle", "Loop"), ("runs", "Run"), ("strikes", "Bite"), ("goes", "Off")], comes=1000, goes=900, contact=383)),
        ("hawk", G("Rpg_Guest_Fire_Hawk", 1, OURS, comes=1000, goes=600)), ("fallen star", G("Rpg_Guest_Fallen_Star", 1.15, OURS, painted=True, goes=500)), ("maw", G("Rpg_Guest_Maw", 1, OURS, painted=True, comes=400, goes=500)), ("stone faces", G("Rpg_Guest_Stone_Faces", 0.9, OURS, painted=True, comes=800, goes=500)), ("arrow sky", G("Rpg_Guest_Arrow_Sky", 1, OURS, 2.7, painted=True, comes=600, goes=300)), ("glass", G("Rpg_Guest_Glass", 1.3, OURS, painted=True, steps=2, comes=600, goes=400)),
        ("briars", G("Rpg_Guest_Briars", 0.95, OURS, painted=True, comes=700, goes=433)), ("bait", G("Rpg_Guest_Bait", 0.8, OURS, painted=True)),
        ("ash cloud", G("Rpg_Guest_Ash_Cloud", 1, OURS, 3.4, painted=True, comes=700, goes=500)),
        ("scales", G("Rpg_Guest_Scales", 1.1, OURS, 2.5, painted=True, comes=1300)), ("sunflowers", G("Rpg_Guest_Sunflowers", 1, OURS, painted=True, comes=600, goes=400)), ("moon", G("Rpg_Guest_Moon", 0.9, OURS, 3.4, painted=True, comes=800, goes=500)),
        ("banner", G("Rpg_Guest_Banner", 1, OURS, painted=True, grows=0.14)), ("great die", G("Rpg_Guest_Great_Die", 1, OURS, painted=True, steps=20)),
        ("firefly", G("Rpg_Guest_Firefly", 1.6, OURS, 2.7, painted=True, bobs=True)), ("sun", G("Rpg_Guest_Sun", 0.8, OURS, 3.2, painted=True)),
        ("great shield", G("Rpg_Guest_Great_Shield", 1.15, OURS, painted=True, steps=3)), ("standing arrows", G("Rpg_Guest_Standing_Arrows", 1, OURS, painted=True, steps=6))]
# how much room each takes where most of it is, blocks at its model's own size: half its width, half its depth, its foot and its top (read off the models, Dec 24): stage/Extras
# finds it a place where it hides nobody
ROOM = {"fallen star": (0.9, 0.8, 0, 1.2), "stone faces": (0.6, 1.7, 0, 1.6), "glass": (0.8, 1.2, 0, 1.1), "briars": (0.9, 1.2, 0, 1.7), "bait": (0.8, 0.6, 0, 1.5), "ash cloud": (2.0, 0.5, -0.8, 0.8), "scales": (1.4, 0.3, -0.7, 1.0), "sunflowers": (0.8, 0.4, 0, 2.2), "moon": (0.8, 0.3, -0.7, 0.7), "banner": (0.5, 0.1, 0, 2.7), "great die": (0.9, 0.8, 0, 1.6), "firefly": (0.35, 0.3, -0.35, 0.35), "sun": (1.0, 0.3, -1.0, 1.0), "great shield": (1.1, 0.25, 0, 2.5)}
for word, g in GUESTS:
    if word in ROOM: g["box"] = list(ROOM[word])
def line(model, long, size=1.0, sag=0):
    """A line of pieces laid end to end (design/render/last6.py): long: how long one is, texels."""
    d = D([("model", "Rpg_Line_" + model), ("clip", "Loop")])
    if size != 1: d["size"] = size
    d["gap"] = round(long * size / 64.0, 3)
    if sag: d["sag"] = sag
    d["fits"] = True
    return d
LINKS = [("thread", line("Thread", 80)), ("arc", line("Arc", 96, 1.7)), ("red thread", line("Red_Thread", 84, sag=0.15)), ("chain", line("Chain", 72, sag=0.12)), ("rope", line("Rope", 84, sag=0.3)),
       ("shaft", D([("model", "Rpg_Line_Shaft"), ("clip", "Loop"), ("gap", 0.5), ("past", 0.95), ("first", "Rpg_Line_Shaft_Vanes"), ("last", "Rpg_Line_Shaft_Head"), ("near", 0.34)])),
       # (the lands' creatures: the Spider's thread, an Eye's stare and its ray, what feeds Hedera, the Toad's tongue)
       ("silk", line("Silk", 104, sag=0.18)), ("gaze", line("Gaze", 100)), ("void", line("Void", 128)), ("root", line("Root", 88, sag=0.35)), ("tongue", line("Tongue", 88, sag=0.1))]
# Where something that sits on a body has its feet, in parts of the body's height: ahead of its feet, to its near side (the eye's), up. Read
# off the line-ups of Dec 21 with a grid over them, each creature as it stands in its idle: a beast is sat on in the middle of its back, whoever
# has shoulders on the near one, a goblin (mostly head) on its hat. One that hangs over the ground (clips.json "lift") is measured from the ground.
PERCHES = [("Wolf", (-0.02, 0, 0.60)), ("Bear", (-0.15, 0, 0.75)), ("Skeleton Archer", (0.05, 0.18, 0.71)), ("Trork Warrior", (0, 0.20, 0.95)), ("Zombie", (0.02, 0.14, 0.73)), ("Ghoul", (0, 0.15, 0.80)),
           ("Trork Doctor Witch", (0, 0.20, 0.93)), ("Aberrant Brute", (0.07, 0, 0.88)), ("Trork Chieftain", (0.02, 0.21, 0.93)), ("Owl", (0, 0, 0.93)), ("Trork Sentry", (0, 0.20, 0.95)),
           ("Spider", (-0.72, 0, 1.0)), ("Fen Stalker", (0.03, 0.18, 0.67)), ("Mosshorn", (-0.20, 0, 0.78)), ("Root Spirit", (0, 0, 0.78)), ("Hedera", (-0.05, 0.15, 0.58)),
           ("Goblin Scrapper", (0.16, 0, 0.88)), ("Goblin Thief", (0.18, 0, 0.89)), ("Goblin Lobber", (0.14, 0, 0.88)), ("Goblin Miner", (0.06, 0, 0.98)), ("Goblin Guardian", (0.18, 0, 0.93)),
           ("Goblin Burner", (0.20, 0, 0.87)), ("Goblin Mace", (0.12, 0, 1.17)), ("Magma Toad", (0, 0.20, 0.55)), ("Firesteel Golem", (0, 0.30, 0.65)), ("Feastmaster", (0.02, 0.28, 0.64)),
           ("Goblin Food Bearer", (0.16, 0, 0.88)), ("Void Larva", (0, 0, 0.58)), ("Void Crawler", (0.30, 0, 0.80)), ("Voidtaken Goblin", (0.12, 0, 0.91)), ("Void Spectre", (0.05, 0.15, 0.775)),
           ("Void Eye", (0.05, 0, 0.73)), ("Void Necromancer", (-0.06, 0.13, 0.66)), ("Void Tentacle", (0.02, 0, 0.90)), ("Void Fiend", (-0.03, 0.20, 0.68)), ("Voidtaken Bear", (-0.20, 0, 0.75)),
           ("Void Guardian", (0, 0.28, 0.76)), ("Great Void Eye", (0.05, 0, 0.73))]
base["forms"] = rows; base["cards"] = cards
base["shots"] = D([("about", "What flies whole (SHOT cues): the model asset, the clip it plays, painted (a flat painting of ours, turned to the eye), how large, how often it turns about itself on its way; sits: it comes to sit on the body (perches), and its flight ends so far before that place and over it, where the one that sits sets out from, and it leaves it so far over it. The game's own flights are look.json's flight.")]+SHOTS)
base["guests"] = D([("about", "Who stands beside the band, or over it (GUEST cues): the model asset, its size, its clips (comes, idle, runs, strikes, goes), how long it comes and goes and when its strike meets its mark (contact), ms; up: how high over its place; grows: larger for each one more; wanes: smaller as it is used up; steps: idle1, idle2 ... by its number; painted, bobs; box: the room most of it takes, blocks at its model's own size (half its width, half its depth, its foot, its top), so that it is put where it hides nobody. One whose look is = and a creature's name is that creature.")]+GUESTS)
base["perches"] = D([("about", "Where something that sits on a body (a guest's where: perch) has its feet: so far ahead of the body's feet, to its near side and up, in parts of its height. A body that is not named: Forms.perch.")]+[(k, list(v)) for k, v in PERCHES])
base["links"] = D([("about", "The line between two bodies (LINK cues): beads of a model gap blocks apart that hang down sag blocks in the middle; first, last: the models at its two ends; near: how far toward the eye it lies; fits: its pieces are laid end to end, each a little longer or shorter so that they fill the way, and turned as the line hangs.")]+LINKS)


def written(d):
    """The file in the repository's way: a line a row, the lines of a row side by side while they fit."""
    c = lambda x: json.dumps(x, ensure_ascii=False)
    o = ["{", ' "about": '+c(d["about"])+","]
    names = [k for k in d if k != "about"]
    for name in names:
        v, last = d[name], name == names[-1]
        o.append(' "%s": %s'%(name, "[" if isinstance(v, list) else "{"))
        if isinstance(v, list):
            o += ["  "+c(x)+("," if i<len(v)-1 else "") for i, x in enumerate(v)]
            o.append(" ]"+("" if last else ","))
            continue
        ks = list(v)
        for i, k in enumerate(ks):
            x, t = v[k], "," if i<len(ks)-1 else ""
            s = "  "+c(k)+": "+c(x)
            if len(s) <= 230 or not isinstance(x, dict):
                o.append(s+t)
                continue
            o.append("  "+c(k)+": {")
            parts, line = [c(a)+": "+c(x[a]) for a in x], "   "
            for j, p in enumerate(parts):
                p += "," if j<len(parts)-1 else ""
                if len(line)+len(p)>200 and line.strip():
                    o.append(line.rstrip())
                    line = "   "
                line += p+" "
            o.append(line.rstrip()+"}"+t)
        o.append(" }"+("" if last else ","))
    return "\n".join(o+["}"])+"\n"


if __name__ == "__main__":
    text = written(base)
    json.loads(text)
    with open(os.path.join(REPO, "src", "main", "resources", "rpg", "forms.json"), "w", encoding="utf-8") as f:
        f.write(text)
    print(len(rows), "rows,", len(cards), "cards")
