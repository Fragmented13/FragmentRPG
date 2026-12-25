#!/usr/bin/env python3
"""A boot of the real Hytale server in the workspace, without the game and without his PC (Dec 22).

The server's jar (the Maven artifact we build against) starts with a base pack of stand-ins: a flat world, flat lands, and for every name
of the game's that our data and assets use a body of ours (a pink picture, a bare model, a beep). Nothing of the game's is in it, and nothing
of it is committed: it is written anew under $BOOT_HERE (default /tmp/boot_here). So what is ours is read and run by the server's own code:
every asset by its store, every role by the NPC builder, the plugin's start, its lands, fights and saves.

  python3 tools/boot/boot_here.py pack                  the validation boot: the server reads the whole pack; prints what it refuses
  python3 tools/boot/boot_here.py forms                 a whole boot; every evolution through a fight (/rpg check forms)
  python3 tools/boot/boot_here.py film [1 | Spider]     a whole boot; a robot is shown the tricks of the lands' creatures (/rpg check 21 foes)
  python3 tools/boot/boot_here.py journey [words]       a whole boot; a robot walks a journey, fights, chooses, spends the night
         [--rules GROWTH=2,RD.FOE1=0.25]  rules for this start alone     [--limit 600]  seconds the robot has
         [--until 2.2]  goes home at that day and stop (3.1.1: a land too) [--stray]      walks past what waits first
         [--keep]       keeps the last boot's world and saves            [--speed 2]    how fast fights play
         [--plays well|badly|leave]  the places with a game of their own (words "jump 1 1 3 <seed>" set it down at one)
         [--quick]      wins its fights after two orders
         [--learns talks|hurry|walks]  how it goes to those of the band who have something to pick: up to each; F from where it stands; one, then on along the road
  python3 tools/boot/boot_here.py trial <name> [words]  a journey as people play it (world/Trials): quit, crash, stop, ...; without a name: all of them, one
                                                        after another. A line for each thing that is not as it must be; exit 0: none (--rules, --limit, --keep as above;
                                                        --slow: what of ours takes longer than a tick)
  python3 tools/boot/boot_here.py home [1,2,3]          a whole boot; puts up the home of each stage, reads it back and turns it into the next
  python3 tools/boot/boot_here.py homewalk [2]          a whole boot; a robot goes home, walks round, out through the gate, loses a journey and comes back;
                                                        2: on the same world again (--keep), wins one, and sees what has grown
  python3 tools/boot/boot_here.py say [n] [words]       the last n lines of ours of the last boot, those with all the words
  common: --jar <file>  a built jar (else one is put together from target/classes, or the classes in --classes <dir>)
          --port <n>    the port the server binds on localhost (5599, or $BOOT_PORT): one of your own when two servers run, with a $BOOT_HERE of your own;
                        $BOOT_HEAP=1300m is enough memory for one player where others need the machine too (and the server then starts from classes read before)

What it cannot show: how anything looks, sounds or feels, what the client accepts, and whether a name of the game's is right: a wrong name gets
a stand-in like any other. "pack" writes the names it had to stand in for to names.txt: read them against docs/tech-notes.md.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOME = os.environ.get("BOOT_HERE", "/tmp/boot_here")
BASE, FULL, EXT = HOME + "/assets", HOME + "/full", HOME + "/ext"
RPG = ROOT + "/src/main/resources/rpg"
JDK = [d for d in [os.environ.get("JAVA_HOME")] + sorted(glob.glob("/opt/jdk*/jdk-2*") + glob.glob("/usr/lib/jvm/*"), reverse=True)
       if d and os.path.exists(d + "/release") and int((re.search(r'JAVA_VERSION="(\d+)', open(d + "/release").read()) or [0, 0])[1]) >= 25]
JAVA = JDK[0] + "/bin/java" if JDK else "java"               # the server's classes want Java 25
ENV = "Env_Zone1_Plains"                                    # the server's own default environment

# where the server reads each kind of asset (AssetRegistryLoader, NPCPlugin; 0.8.3)
DIR = {"SoundEvent": "Audio/SoundEvents", "AudioCategory": "Audio/AudioCategories", "AmbienceFX": "Audio/AmbienceFX", "ItemSoundSet": "Audio/ItemSounds",
       "ModelAsset": "Models", "EntityEffect": "Entity/Effects", "ModelVFX": "Entity/ModelVFX", "Trail": "Entity/Trails", "DamageCause": "Entity/Damage",
       "MovementConfig": "Entity/MovementConfig", "EntityStatType": "Entity/Stats", "BlockType": "Item/Block/Blocks", "BlockSet": "Item/Block/Sets",
       "BlockSoundSet": "Item/Block/Sounds", "BlockParticleSet": "Item/Block/Particles", "BlockBoundingBoxes": "Item/Block/Hitboxes",
       "BlockBreakingDecal": "Item/Block/BreakingDecals", "PhysicalMaterial": "Item/Block/PhysicalMaterials", "Fluid": "Item/Block/Fluids", "Item": "Item/Items",
       "ItemQuality": "Item/Qualities", "ItemPlayerAnimations": "Item/Animations", "ItemCategory": "Item/Category/CreativeLibrary",
       "ItemReticleConfig": "Item/Reticles", "ItemToolSpec": "Item/Unarmed/Gathering", "RootInteraction": "Item/RootInteractions", "Interaction": "Item/Interactions",
       "ItemDropList": "Drops", "Environment": "Environments", "Weather": "Weathers", "GameplayConfig": "GameplayConfigs", "ResponseCurve": "ResponseCurves",
       "CameraEffect": "Camera/CameraEffect", "AttitudeGroup": "NPC/Attitude/Roles", "ItemAttitudeGroup": "NPC/Attitude/Items", "ParticleSystem": "Particles",
       "ParticleSpawner": "Particles", "Projectile": "Projectiles", "ProjectileConfig": "ProjectileConfigs"}
ENDING = {"ParticleSystem": ".particlesystem", "ParticleSpawner": ".particlespawner"}
# what the NPC builder calls them
NPC = {"attitude group": "AttitudeGroup", "item attitude group": "ItemAttitudeGroup", "model": "ModelAsset", "item or droplist": "Item", "item": "Item",
       "item drop list": "ItemDropList", "particle system": "ParticleSystem", "sound event": "SoundEvent", "entity effect": "EntityEffect"}
NODE = {"id": "1", "name": "Body", "position": {"x": 0, "y": 0, "z": 0}, "orientation": {"x": 0, "y": 0, "z": 0, "w": 1}, "children": [],
        "shape": {"type": "none", "offset": {"x": 0, "y": 0, "z": 0}, "stretch": {"x": 1, "y": 1, "z": 1}, "settings": {}, "textureLayout": {},
                  "unwrapMode": "custom", "visible": True, "doubleSided": False, "shadingMode": "flat"}}
STUB, PINK = "NPC/Stand_In/Body.blockymodel", "NPC/Stand_In/Pink.png"


def put(path, what):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(what if isinstance(what, str) else json.dumps(what))


def png(path, size=32):
    """A pink square, written by hand: no library is needed for a picture of one colour."""
    import struct, zlib
    raw = b"".join(b"\0" + b"\xff\x00\xff\xff" * size for _ in range(size))
    part = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw)) + part(b"IEND", b""))


def beep():
    p = HOME + "/beep.ogg"
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:r=48000:d=0.3", "-ac", "1", "-c:a", "libvorbis", p], check=True)
    return p


def common(name):
    p = f"{BASE}/Common/{name}"
    if os.path.exists(p):
        return False
    if name.endswith(".png"):
        png(p)
    elif name.endswith(".ogg"):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copy(beep(), p)
    elif name.endswith(".blockymodel"):
        put(p, {"nodes": [NODE], "format": "prop", "lod": "auto"})
    elif name.endswith(".blockyanim"):
        put(p, {"formatVersion": 1, "duration": 10, "holdLastKeyframe": False, "nodeAnimations": {}})
    else:
        put(p, "")
    return True


def model(half=0.4, height=1.8):
    common(STUB)
    common(PINK)
    return {"Model": STUB, "Texture": PINK, "EyeHeight": round(height * 0.85, 3),
            "HitBox": {"Min": {"X": -half, "Y": 0, "Z": -half}, "Max": {"X": half, "Y": height, "Z": half}}}


def stand_in(kind, name, body=None):
    """A stand-in for an asset of the game's; false if there is one, None if this script knows no place for its kind."""
    if kind not in DIR:
        return None
    p = f"{BASE}/Server/{DIR[kind]}/{name}{ENDING.get(kind, '.json')}"
    if os.path.exists(p) and body is None:
        return False
    if body is None:
        body = {}
        if kind == "ParticleSystem":
            body = {"Spawners": [{"SpawnerId": "Stand_In"}], "LifeSpan": 1.0}
        elif kind == "ParticleSpawner":
            common("Particles/Stand_In.png")
            body = {"SpawnRate": {"Min": 1, "Max": 1}, "ParticleLifeSpan": {"Min": 1, "Max": 1},
                    "Particle": {"Texture": "Particles/Stand_In.png", "Animation": {"0": {"Opacity": 1.0}}}}
        elif kind == "SoundEvent":
            common("Sounds/Stand_In.ogg")
            body = {"Layers": [{"Files": ["Sounds/Stand_In.ogg"], "Looping": name in looped()}]}
        elif kind == "ModelAsset":
            body = model()
        elif kind == "ItemPlayerAnimations":
            body = {"WiggleWeights": {k + d: 1.0 for k in ("X", "Y", "Z", "Roll", "Pitch") for d in ("", "Deceleration")}, "Animations": {}}
        elif kind == "ItemQuality":
            common("UI/ItemQualities/Stand_In.png")
            body = {k: "UI/ItemQualities/Stand_In.png" for k in ("ItemTooltipTexture", "ItemTooltipArrowTexture", "SlotTexture", "BlockSlotTexture", "SpecialSlotTexture")}
            body.update({"TextColor": "#ffffff", "LocalizationKey": "stand.in"})
        elif kind == "Interaction":                     # it must have a type; a "..._Cost" is named as a parent by what costs something
            body = {"Type": "ChangeStat", "StatModifiers": {}} if name.endswith("_Cost") else {"Type": "Simple"}
        elif kind == "BlockParticleSet":
            body = {"Particles": {}}
        elif kind == "BlockBoundingBoxes":
            body = {"Boxes": [{"Min": {"X": 0, "Y": 0, "Z": 0}, "Max": {"X": 1, "Y": 1, "Z": 1}}]}
        elif kind == "Environment":
            stand_in("Weather", "Stand_In")
            body = {"WeatherForecasts": {str(h): [{"WeatherId": "Stand_In", "Weight": 1}] for h in range(24)}}
    put(p, body)
    return True


