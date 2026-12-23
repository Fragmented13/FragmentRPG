#!/usr/bin/env python3
"""
How long every clip a unit may play lasts, and when it makes contact: src/main/resources/rpg/clip_times.json.

The stage starts an attack so that its contact falls on the hit's own moment (dev.fragment.rpg.stage.Clips), whatever the
clip's length, so it has to know both. This tool reads them from the clips themselves: it poses the skeleton frame by
frame (60 a second) and follows the weapon, the jaw or the paw. It runs in the PC's VM, where the game's files are, reads
them in place and writes only names and numbers:

    python3 clip_times.py <Assets.zip> <folder of ours> [CONTACT.tsv] > clip_times.json

The folder of ours holds the repository's assets/ and src/main/resources/rpg/clips.json (a copy of the two is enough;
heroes.json is read too where there is one). One flat table, keyed by the clip's name as clips.json writes it: Set:Clip
for a clip of an item animation set (creatures' and heroes' alike), Model/Clip for one of a model's own sets, whose names
repeat from model to model. Measured: every clip of the sets below, every clip clips.json and heroes.json name, and the
candidates below. Only the standard library is used. stderr gets the table beside what was seen by eye (SEEN) and, given
the heroes' table (Dec 21: 264 clips on the player's skeleton, worked out on its own), what differs from it.

What the numbers are, in milliseconds at the clip's own speed in its set:
  ms        how long one pass lasts: the clip's frames at 60 a second, over the set's Speed
  loops     it plays on until it is stopped (a model's sets loop unless they say otherwise; an item set's do not)
  contact   for a blow: when the stroke is spent. The part that strikes (by) is the one with the fastest stroke forward or
            down; contact is the frame where that stroke has fallen to half its fastest. For a shot: when the string lets
            go, the start of the last burst after the still draw. For a cast: when the hand or the staff arrives. For a
            howl or a roar: when the head is where it will be. A pose, a hurt, a fall and a rise have none
  still     for a blow: for how long the striking part stands still just before its stroke
  holds     for a loop: nothing on it moves further than a breath (HOLD_PX), so it reads as one held pose
  moving    its set has a second file for a body on the move (ThirdPersonMoving), so the legs run under it
"""
import json
import math
import os
import re
import sys
import zipfile

FPS = 60.0
HOLD_PX = 14            # 64 px are a block

# What the parts that strike are called on the game's rigs; '+n' is a point n px out along the part (a held weapon's head).
PARTS = {
    'Wolf_Black': ['Jaw', 'Snout', 'Head'],
    'Bear_Grizzly': ['R-Hand', 'L-Hand', 'Jaw', 'Head'],
    'Skeleton_Archer': ['L-Attachment', 'R-Hand', 'L-Hand'],
    'Owl_Brown': ['L-Wing', 'R-Wing', 'Head'],
    'Zombie': ['R-Hand', 'L-Hand', 'Jaw', 'Head'],
    'Ghoul': ['R-Hand', 'L-Hand', 'Head'],
    'Zombie_Aberrant_Big': ['L-Hand', 'Jaw', 'Head', 'Belly'],
}
WEAPON = ['R-Attachment+60', 'R-Attachment', 'R-Hand', 'L-Hand', 'Head']       # everyone else holds something

# Which model a set's clips are measured on: the creature they were made for, the player for the rest. The time is the
# clip's, whoever plays it; the model only says which parts there are to follow.
SET_MODEL = {'Wolf_Black_Default': 'Wolf_Black', 'Bear_Grizzly_Default': 'Bear_Grizzly', 'Skeleton_Bow': 'Skeleton_Archer', 'Zombie_Default': 'Zombie',
             'Trork_Battleaxe': 'Trork_Warrior', 'Trork_Axe': 'Trork_Warrior', 'Trork_Sword': 'Trork_Warrior'}

