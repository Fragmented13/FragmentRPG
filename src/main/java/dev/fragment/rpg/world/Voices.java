package dev.fragment.rpg.world;

import com.google.gson.JsonParser;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Meeting;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;
import org.joml.Vector3d;

import java.io.IOException;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/**
 * The story in a player's fights and on his journey: tells the speaker (stage/Voice) what happens, hands what it says to the
 * screen ({@link Speech}), and plays the meeting at the gate and the talks at the fire with the band's bodies. {@link Battle} and
 * {@link OnFoot} call it at a few places marked "voice" and know nothing of it. A fault in here is noted once and costs a line,
 * never a fight or a step. What a player has heard is kept between runs ({@code voices/<uuid>.json} in the plugin's data folder).
 *
 * <p>Off for everybody since Dec 25 (Angel: "I dont really like the allies talking"): nobody speaks who was not asked. At the gate they stand with their names and what
 * they are, and come along; at the fire whoever he walks up to says one line when he presses F ({@link #asked}). {@code /rpg voice on} brings all of it back.
 */
final class Voices implements JourneyEar {
    private static final Map<UUID, Voices> ALL = new ConcurrentHashMap<>();

    private final PlayerRef player;
    final Voice.Memory memory;
    final Voice voice;
    final Speech speech;
    /** The journey it listens to; null for a fight or the older run. */
    private OnFoot foot;
    private Meeting gate;
    /** What a run of the older kind was at when it was last looked at. */
    private boolean begun;
    /** At the fire: who has had a word for him tonight, whether they have talked among themselves, who was sent to talk. */
    private final Set<Integer> greeted = new HashSet<>();
    private final Set<Journey.Done> talked = new HashSet<>();
    private boolean fire;
    private long nextStroll, sat, last;
    /** The line that showed at the last tick: whoever begins another turns to him. */
    private Voice.Said said;

    private Voices(PlayerRef player, long seed) {
        this.player = player;
        memory = load(player.getUuid());
        voice = new Voice(Story.defaults(), memory, seed);
        speech = Speech.of(player);
    }

    static Voices get(UUID player) {
        return ALL.get(player);
    }

    /** Nobody speaks to this player who was not asked. (Away from a journey it is read from his file: ask only when somebody would speak.) */
    static boolean quiet(UUID player) {
        Voices v = ALL.get(player);
        return (v != null ? v.memory : load(player)).mode == Voice.Mode.OFF;
    }

    /** Whoever listens to this player's journey. */
    static JourneyEar on(PlayerRef player, long seed) {
        Voices v = guarded("a voice for a journey", () -> new Voices(player, seed), null);
        if (v == null) return new JourneyEar() { };
        ALL.put(player.getUuid(), v);
        return v;
    }

    private static <T> T guarded(String what, Supplier<T> does, T or) {
        try {
            return does.get();
        } catch (RuntimeException e) {
            Quiet.once(what, e);
            return or;
        }
    }

    private static void guarded(String what, Runnable does) {
        guarded(what, () -> {
            does.run();
            return null;
        }, null);
    }

    // ================================================================================= a fight (called by Battle)

    private static Voices of(Battle b) {
        Voices v = ALL.get(b.player.getUuid());
        if (v == null) ALL.put(b.player.getUuid(), v = new Voices(b.player, b.seed));
        return v;
    }

    /** A fight's listener that lets the voice hear what the stage hears; the stage first, and whatever the voice does wrong is its own. */
    static FightLog hears(Battle b, FightLog stage) {
        Voices v = guarded("a voice for a fight", () -> of(b), null);
        return v == null ? stage : both(stage, v.voice);
    }