def every(o):
    """Every string of a JSON value, keys too."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from every(v)
    elif isinstance(o, list):
        for v in o:
            yield from every(v)
    elif isinstance(o, str):
        yield o


_LOOPED = None


def looped():
    """Sounds of the game's that our blocks play for as long as they stand: the server wants a layer of those that loops."""
    global _LOOPED
    if _LOOPED is None:
        _LOOPED = set()
        for f in glob.glob(ROOT + "/assets/Server/**/*.json", recursive=True):
            _LOOPED |= set(re.findall(r'"AmbientSoundEventId"\s*:\s*"([^"]+)"', open(f, encoding="utf-8").read()))
    return _LOOPED


def ours():
    return {os.path.basename(f).rsplit(".", 1)[0] for f in glob.glob(ROOT + "/assets/Server/**/*.*", recursive=True)}


NAME = re.compile(r"^[A-Z][A-Za-z0-9]+(?:_[A-Za-z0-9]+)+$")
NO_BLOCK = re.compile(r"^(SFX|Rpg|RPG|Fragment|FragmentRPG|AudioCat|UI|Weather|Env|Portals|Zone\d|Debug|Weapon|Art)_|^[A-Z0-9_]+$")
OPEN = re.compile(r"Plant|Grass_|Flower|Torch|Candle|Lamp|Lantern|Rubble|Deco|Fire|Smoke|Mushroom|Vine|Bush|Banner|Fence|Sign|Bone|Skull|Sticks")