# Sets measured whole: the creatures', then what a hero may hold.
SETS = ['Wolf_Black_Default', 'Bear_Grizzly_Default', 'Skeleton_Bow', 'Zombie_Default', 'Trork_Battleaxe', 'Trork_Axe',
        'Default', 'Item', 'Sword', 'Longsword', 'Battleaxe', 'Axe', 'Mace', 'Club', 'Spear', 'Daggers', 'Shield', 'Bow', 'Shortbow', 'Staff', 'Wand', 'Spellbook']

# What an item set says of moving about is no clip a fight sends.
MOVING = re.compile(r'^(Idle|Walk|Run|Sprint|Step|Crouch|Climb|Mantle|Fly|Fall|Jump|Swim|Fluid|Slide|Glide|Roll|Dash(Forward|Backward|Left|Right)$|SafetyRoll|Mount|Row|Hover|Sit|Sleep)')

# A model's own clips a unit may come to play that clips.json does not name today: the tech notes' lists, by model.
CANDIDATES = {
    'Wolf_Black': 'Idle Alerted Threaten Howl Greet SniffAir Track Sit Laydown Sleep Wake Hurt Death Spawn',
    'Bear_Grizzly': 'Idle Alerted Roar Search Eat Sleep Hurt Death Spawn',
    'Owl_Brown': 'Idle Alerted Curious LookAround Eat Sleep Hurt HurtFly FlyIdle Fly Death Spawn IdlePassive',
    'Skeleton_Archer': 'Idle Alerted IdlePassive Hurt HurtHeavy Death Spawn Search',
    'Zombie': 'Idle Alerted IdlePassive Hurt HurtHeavy Death Spawn Search',
    'Ghoul': 'Alerted IdlePassive Hurt Death Spawn',
    'Zombie_Aberrant_Big': 'Idle Alerted Hurt Death Spawn Laydown Sleep Wake',
    'Trork_Warrior': 'Idle Alerted IdlePassive Hurt HurtBurn Death Spawn Taunt Growl Roar Enraged Acknowledge Cheer Search ScratchBack IdleYawn Knockedout KnockedoutLaydown KnockedoutWake',
    'Trork_Chieftain': 'Idle Alerted IdlePassive Hurt HurtBurn Death Spawn Taunt Growl Roar Enraged BrawlTaunt BrawlVictory Rally Cheer Knockedout KnockedoutLaydown KnockedoutWake',
    'Trork_Doctor_Witch': 'Idle Alerted IdlePassive Hurt HurtBurn Death Spawn Growl Rally KneelShaman KneelStaff DanceTribal',
    'Skeleton_Fighter': 'Idle Alerted IdlePassive Hurt HurtHeavy Death Sleep Spawn',
    'Player': 'Idle Hurt HurtFall Death Sleep',
}

# When a blow is seen to land, by eye: the film of Dec 21 (its strips, 0.1 s apart) and strips drawn from the clips
# themselves for this tool. The measured number is printed beside it, and it has to be within SEEN_MS of it.
SEEN = {
    'Bear_Grizzly_Default:Stomp': (850, 'film: up on its hind legs to 0.6 s, the paws down at 0.8 to 0.9 s'),
    'Skeleton_Bow:Shoot': (1000, 'film: the string goes at about 1 s'),
    'Wolf_Black_Default:Bite': (250, 'notes: its reach is halfway'),
    'Bear_Grizzly_Default:SwipeLeft': (560, 'strip'),
    'Zombie_Default:SwingLeft': (240, 'strip'),
    'Zombie_Default:SwingDouble': (250, 'strip'),
    'Zombie_Default:Bite': (260, 'strip'),
    'Trork_Battleaxe:SwingDown': (233, 'strip'),
    'Trork_Axe:SwingDown': (1070, 'strip: the axe overhead from 0.5 to 0.95 s'),
    'Trork_Axe:SwingDownLeft': (575, 'strip'),
    'Battleaxe:SwingDown': (466, 'strip'),
}
SEEN_MS = 100