    /** Two listeners as one: the first is the fight's own and its faults are the fight's; the second hears every event after it, and its faults are noted. */
    static FightLog both(FightLog first, FightLog second) {
        return (FightLog) Proxy.newProxyInstance(Voices.class.getClassLoader(), new Class<?>[]{FightLog.class}, (proxy, method, args) -> {
            if (method.getDeclaringClass() == Object.class) return method.invoke(first, args);
            Object out;
            try {
                out = method.invoke(first, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
            try {
                method.invoke(second, args);
            } catch (InvocationTargetException e) {
                Quiet.once("the voice hears " + method.getName(), e.getCause());
            }
            return out;
        });
    }

    /** The fight's units stand and its first round is about to be told. */
    static void opens(Battle b) {
        guarded("a fight opens for the voice", () -> {
            Voices v = of(b);
            long now = System.currentTimeMillis();
            v.speech.cut(now);
            if (v.gate != null) v.gate.cut(now);
            v.band(b.party);
            if (b.foot != null) {
                v.voice.opens(b.foot.journey, b.fight, now);
                return;
            }
            Run run = b.road == null ? null : b.road.run();
            dev.fragment.rpg.rules.Stage.Kind kind = dev.fragment.rpg.rules.Stage.Kind.NORMAL;
            List<String> spent = new ArrayList<>();
            boolean elite = run != null && b.road.door() == Run.Door.ELITE;
            for (Unit f : b.fight.foes) {
                if (dev.fragment.rpg.stage.Moments.role(f) == UnitDef.Role.BOSS) kind = dev.fragment.rpg.rules.Stage.Kind.BOSS;
                else if (dev.fragment.rpg.stage.Moments.role(f) == UnitDef.Role.MINI && kind != dev.fragment.rpg.rules.Stage.Kind.BOSS) kind = dev.fragment.rpg.rules.Stage.Kind.MINI;
                if (f.affix != null && !elite) spent.add(f.affix.name().toLowerCase(java.util.Locale.ROOT));
            }
            if (b.fight.ambush) spent.add("ambush");
            v.voice.opens(kind, run == null ? 1 : run.stage().stage, run == null ? 0 : run.dice() + run.spent(), spent, null, elite, b.fight.foes, now);
        });
    }

    /** A segment of the fight begins to play at this time. */
    static void plays(Battle b, Segment seg, long at) {
        guarded("the voice over a fight", () -> {
            Voices v = of(b);
            v.speech.lay(v.voice.speak(seg, at));
        });
    }

    /** The player cut a scene short, so much before its end (Battle.skipScene): what waits for the end of it comes sooner. */
    static void skips(Battle b, long ms) {
        guarded("the voice after a scene cut short", () -> {
            Voices v = ALL.get(b.player.getUuid());
            if (v != null) v.speech.sooner(System.currentTimeMillis(), ms);
        });
    }

    /** The older run is at a question of its road. */
    static void road(Battle b) {
        guarded("the voice on a run's road", () -> {
            Voices v = of(b);
            long now = System.currentTimeMillis();
            v.band(b.party);
            Run run = b.road.run();
            if (!v.begun) {
                v.begun = true;
                v.speech.lay(v.voice.begins(run, !run.over() && run.stage().stage > 1, now));
            } else {
                v.speech.lay(v.voice.road(run, now));
            }
            v.save();
        });
    }

    /** Every tick of a fight: what is said comes and goes. */
    static void tick(Battle b, long now) {
        guarded("the caption in a fight", () -> {
            Voices v = ALL.get(b.player.getUuid());
            if (v == null) return;
            if (b.state != Battle.State.CHOOSING) v.thinks = 0;
            else if (v.thinks == 0) v.thinks = now;
            else v.speech.lay(v.voice.idle(now - v.thinks, now));       // he takes his time: the keeper may say so
            // where the caption stands an enemy's card does: whoever would speak waits for it, or is not heard (Title)
            v.speech.hush(b.held.has(dev.fragment.rpg.stage.Held.Thing.TITLE), now, v.ticked > 0 ? now - v.ticked : 0);
            v.ticked = now;
            v.speech.tick(b.store(), now, false);
        });
    }

    /** When the fight's last tick was. */
    private long ticked;

    /** Since when the fight has waited for his order; 0 while it does not. */
    private long thinks;

    /** A fight that is no journey's is over and everything is put back. */
    static void lets(Battle b, Store<EntityStore> store) {
        guarded("the voice after a fight", () -> {
            if (b.foot != null) return;
            Voices v = ALL.remove(b.player.getUuid());
            if (v == null) return;
            v.save();
            v.speech.close(store);
        });
    }

    /** Who of the band is who: a person of the story by their name, the player's own hero by none. */
    private void band(List<BattleUnit> all) {
        List<Unit> units = new ArrayList<>();
        List<String> who = new ArrayList<>();
        for (BattleUnit u : all) {
            units.add(u.unit);
            who.add(u.player || u.person == null ? null : u.person.name());
        }
        voice.band(units, who);
    }

    // ================================================================================= a journey (called by OnFoot)

    @Override
    public void begins(OnFoot o) {
        foot = o;
        guarded("the gate", () -> {
            long now = System.currentTimeMillis();
            band(o.band.members);
            boolean goneOn = o.journey.where().passed() > 0 || o.journey.step() != Journey.Step.WALK;
            voice.begins(o.journey, goneOn, now);
            if (o.journey.step() == Journey.Step.NIGHT) talked.addAll(o.journey.night().done());       // come back to in the middle of a night: they have talked
            if (goneOn) return;
            gate = new Meeting(voice, o.journey.party(), o.band.mine, o.seed);
            Store<EntityStore> store = o.world.getEntityStore().getStore();
            Clearing g = o.realm.clearings().getFirst();
            for (int i = 0; i < o.band.members.size(); i++) {
                Meeting.Place p = gate.place(i);
                if (p == null) continue;
                Story.Hero h = Story.defaults().hero(voice.name(o.band.members.get(i).unit));
                Vector3d at = at(o, g, p.on(), p.right());
                String does = h == null ? "watch" : h.waits().get(0), faces = h == null ? "you" : h.waits().get(1);
                float yaw = switch (faces) {
                    case "road" -> g.yawOut();
                    case "away" -> g.yawOut() + (float) (p.right() > 0 ? -1.9 : 1.9);
                    case "aside" -> g.yawOut() + (float) (p.right() > 0 ? 1.4 : -1.4);
                    default -> (float) (g.yawOut() + Math.PI);
                };
                o.band.wait(store, i, new Spot("gate:" + i, at, yaw, 0, null), o.band.clip(i, does, "watch"));
                BattleUnit u = o.band.members.get(i);
                if (voice.quiet()) u.sign = called(u);
                else if (!voice.knows(u.unit)) u.sign = "?";
            }
            o.log("the gate: %s", gate.goal());
        });
    }

    /** Who somebody is, in two words: "Nell, Mage". At the gate it stands over them in place of all they would have said. */
    static String called(BattleUnit u) {
        return u.shown() + ", " + (u.person != null ? u.person.cls() : u.unit.def.name);
    }

    /** They walk with him, and he has left the gate's clearing: from here on a name is enough over each of them. */
    private void names(OnFoot o, Vector3d at) {
        if (gate != null || !named || OnFoot.flat(at, o.realm.clearings().getFirst().middle()) <= Meeting.OUT) return;
        named = false;
        for (BattleUnit u : o.band.members) u.sign = u.shown();
    }

    /** What they are stands beside their names: they have just been met. */
    private boolean named;

    /** A place of the gate's clearing on the ground: so far on along the road, so far to the right of it. */
    private static Vector3d at(OnFoot o, Clearing g, double on, double right) {
        double fx = -Math.sin(g.yawOut()), fz = -Math.cos(g.yawOut());
        Vector3d at = new Vector3d(g.middle().x + fx * on - fz * right, g.middle().y, g.middle().z + fz * on + fx * right);
        double y = Feet.floor(o.world, at.x, at.y, at.z, 3, 4);
        if (!Double.isNaN(y)) at.y = y;
        return at;
    }

    @Override
    public void step(OnFoot o) {
        guarded("the voice on a journey", () -> {
            long now = System.currentTimeMillis();
            band(o.band.members);
            if (gate != null) gate.band(o.journey.party());
            Journey.Step was = o.journey.step();
            if (was == Journey.Step.PICK && o.learners.on()) {          // each of them speaks when he has come to them (learned)
                due = false;
                save();
                return;
            }
            if (was != Journey.Step.NIGHT) {
                fire = false;
                greeted.clear();
                talked.clear();
                sat = 0;
            } else {
                talks(o, now);
            }
            due = !voice.quiet() && was == Journey.Step.NIGHT && !byTheFire(o);           // what is said at a fire is said when he is there
            if (!due) speech.lay(voice.step(o.journey, now));
            save();
        });
    }

    /** The night's own words are still to be said: he is on his way to the fire. */
    private boolean due;

    private static boolean byTheFire(OnFoot o) {
        return o.at() != null && o.at().kind().equals("camp") && OnFoot.flat(o.band.members.get(o.band.mine).pos, o.at().fightAt()) <= HEARS;
    }

    /** Two were sent to talk by the fire: they do. */
    private void talks(OnFoot o, long now) {
        for (Journey.Done d : o.journey.night().done()) {
            if (d.task() != Journey.Task.TALK || !talked.add(d)) continue;
            List<Unit> party = o.journey.party(), awake = new ArrayList<>(List.of(party.get(d.seat()), party.get(d.other())));
            for (Journey.Sleeper s : o.journey.night().free()) awake.add(party.get(s.seat()));
            voice.cut(now);                                 // whatever else was being told at the fire makes way
            speech.cut(now);
            speech.lay(voice.talk(party.get(d.seat()), party.get(d.other()), awake, now + 1200));
            fire = true;
        }
    }

    /** How near the fire one hears what is said there, how near one of them has a word for him, and how far off a talk is lost. */
    private static final double HEARS = 11, BESIDE = 3.2, LOST = 20;

    @Override
    public void tick(OnFoot o, Store<EntityStore> store, long now, Vector3d at, boolean calm) {
        guarded("the voice on foot", () -> {
            if (gate != null) meeting(o, store, now, at, calm);
            names(o, at);
            if (voice.quiet()) return;
            Journey.Step step = o.journey.step();
            if (step == Journey.Step.NIGHT && calm) night(o, now, at);
            else if (step == Journey.Step.WALK && calm && (gate == null || gate.over()) && now >= nextStroll) {
                nextStroll = now + 3000;
                speech.lay(voice.strolls(now));
            }
        });
        guarded("the caption on foot", () -> {
            boolean taken = o.taken();
            speech.hush(taken, now, last > 0 ? now - last : 0);
            if (last > 0 && !taken && o.state == OnFoot.State.TELL) speech.hold(now, now - last);
            last = now;
            speech.tick(store, now, o.state != OnFoot.State.ASK);
            Voice.Said s = speech.speaks(now);
            if (s != null && s != said && s.unit() != null) o.band.speaks(store, o.journey.party().indexOf(s.unit()), now, s.ms());
            else if (s != null && s != said) o.folk.does("Tally", "speaks", null, 0);       // the keeper, where he is there in person
            said = s;
        });
    }

    private void meeting(OnFoot o, Store<EntityStore> store, long now, Vector3d at, boolean calm) {
        if (gate.over()) {
            gate = null;
            save();
            return;
        }
        Clearing g = o.realm.clearings().getFirst();
        double fx = -Math.sin(g.yawOut()), fz = -Math.cos(g.yawOut()), dx = at.x - g.middle().x, dz = at.z - g.middle().z;
        for (Meeting.Act a : gate.tick(now, dx * fx + dz * fz, -dx * fz + dz * fx, calm)) {
            switch (a.what()) {
                case TURN -> {
                    BattleUnit u = o.band.members.get(a.seat());
                    named = voice.quiet();
                    u.sign = named ? called(u) : u.shown();
                    o.band.turn(store, a.seat(), Battle.yawToward(u.pos, at), o.band.clip(a.seat(), "talk"));
                }
                case JOIN -> {
                    if (!voice.quiet()) o.band.members.get(a.seat()).sign = o.band.members.get(a.seat()).shown();
                    o.band.call(store, a.seat());
                    o.log("%s walks with you", o.band.members.get(a.seat()).shown());
                }
                case CUT -> speech.cut(now);
                case SAY -> speech.lay(a.said());
            }
        }
    }

    /** By the fire: whoever he comes up to has a word for him, and those who sit there fall to talking. */
    private void night(OnFoot o, long now, Vector3d at) {
        if (o.at() == null || !o.at().kind().equals("camp")) return;
        double off = OnFoot.flat(at, o.at().fightAt());
        if (due && off <= HEARS) {
            due = false;
            speech.lay(voice.step(o.journey, now));
        }
        if (speech.busy()) {
            if (off > LOST && speech.speaks(now) != null && speech.speaks(now).kind() == Voice.Kind.TALK) {      // he has walked away from it
                voice.cut(now);
                speech.cut(now);
            }
            return;
        }
        if (off > HEARS) return;
        if (sat == 0) sat = now;
        Journey.Night n = o.journey.night();
        List<Integer> free = new ArrayList<>();
        for (Journey.Sleeper s : n.free()) free.add(s.seat());
        if (!fire && now - sat > 6000) {
            fire = true;
            List<Unit> awake = new ArrayList<>();
            for (int s : free) awake.add(o.journey.party().get(s));
            List<Voice.Said> talk = voice.fire(awake, now);
            if (!talk.isEmpty()) {
                speech.lay(talk);
                return;
            }
        }
        for (int s : free) {
            if (s == o.band.mine || greeted.contains(s) || o.band.members.get(s).pos.distance(at) > BESIDE) continue;
            greeted.add(s);
            speech.lay(voice.bark(o.journey.party().get(s), "camp", now));
            return;
        }
    }

    @Override
    public boolean use(OnFoot o) {
        return guarded("reading on", () -> {
            long now = System.currentTimeMillis(), ms = speech.next(now);
            if (ms == 0) return false;
            voice.sooner(now, ms);
            if (gate != null) gate.sooner(now, ms);
            return true;
        }, false);
    }

    @Override
    public String goal(OnFoot o) {
        return gate == null ? null : gate.goal();
    }

    @Override
    public boolean speaks(OnFoot o) {
        return speech.busy();
    }

    @Override
    public boolean holds(OnFoot o, int seat) {
        return gate != null && gate.place(seat) != null;
    }

    @Override
    public boolean calls(OnFoot o, int seat, String line) {
        return !voice.quiet() && guarded("somebody calls", () -> {
            speech.say(o.band.members.get(seat).shown(), line, 0);
            return true;
        }, false);
    }

    /** One line of theirs, now; whoever was speaking makes way. */
    @Override
    public boolean asked(OnFoot o, int seat) {
        return guarded("a word at the fire", () -> {
            long now = System.currentTimeMillis();
            band(o.band.members);
            Voice.Said word = voice.asked(o.journey.party().get(seat), "camp", now);
            if (word == null) return false;
            speech.clear();
            speech.lay(word);
            greeted.add(seat);
            save();
            return true;
        }, false);
    }

    @Override
    public void learned(OnFoot o, int seat, boolean form) {
        guarded("a word on what was learned", () -> {
            band(o.band.members);
            speech.lay(voice.bark(o.journey.party().get(seat), form ? "evolve" : "learn", System.currentTimeMillis()));
        });
    }

    @Override
    public void ends(OnFoot o) {
        guarded("the voice at a journey's end", () -> {
            ALL.remove(player.getUuid(), this);
            save();
            speech.close(o.world.getEntityStore().getStore());
        });
    }

    // ================================================================================= what a player has heard

    private static Path file(UUID player) {
        return Hotbars.dir.resolve("voices").resolve(player + ".json");
    }

    static Voice.Memory load(UUID player) {
        if (Hotbars.dir == null || !Files.exists(file(player))) return new Voice.Memory();
        try {
            return Voice.Memory.fromJson(JsonParser.parseString(Files.readString(file(player), StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException | RuntimeException e) {
            Quiet.once("reading what " + player + " has heard", e);
            return new Voice.Memory();
        }
    }

    private void save() {
        save(player.getUuid(), memory);
    }

    static void save(UUID player, Voice.Memory m) {
        if (Hotbars.dir == null) return;
        try {
            Path f = file(player), tmp = f.resolveSibling(f.getFileName() + ".tmp");
            Files.createDirectories(f.getParent());
            Files.writeString(tmp, m.toJson().toString(), StandardCharsets.UTF_8);
            Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException | RuntimeException e) {
            Quiet.once("keeping what a player has heard", e);
        }
    }

    /** The keeper's name has been found: from now on his plate says it everywhere. */
    static void named(UUID player) {
        Voices v = ALL.get(player);
        Voice.Memory m = v != null ? v.memory : load(player);
        if (m.ned) return;
        m.ned = true;
        save(player, m);
    }

    // ================================================================================= /rpg voice

    static final String USAGE = "/rpg voice on | bosses | off: who speaks unasked, on the road and in the fights. /rpg voice again forgets what you have heard.";

    /** /rpg voice: the setting, or a word on it. */
    static String command(PlayerRef player, String[] w) {
        Voices v = ALL.get(player.getUuid());
        Voice.Memory m = v != null ? v.memory : load(player.getUuid());
        if (w.length == 0) return "The voices are " + (m.mode == Voice.Mode.ALL ? "on" : m.mode == Voice.Mode.OFF ? "off" : "on for bosses only") + ". " + USAGE;
        if (w[0].equalsIgnoreCase("again")) {
            if (v != null) return "You are on a journey: the next one can begin as your first, /rpg voice again asks for it at home.";
            Voice.Memory fresh = new Voice.Memory();
            fresh.mode = m.mode;                            // (who speaks is a setting, nothing one has heard)
            save(player.getUuid(), fresh);
            return "You are new to the road again: at the next gate they are strangers.";
        }
        Voice.Mode mode = Voice.Mode.of(w[0]);
        if (mode == null) return USAGE;
        m.mode = mode;
        save(player.getUuid(), m);
        if (v != null && mode != Voice.Mode.ALL) v.speech.cut(System.currentTimeMillis());
        return mode == Voice.Mode.ALL ? "The band and the keeper speak." : mode == Voice.Mode.OFF ? "Nobody speaks unasked." : "They speak at bosses, and when a run is won or lost.";
    }
}
