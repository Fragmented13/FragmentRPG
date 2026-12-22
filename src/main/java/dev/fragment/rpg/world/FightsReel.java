package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Clips;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * /rpg check 21 reel fights [names]: how fighters move, for one film. One creature after another stands before the player and
 * plays every beat it has in a fight, from the same data and the same sum the stage uses (Clips.motion): each move's
 * wind-up and blow, a hurt, the next one, a hard one, then what is its own (a blow wound up and held, broken, up again; a
 * Zombie down and up), and its fall. A dummy stands between: it flashes white at the very moment the stage puts the hit, so
 * the film shows whether a blow's contact and its hit are one. The log has every beat with its clip and times. Names (a word
 * of each: wolf, brute, mage) play those alone; heroes plays the classes, each as one of the band's people.
 */
final class FightsReel {
    private FightsReel() { }

    private static final long SETTLE = 2200, GAP = 350;

    static String play(Checks.Run r, String names) {
        return play(r, RpgPlugin.get().look(), names);
    }

    static String play(Checks.Run r, Look look, String names) {
        Rules k = Rules.play();
        RulesData data = RulesData.defaults();
        List<Unit> all = new ArrayList<>();
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(12);
        for (UnitDef d : data.enemies()) all.add(Unit.enemy(k, d, st, k.NORMAL, false, 4));
        for (UnitDef d : data.allies()) if (all.stream().noneMatch(u -> u.name.equals(d.name))) all.add(Unit.ally(k, d, 9));
        List<String> want = names.isBlank() ? List.of() : List.of(names.toLowerCase(Locale.ROOT).split("\\s+"));
        if (!want.isEmpty()) for (UnitDef d : data.heroes()) all.add(Unit.hero(k, d, 9));
        if (!want.isEmpty()) all.removeIf(u -> want.stream().noneMatch(w -> w.equals("heroes") ? u.hero : u.name.toLowerCase(Locale.ROOT).contains(w)));
        if (all.isEmpty()) return "/rpg check 21 reel fights [names]: none of the units is called that.";
        Ref<?>[] dummy = new Ref<?>[1];
        r.at(0, () -> dummy[0] = Checks.spawn(r, look.standIn(null), Checks.front(r, 3.2, 1.3), r.arena.enemyYaw, "flashes as the hit lands"));
        long t = 0;
        for (Unit u : all) t = one(r, look, k, data, u, dummy, t);
        long end = t;
        r.at(end, () -> Checks.ask(r, "That was every beat of " + all.size() + " fighters. Does each blow land as the dummy flashes, and which clip reads wrong?"));
        r.at(0, () -> Checks.ask(r, all.size() + " fighters, every beat they have in a fight, " + (end / 1000) + " s in all"));
        return null;
    }

    /** One fighter's beats from t on; when the next may stand there. */
    private static long one(Checks.Run r, Look look, Rules k, RulesData data, Unit u, Ref<?>[] dummy, long t) {
        Clips clips = Clips.defaults();
        Actions actions = Actions.defaults();
        Heroes.Person person = u.hero ? look.heroes.pick(u.name, 0) : null;          // a class in one of its people; a class with none, the stand-in
        Look.UnitLook l = person != null ? person.look() : u.hero ? look.standInLook(u.name) : look.unit(u.name);
        if (l == null || l.role() == null) return t;
        Ref<?>[] who = new Ref<?>[1];
        r.at(t, () -> who[0] = Checks.spawn(r, l.role(), Checks.front(r, 4.6, -0.4), r.arena.enemyYaw, u.name + ": comes in"));
        long now = t + SETTLE;
        Map<String, Integer> turns = new LinkedHashMap<>();
        List<Skill> moves = new ArrayList<>();
        if (u.hero || u.side == Unit.PARTY) for (UnitDef.Learn s : u.def.kit) moves.add(s.skill);
        for (UnitDef.Move m : u.def.ai) moves.add(m.skill);
        if (u.name.equals(Unit.BRUTE)) moves.add(data.skill(Intent.BURST));
        if (u.name.equals(Unit.CHIEFTAIN)) moves.add(data.skill(Intent.EARTHSPLITTER));
        if (u.hero && u.sig != null) moves.add(u.sig);
        List<String> done = new ArrayList<>();
        for (Skill s : moves) {
            Actions.Plan p = actions.plan(k, u, s, false, 1);
            boolean attack = s.kind == Skill.Kind.ATTACK, dash = attack && p.reach.equals("dash");
            Clips.Motion m = clips.motion(u, s.name, s.magic || !attack || !dash, dash, p, 0, x -> turns.merge(x, 1, Integer::sum) - 1);
            if (m.strike() == null) continue;
            String key = m.strike().name() + (m.whole() || m.gather() == null ? "" : m.gather().name());
            if (done.contains(key)) continue;               // a move that looks as one before it
            done.add(key);
            if (s.omen) {                                    // shown a round ahead: held, hit while it holds, then it lands
                now = beat(r, look, u, who, now, "told", null, 1600, "winds up " + s.name);
                now = beat(r, look, u, who, now, "hurt-told", null, 0, "is hit while it winds up");
                now = beat(r, look, u, who, now, "told", null, 900, "winds up still");
            }
            String line = String.format("%s: %s at 0, %s from %d, contact %d of %d, the hit at %d", s.name, m.whole() || m.gather() == null ? "(no clip)" : m.gather().name(),
                    m.strike().name(), m.starts(), m.strike().contact(), m.strike().ms(), m.moment());
            if (!m.whole() && m.gather() != null) clip(r, u, who, now, m.gather().name(), line);
            else r.at(now, () -> say(r, who, u.name + " " + line));
            if (m.run()) r.at(now + m.windup(), () -> stop(r, who));
            clip(r, u, who, now + m.starts(), m.strike().name(), null);
            r.at(now + m.moment(), () -> hit(r, look, actions, dummy));
            now += m.moment() + Math.max(500, m.strike().ms() - m.strike().contact()) + GAP;
        }
        for (String role : new String[]{"hurt", "hurt", "hurt-heavy", "hurt-burn"}) now = beat(r, look, u, who, now, role, turns, 0, role);
        if (clips.has(u, "broken", null)) {
            now = beat(r, look, u, who, now, "told", null, 1000, "winds up");
            now = beat(r, look, u, who, now, "break", null, -(int) GAP, "is broken");
            now = beat(r, look, u, who, now, "broken", null, 2000, "stays down until its turn");
            now = beat(r, look, u, who, now, "rise", null, 0, "gets up");
        }
        if (clips.has(u, "fall", null)) {
            now = beat(r, look, u, who, now, "fall", null, -(int) GAP - Actions.TICK, "falls");
            now = beat(r, look, u, who, now, "stand", null, 0, "stands back up");
        }
        now = beat(r, look, u, who, now, "down", null, 0, "falls for good");
        r.at(now - GAP, () -> {
            Ref<EntityStore> e = ref(who);
            if (e == null) return;
            r.store().removeEntity(e, RemoveReason.REMOVE);
            r.spawned.remove(e);
        });
        return now + 300;
    }