VOICE = {'Howl', 'Roar', 'Rally', 'Enraged', 'BrawlVictory', 'CastEnrage'}
STRIKE = re.compile(r'^(Swing|Bite|Stomp|Swipe|Stab|Whirlwind|GuardBash|Bash|Spin|Downstrike|Pounce|Lunge|Throw|Slam|Rend|Rake|Burst|Sweep|Split|Chop|Uppercut|Dash)')


def kind(clip):
    s, _, c = clip.rpartition(':')
    if clip == 'Owl_Brown/Alerted':             # its wings thrown up: what it lets go of leaves it then
        return 'cast'
    if not s:
        return 'voice' if c.rpartition('/')[2] in VOICE else 'pose'
    if c.endswith('Charging') or c.endswith('Hold'):
        return 'pose'
    if 'ow' in s and c in ('Shoot', 'ShootCharged'):
        return 'loose'
    if c in VOICE:
        return 'voice'
    if c.startswith('Cast'):
        return 'cast'
    return 'strike' if STRIKE.match(c) else 'pose'


# ---------------------------------------------------------------- the maths: quaternions as (w, x, y, z)
def mul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def turn(q, v):
    w, x, y, z = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def unit(q):
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / n for c in q)


def slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-c for c in b), -d
    if d > 0.9995:
        return unit(tuple(x + (y - x) * t for x, y in zip(a, b)))
    th = math.acos(d)
    s = math.sin(th)
    wa, wb = math.sin((1 - t) * th) / s, math.sin(t * th) / s
    return tuple(wa * x + wb * y for x, y in zip(a, b))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def at(keys, frame, get, mix):
    """A track's value at a frame: held before its first key and after its last, eased between two."""
    if frame <= keys[0]['time']:
        return get(keys[0]['delta'])
    for a, b in zip(keys, keys[1:]):
        if frame <= b['time']:
            t = (frame - a['time']) / max(1e-9, b['time'] - a['time'])
            if a.get('interpolationType', 'smooth') == 'smooth':
                t = t * t * (3 - 2 * t)
            return mix(get(a['delta']), get(b['delta']), t)
    return get(keys[-1]['delta'])


# ---------------------------------------------------------------- the files
class Files:
    """The game's zip, and our own folder laid over it."""

    def __init__(self, zip_path, ours):
        self.zip = zipfile.ZipFile(zip_path)
        self.names = self.zip.namelist()
        self.ours = os.path.join(ours, 'assets')
        self.cache = {}
        self.models = self.index('Server/Models/')
        self.sets = self.index('Server/Item/Animations/')

    def index(self, folder):
        by = {}
        for n in self.names:
            if n.startswith(folder) and n.endswith('.json'):
                by.setdefault(os.path.basename(n)[:-5], n)
        for d, _, fs in os.walk(os.path.join(self.ours, folder)):
            for f in fs:
                if f.endswith('.json'):
                    by[f[:-5]] = os.path.relpath(os.path.join(d, f), self.ours).replace(os.sep, '/')
        return by

    def json(self, path):
        if path not in self.cache:
            f = os.path.join(self.ours, path)
            if os.path.exists(f):
                self.cache[path] = json.load(open(f, encoding='utf-8-sig'))
            else:
                self.cache[path] = json.loads(self.zip.read(path).decode('utf-8-sig'))
        return self.cache[path]

    def model(self, name):
        """A model asset with its parents' keys under its own; animation sets are combined, the child's over."""
        o = self.json(self.models[name])
        p = o.get('Parent')
        if not p or p not in self.models:
            return o
        up = self.model(p)
        out = {**up, **o}
        out['AnimationSets'] = {**up.get('AnimationSets', {}), **o.get('AnimationSets', {})}
        return out

    def item_set(self, name):
        """A set's clips, its parents' under its own (ItemPlayerAnimations: a child's Animations are combined over its Parent's)."""
        o = self.json(self.sets[name])
        p = o.get('Parent')
        return {**(self.item_set(p) if p and p in self.sets else {}), **o.get('Animations', {})}

    def clips(self, name):
        """The clip's files with their speeds and whether they loop: more than one where the client picks among variants."""
        if ':' in name:
            s, c = name.split(':')
            e = self.item_set(s)[c]
            return [(e['ThirdPerson'], e.get('Speed') or 1, bool(e.get('Looping', False)), 'ThirdPersonMoving' in e)]
        m, c = name.split('/')
        if m == 'Player' and c not in self.model(m)['AnimationSets'] and 'Rpg_Hero' in self.models:
            m = 'Rpg_Hero'                          # a set our people's model adds to the player's (rpg/heroes.json)
        return [(e['Animation'], e.get('Speed') or 1, e.get('Looping', True), False) for e in self.model(m)['AnimationSets'][c]['Animations']]