def base():
    """The base pack: what the server wants at any start, a flat world, and a body for every name of the game's that our data uses."""
    shutil.rmtree(BASE, ignore_errors=True)
    os.makedirs(HOME, exist_ok=True)
    version = re.search(r"<hytale[^>]*version>([^<]+)<", open(ROOT + "/pom.xml").read(), re.I)
    put(BASE + "/manifest.json", {"Group": "Hytale", "Name": "Hytale", "Version": version.group(1) if version else "0.8.3", "Description": "stand-ins for a boot without the game",
                                  "Authors": [], "Website": "", "ServerVersion": "*", "Dependencies": {}, "OptionalDependencies": {}, "LoadBefore": {},
                                  "DisabledByDefault": False, "IncludesAssetPack": False, "SubPlugins": []})
    for p in ("Common/BlockTextures/Unknown.png", "Common/Items/Unknown.png"):
        png(f"{BASE}/{p}")
    for n in ("Emotes", "EmotesInGame", "EyeColors", "BodyCharacteristics", "Underwear", "Eyes", "Faces", "Eyebrows", "Ears", "Mouths", "FacialHair", "Pants", "Overpants",
              "Undertops", "Overtops", "Haircuts", "Shoes", "HeadAccessory", "FaceAccessory", "EarAccessory", "Gloves", "Capes", "SkinFeatures"):
        put(f"{BASE}/Cosmetics/CharacterCreator/{n}.json", "[]")
    # the dyes our heroes' clothes name
    dyes = {}

    def dye(o):
        if isinstance(o, dict):
            if "GradientSet" in o:
                dyes.setdefault(o["GradientSet"], set()).add(str(o.get("GradientId")))
            for v in o.values():
                dye(v)
        elif isinstance(o, list):
            for v in o:
                dye(v)
    for f in glob.glob(ROOT + "/assets/Server/Models/**/*.json", recursive=True):
        dye(json.load(open(f, encoding="utf-8")))
    put(BASE + "/Cosmetics/CharacterCreator/GradientSets.json",
        [{"Id": k, "Gradients": {i: {"BaseColor": ["#888888"], "Texture": "TintGradients/Stand_In.png"} for i in sorted(v)}} for k, v in sorted(dyes.items())])
    stand_in("ParticleSpawner", "Stand_In")
    stand_in("Environment", ENV)
    stand_in("Environment", "Default")                      # the void world of our home names it, as the server itself does where none is named
    for n in ("Opaque", "Fence"):
        stand_in("BlockSet", n, {"IncludeAll": False})
    for n in ("Physical", "Projectile", "Command", "Drowning", "Environment", "Fall", "OutOfWorld", "Suffocation"):
        stand_in("DamageCause", n)
    for n in ("Health", "Oxygen", "Stamina", "Mana", "SignatureEnergy", "Ammo"):
        stand_in("EntityStatType", n, {"Min": 0, "Max": 100, "InitialValue": 100})
    for n in ("NPC_Spawn_Marker", "NPC_Path_Marker", "Objective_Location_Marker", "Warp"):
        stand_in("ModelAsset", n, model(0.3, 0.6))
    stand_in("Fluid", "Water_Source")                       # a pond, a well, a stream: without it no water is written into a land
    # our creatures' roles and boxes, and the blocks our data and code name
    clips, own = json.load(open(RPG + "/clips.json", encoding="utf-8")), ours()
    boxes, roles = {}, set()

    def role(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "role" and isinstance(v, str):
                    roles.add(v)
                    boxes.setdefault(v, o.get("box"))
                role(v)
        elif isinstance(o, list):
            for v in o:
                role(v)
    role(clips)
    for f in glob.glob(ROOT + "/src/main/java/dev/fragment/rpg/world/*.java"):         # a creature the code stands by itself (world/FoxRun)
        roles |= set(re.findall(r' ROLE = "(\w+)"', open(f, encoding="utf-8").read()))
    stage = json.load(open(RPG + "/stage.json", encoding="utf-8"))
    for v in [stage.get("standIn")] + [r for k, r in stage.get("standInBy", {}).items() if k != "about"]:
        if v:
            roles.add(v)
    hero = json.load(open(glob.glob(ROOT + "/assets/Server/NPC/Roles/FragmentRPG/Heroes/*.json")[0], encoding="utf-8"))
    for k in ("HotbarItems", "OffHandItems", "OffHandSlots", "DefaultOffHandSlot"):
        hero.pop(k, None)
    for n in sorted(roles - own):
        put(f"{BASE}/Server/NPC/Roles/{n}.json", dict(hero, Appearance=n, NameTranslationKey="stand.in"))
        b = boxes.get(n)
        stand_in("ModelAsset", n, model(b[2], b[3]) if isinstance(b, list) and len(b) > 3 else model())
    names = set()
    for f in glob.glob(RPG + "/**/*.json", recursive=True):
        for s in every(json.load(open(f, encoding="utf-8"))):
            names |= {w for w in re.split(r"[@|, ]+", s) if NAME.match(w)}
    for f in glob.glob(ROOT + "/src/main/java/**/*.java", recursive=True):
        for s in re.findall(r'"([^"\n]{3,80})"', open(f, encoding="utf-8").read()):
            names |= {w for w in re.split(r"[@|, ]+", s) if NAME.match(w)}
    for n in sorted(names - roles - own):
        if n.startswith("SFX_"):
            stand_in("SoundEvent", n)
        elif not NO_BLOCK.match(n):
            solid = not OPEN.search(n) or n.startswith("Soil_") or n.endswith("_Full")
            stand_in("BlockType", n, {"DrawType": "Cube" if solid else "Empty", "Material": "Solid" if solid else "Empty"})
    flat = {"Type": "Flat", "Layers": [{"From": a, "To": b, "BlockType": n, "Environment": ENV} for a, b, n in ((0, 100, "Rock_Stone"), (100, 119, "Soil_Dirt"), (119, 120, "Soil_Grass"))]}
    for l in flat["Layers"]:
        stand_in("BlockType", l["BlockType"], {"DrawType": "Cube", "Material": "Solid"})
    world = {"Version": 5, "WorldGen": flat, "WorldMap": {"Type": "Disabled"}, "ChunkStorage": {"Type": "RocksDb"}, "GameplayConfig": "Default", "IsSpawningNPC": False,
             "SpawnProvider": {"Type": "Global", "SpawnPoint": {"X": 8.5, "Y": 121, "Z": 8.5}}}
    for v in json.load(open(RPG + "/lands.json", encoding="utf-8"))["lands"].values():
        put(f"{BASE}/Server/Instances/{v['instance']}/instance.bson", world)
        if v.get("weather"):                                # a land left standing by a crash is read again at the next start, its weather too
            stand_in("Weather", v["weather"])
    # what the pack leans on, found by booting (names.txt of the last "pack")
    for line in filter(None, open(HOME + "/names.txt").read().splitlines() if os.path.exists(HOME + "/names.txt") else []):
        kind, name = line.split(" ", 1)
        common(name) if kind == "Common" else stand_in(kind, name)
    return world


def server():
    v = re.search(r"<artifactId>Server</artifactId>\s*<version>([^<]+)<", open(ROOT + "/pom.xml").read())
    version = v.group(1) if v else None
    if version and version.startswith("${"):
        version = re.search(r"<%s>([^<]+)<" % re.escape(version[2:-1]), open(ROOT + "/pom.xml").read()).group(1)
    return f"{os.path.expanduser('~')}/.m2/repository/com/hypixel/hytale/Server/{version}/Server-{version}.jar"


def jar(a):
    shutil.rmtree(EXT, ignore_errors=True)
    os.makedirs(EXT)
    if a.jar:
        return shutil.copy(a.jar, EXT)
    classes = a.classes or ROOT + "/target/classes"
    if not os.path.isdir(classes + "/dev"):
        sys.exit("no classes in " + classes + ": compile first (mvn -o -q -DskipTests package), or name them with --classes")
    seen, out = set(), EXT + "/FragmentRPG-here.jar"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
        for root, only in ((classes, "dev/"), (ROOT + "/src/main/resources", ""), (ROOT + "/assets", "")):
            for d, _, fs in os.walk(root):
                for f in fs:
                    p = os.path.join(d, f)
                    r = os.path.relpath(p, root).replace(os.sep, "/")
                    if r.startswith(only) and r not in seen:
                        seen.add(r)
                        z.write(p, r)
    return out


def boot(folder, props, options, limit, log, dies=None):
    """Starts the server in a folder of its own and waits for its end; returns its exit code (124: the limit; -9: it was killed as its log asked, by the words of dies)."""
    os.makedirs(folder, exist_ok=True)
    cmd = [JAVA, "-Xms300m", "-Xmx" + os.environ.get("BOOT_HEAP", "2200m")] + (["-XX:+UseSerialGC", "-XX:+AutoCreateSharedArchive", f"-XX:SharedArchiveFile={HOME}/classes.jsa", "-Xlog:cds=off", "-Xlog:cds+dynamic=off"]
                                                                                             + ([] if "fragment.rpg.slow=true" in props else ["-XX:TieredStopAtLevel=1"]) if "BOOT_HEAP" in os.environ else []) + ["-D" + p for p in props] + ["-jar", server(), "--assets", BASE, "--mods", EXT, "--disable-sentry", "--disable-file-watcher"] + options
    with open(HOME + "/raw.log", "wb") as f:
        p = subprocess.Popen(cmd, cwd=folder, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        end, code = time.time() + limit, None
        while code is None:
            code = p.poll()
            if code is None and dies and dies in open(HOME + "/raw.log", encoding="utf-8", errors="replace").read():
                p.kill()                                    # as a crash or the task manager ends it: nothing is saved, nothing said
                p.wait(20)
                code = -9
            if code is None and time.time() > end:
                p.terminate()
                try:
                    p.wait(20)
                except subprocess.TimeoutExpired:
                    p.kill()
                code = 124
            time.sleep(0.5)
    text = re.sub(r"\x1b\[[0-9;]*m", "", open(HOME + "/raw.log", encoding="utf-8", errors="replace").read())
    put(HOME + "/" + log, text)
    return code, text


def pack(a):
    """The validation boot, again and again until every name of the game's that our pack uses has its stand-in."""
    names, own = set(open(HOME + "/names.txt").read().split("\n")) - {""} if os.path.exists(HOME + "/names.txt") else set(), ours()
    base()
    jar(a)
    for turn in range(12):
        code, log = boot(HOME + "/bare", [], ["--bare", "--validate-assets", "--shutdown-after-validate"], 300, "pack.log")
        new = {"Common " + n for n in re.findall(r"Common Asset '([^']+)' doesn't exist", log)}
        new |= {t + " " + n for n, t in re.findall(r"Asset '([^']+)' of type [\w.$]+\.(\w+) doesn't exist", log)}
        new |= {t + " " + n for t, n in re.findall(r"\[AssetStore\|(\w+)\] Failed to find parent with key '([^']+)'", log)}
        new |= {NPC[t] + " " + n for t, n in re.findall(r'The ([a-z ]+) with the name "([^"]+)" does not exist', log) if t in NPC}
        made = set()
        for line in new:
            kind, name = line.split(" ", 1)
            if name in own or name.startswith(("Items/FragmentRPG/", "NPC/FragmentRPG/", "Particles/FragmentRPG/")):
                continue                                                    # ours is missing: a fault, no name of the game's
            if common(name) if kind == "Common" else stand_in(kind, name):
                made.add(line)
        names |= made
        put(HOME + "/names.txt", "\n".join(sorted(names)) + "\n")
        print(f"boot {turn + 1}: exit {code}, {len(made)} more names stood in for")
        if not made:
            break
    bad = []
    for m in re.finditer(r"Id: (\S+)\nPath: (\S+)\n((?:.*\n)*?)\n", log):
        bad += [f"{m.group(1)} {k}: {w}" for k, w in re.findall(r"Key: (\S+)\nResults:\n\t(.*)", m.group(3))]
    bad += [l[l.index("FAIL"):] for l in log.splitlines() if "FAIL" in l and "[NPC|P]" in l]
    bad += [l for l in log.splitlines() if "Failed to decode asset" in l or "Unused key" in l or "Unknown key" in l]
    print("\n".join(sorted(set(bad))[:60]))
    print(f"{len(names)} names of the game's stood in for (names.txt), {len(set(bad))} faults, exit {code}, reasons {re.findall(r'FAILED with (.*)', log)}")
    return 1 if bad else 0


def whole(a, props, limit, log, dies=None):
    if not a.keep:
        shutil.rmtree(FULL, ignore_errors=True)
    world = base()
    jar(a)
    if not os.path.exists(FULL + "/universe/worlds/default/config.json"):
        put(FULL + "/universe/worlds/default/config.json", world)
    if a.rules:
        props = props + ["fragment.rpg.rules=" + a.rules]
    if a.slowland:
        props = props + [f"fragment.rpg.slowland={a.slowland}"]
    options = ["--auth-mode", "offline", "--bind", f"localhost:{a.port}"] + ([] if props else ["--boot-command", "stop"])
    code, text = boot(FULL, props, options, limit, log, dies)
    if code == 6:                                               # names of the game's that have no stand-in yet: "pack" finds them all, then once more
        print("the pack has names without a stand-in: booting for those first")
        if pack(a):
            return code, text
        return whole(a, [p for p in props if not p.startswith("fragment.rpg.rules=")], limit, log, dies)
    return code, text


TRIALS = ("quit", "onway", "home", "crash", "stop", "leave", "lose", "won", "fire", "broken", "dies", "bag", "still", "back", "elsewhere", "switch", "words", "pairs", "meet", "games", "hands", "foes", "silent", "two", "monkey")


def trial(a, name, words):
    """One trial, its server started again on the same world as often as the trial asks for it. Returns how many faults it found."""
    keep, all_of_it, faults, again = a.keep, "", 0, 0
    while True:
        a.keep = keep or again > 0
        props = ["fragment.rpg.trial=" + ",".join([name] + words), f"fragment.rpg.again={again}", f"fragment.rpg.limit.s={a.limit}"] + (["fragment.rpg.slow=true"] if a.slow else [])
        code, log = whole(a, props, a.limit + 240, "trial.log", "KILL AND START AGAIN")
        all_of_it += log
        ours = lines(log, True)
        found = [l for l in ours if "FAULT:" in l or re.search(r"\tat dev\.fragment|FragmentRPG: .*(Exception|Error)", l) and "(a trial)" not in l and "TRIAL" not in l
                 and not re.search(r"he has quit on the way|the player is gone", l)]           # (said once of whoever quits on the way into a land: nothing is wrong)
        faults += len(found)
        print("\n".join(l[:400] for l in ours if "TRIAL" in l and "quiet:" not in l or l in found), flush=True)
        if "START AGAIN" not in log:
            break
        again += 1
    a.keep = keep
    put(HOME + f"/trial-{name}.log", all_of_it)
    done = "DONE:" in log
    print(f"== trial {name}: {faults} faults, {again + 1} starts, " + ("done" if done else "it never came to its end"), flush=True)
    return faults + (0 if done else 1)


LACK = re.compile(r"no sound named|no model named|no item-anim|JOURNEYCHECK .* casts |JOURNEYCHECK at |formation \(f r\)| may flip ")


def lines(log, everything=False):
    out = []
    for l in log.splitlines():
        if ("[RPG|P]" in l or re.match(r"^(java\.|\tat dev\.fragment|Caused by)", l)) and (everything or not LACK.search(l)):
            out.append(re.sub(r"\[\d+/\d+/\d+ ([\d:]+)\s+(\w+)\]\s*\[RPG\|P\]", r"\1 \2", l))
    return out


def told(log, n=40):
    faults = [l for l in lines(log, True) if re.search(r"FAILED|Exception|\tat dev\.fragment|left out|could not", l)]
    print("\n".join(l[:240] for l in lines(log)[-n:]))
    print(f"\n{len(faults)} lines that speak of a fault" + "".join("\n  " + l[:240] for l in faults[:20]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("pack", "forms", "film", "journey", "start", "say", "trial", "home", "homewalk"))
    p.add_argument("words", nargs="*")
    p.add_argument("--jar")
    p.add_argument("--classes")
    p.add_argument("--rules")
    p.add_argument("--limit", type=int, default=600)
    p.add_argument("--until")
    p.add_argument("--stray", action="store_true")
    p.add_argument("--keep", action="store_true")
    p.add_argument("--plays", choices=("well", "badly", "leave"))
    p.add_argument("--learns", choices=("talks", "hurry", "walks"))
    p.add_argument("--quick", action="store_true")
    p.add_argument("--slow", action="store_true")
    p.add_argument("--slowland", type=int, help="so many ms a column of a land, as the game's own generator takes them (Dec 21: about 90; a slow hour: 250)")
    p.add_argument("--port", type=int, default=int(os.environ.get("BOOT_PORT", 5599)))
    a = p.parse_args()
    if a.what == "trial":
        return min(100, sum(trial(a, n, a.words[1:]) for n in (a.words[:1] or TRIALS)))
    if a.what == "say":
        n = int(a.words[0]) if a.words and a.words[0].isdigit() else 40
        raw = re.sub(r"\x1b\[[0-9;]*m", "", open(HOME + "/raw.log", encoding="utf-8", errors="replace").read())
        words = [w for w in a.words if not w.isdigit()]
        print("\n".join(l[:240] for l in [x for x in lines(raw) if all(w in x for w in words)][-n:]))
        return 0
    if a.what == "pack":
        return pack(a)
    if a.what == "forms":
        code, log = whole(a, ["fragment.rpg.forms=1"], 400, "forms.log")
        print("\n".join(l[:300] for l in lines(log) if "FORMSCHECK DONE" in l or "FAILED" in l) or "it never came to its end")
        return 0 if "FORMSCHECK DONE" in log else 1
    if a.what == "film":
        code, log = whole(a, ["fragment.rpg.film=" + (" ".join(a.words) or "all"), f"fragment.rpg.limit={a.limit * 1000}"], a.limit + 120, "film.log")
        told(log)
        print("\n".join(l[:400] for l in lines(log) if "FILMCHECK" in l) or "it never came to its end")
        return 0 if "FILMCHECK DONE" in log else 1
    if a.what in ("home", "homewalk"):
        ask = ["fragment.rpg.home=" + (a.words[0] if a.words else "1")] if a.what == "home" else ["fragment.rpg.homewalk=" + (a.words[0] if a.words else "1"), "fragment.rpg.homeempty=15", f"fragment.rpg.limit={a.limit * 1000}"]
        code, log = whole(a, ask + ["fragment.rpg.out=" + HOME], a.limit + 120, a.what + ".log")
        print("\n".join(l[:420] for l in lines(log) if "HOMECHECK" in l or "home:" in l))
        faults = [l for l in lines(log, True) if re.search(r"FAILED|Exception|\tat dev\.fragment", l)]
        print(f"{len(faults)} lines that speak of a fault" + "".join("\n  " + l[:240] for l in faults[:20]), "\nexit", code)
        return 0 if "HOMECHECK DONE" in log else 1
    if a.what == "start":
        code, log = whole(a, [], 300, "start.log")
        told(log, 12)
        print("exit", code)
        return code
    props = ["fragment.rpg.journey=" + (",".join(a.words) or "1"), f"fragment.rpg.limit={a.limit * 1000}"] + ([] if a.quick else ["fragment.rpg.whole=1"])
    if a.plays:
        props.append("fragment.rpg.plays=" + a.plays)
    if a.learns:
        props.append("fragment.rpg.learns=" + a.learns)
    if a.until:
        props.append("fragment.rpg.until=" + a.until)
    if a.stray:
        props.append("fragment.rpg.stray=true")
    code, log = whole(a, props, a.limit + 240, "journey.log")
    told(log)
    print("exit", code)
    return code


if __name__ == "__main__":
    sys.exit(main())