    /** One clip of a role with what is round the body then; when the next beat may come. hold: how long a loop is held, or what is added to the clip's length. */
    private static long beat(Checks.Run r, Look look, Unit u, Ref<?>[] who, long at, String role, Map<String, Integer> turns, int hold, String what) {
        Clips.Clip c = Clips.defaults().of(u, role, null, turns == null ? 0 : turns.merge(role, 1, Integer::sum) - 1);
        if (c == null || c.none()) return at;
        clip(r, u, who, at, c.name(), what + ": " + c.name() + ", " + c.ms() + " ms" + (c.loops() ? ", held" : ""));
        JsonObject aura = look.aura(role), rim = look.aura("threat");
        if (aura != null) r.at(at, () -> {
            Ref<EntityStore> e = ref(who);
            TransformComponent tc = e == null ? null : r.store().getComponent(e, TransformComponent.getComponentType());
            Look.UnitLook l = look.unit(u.name);
            double up = aura.get("up").getAsDouble() + (aura.has("head") && l != null ? l.box().tall() * aura.get("head").getAsDouble() : 0);
            if (tc != null) particle(r, aura.get("system").getAsString(), new Vector3d(tc.getPosition()).add(0, up, 0));
            if (role.equals("told") && rim != null) particle(r, rim.get("system").getAsString(), Checks.front(r, 3.2, 1.3).add(0, 0.03, 0));
        });
        return at + (c.loops() ? Math.max(hold, 0) : Math.max(200, c.ms() + GAP + hold));
    }

    private static void particle(Checks.Run r, String system, Vector3d at) {
        try {
            ParticleUtil.spawnParticleEffect(system, at, 0f, 0f, 0f, 1f, 0f, r.store());
        } catch (RuntimeException e) {
            Quiet.once("particle " + system, e);
        }
    }

    /** A clip at a time, and a line of what it is, over the creature and in the log. */
    private static void clip(Checks.Run r, Unit u, Ref<?>[] who, long at, String clip, String line) {
        r.at(at, () -> {
            Ref<EntityStore> e = ref(who);
            if (e == null) return;
            boolean ok = ClipCue.play(r.store(), e, Look.Clip.parse(clip));
            if (line != null) say(r, who, u.name + " " + line);
            if (!ok) Checks.log(21, "%s: %s was NOT sent", u.name, clip);
        });
    }

    private static void say(Checks.Run r, Ref<?>[] who, String line) {
        Ref<EntityStore> e = ref(who);
        if (e != null) Checks.label(r, e, line.length() > 60 ? line.substring(0, 60) : line);
        Checks.log(21, "%s", line);
    }

    private static void stop(Checks.Run r, Ref<?>[] who) {
        Ref<EntityStore> e = ref(who);
        if (e != null) Battle.settle(r.store(), e);
    }

    /** The moment the stage puts the hit: the dummy flashes as a target does, with a plain hit's sound. */
    private static void hit(Checks.Run r, Look look, Actions actions, Ref<?>[] dummy) {
        Ref<EntityStore> e = ref(dummy);
        if (e != null && look.flash() != null) TintCue.effect(r.store(), e, look.flash(), actions.flash / 1000f);
        String sound = look.sound("hit", "plain");
        if (sound != null) SoundCue.sound(r.player, sound, 1f, 1f);
    }

    @SuppressWarnings("unchecked")
    private static Ref<EntityStore> ref(Ref<?>[] held) {
        Ref<EntityStore> e = (Ref<EntityStore>) held[0];
        return e != null && e.isValid() ? e : null;
    }
}