class Rig:
    """A model's nodes, and where a point of it stands in a clip's frame."""

    def __init__(self, geometry):
        self.nodes = {}

        def visit(n, parent):
            off = (n.get('shape') or {}).get('offset') or {}
            p, o, name = n['position'], n['orientation'], n['name']
            while name in self.nodes:       # two nodes of one name (a creature of the third land has one within the other): the second stands still under a name of its own
                name += "'"
            self.nodes[name] = (parent, (p['x'], p['y'], p['z']), (o['w'], o['x'], o['y'], o['z']),
                                (off.get('x', 0), off.get('y', 0), off.get('z', 0)))
            for c in n.get('children') or []:
                visit(c, name)
        for n in geometry['nodes']:
            visit(n, None)

    def points(self, clip, frame, parts):
        """Each part's place in the frame, in px; a part is a node's name, or name+n for a point n px out along it."""
        tracks, done = clip['nodeAnimations'], {}

        def world(name):
            if name in done:
                return done[name]
            parent, p, o, _ = self.nodes[name]
            tr = tracks.get(name)
            if tr:
                k = tr.get('position') or []
                if k:
                    d = at(k, frame, lambda v: (v['x'], v['y'], v['z']), lerp)
                    p = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                k = tr.get('orientation') or []
                if k:
                    o = mul(o, at(k, frame, lambda v: (v['w'], v['x'], v['y'], v['z']), slerp))
            if parent is None:
                w = (p, o)
            else:
                pp, pq = world(parent)
                off = self.nodes[parent][3]
                d = turn(pq, (off[0] + p[0], off[1] + p[1], off[2] + p[2]))
                w = ((pp[0] + d[0], pp[1] + d[1], pp[2] + d[2]), mul(pq, o))
            done[name] = w
            return w
        out = []
        for part in parts:
            name, _, far = part.partition('+')
            p, q = world(name)
            off = self.nodes[name][3]
            d = turn(q, (off[0], off[1], off[2] + float(far or 0)))
            out.append((p[0] + d[0], p[1] + d[1], p[2] + d[2]))
        return out


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def smooth(v):
    return [sum(v[max(0, i - 1):i + 2]) / len(v[max(0, i - 1):i + 2]) for i in range(len(v))]


def stroke(path, any_way, reach):
    """
    (frame of contact, how fast the stroke was, frames the part stood still before it) of one part's path. reach: a held
    weapon, whose sideways swing meets the target where it is furthest forward, on its way across, not where it ends.
    """
    speed = [dist(a, b) for a, b in zip(path, path[1:])]
    if any_way:
        push = smooth(speed)
    else:                       # forward (+z) or down
        push = smooth([max(0, b[2] - a[2]) + max(0, a[1] - b[1]) for a, b in zip(path, path[1:])])
    top = max(push)
    if top <= 0:
        return 0, 0, 0
    k = next(i for i in range(len(push)) if push[i] >= 0.75 * top and push[i] == max(push[max(0, i - 2):i + 3]))    # the first full stroke
    e = k
    while e + 1 < len(speed) and speed[e + 1] > 0.5 * speed[k]:
        e += 1
    b = k
    while b > 0 and speed[b - 1] > 0.15 * speed[k]:
        b -= 1
    s = b
    while s > 0 and speed[s - 1] < 1.0:
        s -= 1
    c = e + 1
    if reach and abs(path[c][0] - path[b][0]) > 1.5 * abs(path[c][1] - path[b][1]):
        c = max(range(k, c + 1), key=lambda i: path[i][2])
    return c, push[k], b - s


