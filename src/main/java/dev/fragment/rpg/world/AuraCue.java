package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import org.joml.Vector3d;

/**
 * What stays round a body while a blow is wound up or broken (look.json auras): a pulse on the creature that winds it up,
 * every other second for the whole round and quick on its turn; stars over the head of one whose blow was broken, until it
 * gets up; a red rim on the ground under everyone the blow will reach, from the round it is shown until it lands or breaks.
 * The body's pose itself is a clip (CLIP told, broken: ClipCue tells this class what it plays); the rims are the stage's
 * MARK threat and safe. One runner a fight plays them all, each system again when it is due: nothing here loops by itself,
 * so nothing can stay behind.
 */
final class AuraCue implements Runner {
    private final Battle b;

    AuraCue(Battle b) {
        this.b = b;
    }

    /** A clip cue was played on a unit: what is round it begins, quickens or ends with it. */
    void saw(BattleUnit u, String role, long now) {
        switch (role) {
            case "told", "broken" -> {
                if (!role.equals(u.aura)) {
                    u.aura = role;
                    u.auraNext = now;
                }
            }
            case "windup", "cast" -> {              // its turn: the pulse quickens until the blow has landed (MARK safe)
                if ("told".equals(u.aura)) {
                    u.aura = "now";
                    u.auraNext = now;
                }
            }
            case "break", "rise", "ease", "up", "down" -> u.aura = null;
            default -> { }                          // a hurt leaves it as it was
        }
        if (u.aura != null) watch();
    }

    /** One more wound-up blow will reach this unit, or one fewer. */
    void threat(BattleUnit u, boolean on) {
        u.threats = Math.max(0, u.threats + (on ? 1 : -1));
        if (!on) return;
        u.rimNext = 0;
        watch();
    }

    private void watch() {
        if (!b.runners.contains(this)) b.runners.add(this);
    }

    @Override
    public boolean run(long now) {
        boolean any = false;
        for (BattleUnit u : b.all()) {
            if (!u.live() || u.down) {
                u.aura = null;
                continue;
            }
            if (u.aura != null) {
                any = true;
                if (now >= u.auraNext) u.auraNext = now + play(u.aura, u);
            }
            if (u.threats > 0) {
                any = true;
                if (now >= u.rimNext) u.rimNext = now + play("threat", u);
            }
        }
        return any;
    }

    /** Plays one of look.json's auras at a unit; returns how long until it is due again, ms. */
    private long play(String name, BattleUnit u) {
        JsonObject o = b.look.aura(name);
        if (o == null) return 60_000;
        double up = o.get("up").getAsDouble() + (o.has("head") ? u.look.box().tall() * o.get("head").getAsDouble() : 0);
        EffectCue.particle(b, o.get("system").getAsString(), new Vector3d(u.pos).add(0, up, 0), o.has("seconds") ? o.get("seconds").getAsFloat() : 0f);
        return Math.round(o.get("every").getAsDouble() * 1000);
    }
}