def measure(files, model, name):
    """The entry of clip_times.json for one clip, followed on one model's skeleton; None if there is no such clip."""
    try:
        found = files.clips(name)
    except KeyError:
        return None
    rig = Rig(files.json('Common/' + files.model(model)['Model']))
    lengths = [files.json('Common/' + path)['duration'] / FPS * 1000 / speed for path, speed, _, _ in found]
    path, speed, loops, moving = found[0]
    clip = files.json('Common/' + path)
    n = clip['duration']

    def ms(f):
        return int(round(f / FPS * 1000 / speed))
    e = {'ms': int(round(min(lengths)))}
    if len(found) > 1:
        e['variants'] = len(found)
        if max(lengths) - min(lengths) > 1:
            e['longest'] = int(round(max(lengths)))
    if loops:
        e['loops'] = True
    if moving:
        e['moving'] = True
    parts = [p for p in PARTS.get(model.replace('Rpg_', ''), WEAPON) if p.partition('+')[0] in rig.nodes]
    if not parts:
        return e
    frames = [rig.points(clip, f, parts) for f in range(n + 1)]
    paths = [[f[i] for f in frames] for i in range(len(parts))]
    k = kind(name)
    if k in ('strike', 'cast'):
        free = k == 'cast' or 'Up' in name.partition(':')[2]        # a hand raised, an upward swing: any way counts
        best = max(((stroke(p, free, '+' in part), part) for p, part in zip(paths, parts)), key=lambda r: r[0][1])
        (c, _, still), part = best
        e['contact'] = ms(c)
        e['by'] = part.partition('+')[0]
        if still >= 3:
            e['still'] = ms(still)
    elif k == 'loose':
        move = smooth([sum(dist(a, b) for a, b in zip(f, g)) for f, g in zip(frames, frames[1:])])
        half = 0 if n < 30 else int(n * 0.4)
        top = max(range(half, len(move)), key=lambda i: move[i])
        b = top
        while b > 0 and move[b - 1] > 0.25 * move[top]:
            b -= 1
        e['contact'] = ms(max(b + 1, 2) if n >= 30 else min(2, n))
        e['by'] = 'string'
    elif k == 'voice':
        head = paths[parts.index('Head')] if 'Head' in parts else paths[0]
        far = [dist(p, head[0]) for p in head]
        e['contact'] = ms(next(i for i, d in enumerate(far) if d >= 0.9 * max(far))) if max(far) > 2 else 0
        e['by'] = 'head'
    if loops and max(max(dist(p, path[0]) for p in path) for path in paths) <= HOLD_PX:
        e['holds'] = True
    return e


def model_of(clip, ours, player='Player'):
    """The model a clip is followed on."""
    if ':' not in clip:
        return clip.split('/')[0]
    s = clip.split(':')[0]
    if s in ours:                                   # a set of ours: the creature that plays it (clips.json set)
        return ours[s]
    return SET_MODEL.get(s, player)


def named(data):
    """Every (model, clip) a clips.json or a heroes.json names, wherever it names one: a role's clip or its alternates."""
    out = []

    def values(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, list):
            for v in o:
                yield from values(v)
        elif isinstance(o, dict):
            for k, v in o.items():
                if k != 'about':
                    yield from values(v)

    def entry(model, o):
        for key in ('clips', 'moves', 'plain'):
            for v in values(o.get(key, {})):
                out.append((model, v))
    for u in data.get('units', {}).values():
        if isinstance(u, dict) and u.get('role'):
            entry(u.get('model') or u['role'], u)
    if 'player' in data:
        entry('Player', data['player'])
    for h in data.get('heroes', {}).values():
        if isinstance(h, dict):
            entry('Player', h)
    for lines in data.get('check21', {}).values():
        for line in lines if isinstance(lines, list) else []:
            w = line.split()
            out += [(w[0], c) for c in w[1:]]
    return [(m, c) for m, c in out if c]


def main():
    files, root = Files(sys.argv[1], sys.argv[2]), sys.argv[2]
    want, ours = {}, {}
    for name in ('clips.json', 'heroes.json'):
        p = os.path.join(root, 'src/main/resources/rpg', name)
        if not os.path.exists(p):
            continue
        data = json.load(open(p, encoding='utf-8'))
        for u in data.get('units', {}).values():
            if isinstance(u, dict) and u.get('set'):
                ours[u['set']] = u.get('model') or u['role']
        for model, clip in named(data):
            if ':' in clip:
                want[clip] = None
            else:
                want[model + '/' + clip] = None
    for s in SETS + sorted(ours) + ['Rpg_Band']:
        for c in files.item_set(s) if s in files.sets else []:
            if MOVING.match(c) or s.startswith('Rpg_') and c not in files.json(files.sets[s]).get('Animations', {}):
                continue
            want[s + ':' + c] = None
    for model, clips in CANDIDATES.items():
        for c in clips.split():
            want[model + '/' + c] = None
    theirs = {}
    if len(sys.argv) > 3:                           # the heroes' own table: ms and contact by clip
        rows = [line.rstrip('\n').split('\t') for line in open(sys.argv[3], encoding='utf-8')]
        head = rows[0]
        for r in rows[1:]:
            theirs[r[0]] = (int(r[head.index('ms')]), int(r[head.index('contact_ms')]))
    out, missing, far, apart = {}, [], [], []
    for clip in sorted(want, key=lambda c: (':' in c, c)):
        try:
            e = measure(files, model_of(clip, ours), clip)
        except KeyError as x:                       # a role with no model of its name, a clip whose file is not there
            e = None
            print('%s: %r' % (clip, x), file=sys.stderr)
        if e is None:
            missing.append(clip)
            continue
        out[clip] = e
        seen = SEEN.get(clip)
        if seen:
            off = e.get('contact', 0) - seen[0]
            print('%-34s measured %4d, seen %4d (%s)%s' % (clip, e.get('contact', 0), seen[0], seen[1], '' if abs(off) <= SEEN_MS else '   <-- OFF'), file=sys.stderr)
            if abs(off) > SEEN_MS:
                far.append(clip)
        t = theirs.get(clip)
        if t and (abs(t[0] - e['ms']) > 2 or kind(clip) == 'strike' and abs(t[1] - e['contact']) > 50):
            apart.append('%-34s %4d ms, contact %4s by %-14s the heroes\' table: %4d, %4d' % (clip, e['ms'], e.get('contact'), e.get('by'), t[0], t[1]))
    for m in missing:
        print('no such clip: ' + m, file=sys.stderr)
    for a in apart:
        print('apart: ' + a, file=sys.stderr)
    print('%d clips, %d not there, %d away from what was seen; %d of the heroes\' %d apart' % (len(out), len(missing), len(far), len(apart), len(theirs)), file=sys.stderr)
    w = sys.stdout
    w.write('{\n "about": %s,\n' % json.dumps(
        'Written by tools/clip_times.py from Hytale 0.8.3\'s own clips and ours, read in place: names and numbers only, never edited by hand. Set:Clip is a clip of an item animation set, '
        'Model/Clip one of a model\'s own. In ms at the speed of its set: ms, how long one pass lasts (longest, where its variants differ); loops; contact, when its blow is spent, its shot '
        'loosed, its spell let go or its head thrown back, and by which part; still, how long the striking part stands still before the stroke; holds, a loop that reads as one held pose; '
        'moving, the legs run under it; '
        'variants, how many the client picks from by itself.'))
    w.write(' "clips": {\n')
    names = list(out)
    for j, c in enumerate(names):
        w.write('  %s: %s%s\n' % (json.dumps(c), json.dumps(out[c]), ',' if j + 1 < len(names) else ''))
    w.write(' }\n}\n')
    sys.exit(1 if far else 0)


if __name__ == '__main__':
    main()
