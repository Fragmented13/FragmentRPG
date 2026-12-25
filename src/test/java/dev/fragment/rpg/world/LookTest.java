package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Stage;

import java.util.HashSet;
import org.joml.Vector3d;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

/**
 * look.json and clips.json against the rules' data: a shown name is given for a move its unit really has, a flight is
 * named for an element, and the hero has what it needs to fall and lie (P3.0, faults 2, 4 and 7).
 */
class LookTest {
    private final Look look = Look.load();
    private final RulesData data = RulesData.defaults();
    private final Kit kit = Kit.load();

    @Test
    void aShownNameIsForAMoveItsUnitHas() {
        assertEquals("Chop", look.shown("Trork Warrior", "Bite"));
        assertEquals("Heavy Swing", look.shown("Trork Warrior", "Heavy Swing"));
        assertEquals("Bite", look.shown("Wolf", "Bite"));
        assertEquals("Bite", look.shown(null, "Bite"));
        assertNull(look.shown("Wolf", null));
        int seen = 0;
        JsonObject names = look.look.getAsJsonObject("names");
        for (Map.Entry<String, JsonElement> unit : names.entrySet()) {
            if (unit.getKey().equals("about")) continue;
            UnitDef def = def(unit.getKey());
            assertNotNull(def, "look.json names a unit the rules do not have: " + unit.getKey());
            Set<String> moves = new HashSet<>();
            for (UnitDef.Move m : def.ai) moves.add(m.skill.name);
            for (UnitDef.Learn l : def.kit) moves.add(l.skill.name);
            if (def.sig != null) moves.add(def.sig.name);
            for (Map.Entry<String, JsonElement> move : unit.getValue().getAsJsonObject().entrySet()) {
                assertTrue(moves.contains(move.getKey()), unit.getKey() + " has no move named " + move.getKey());
                String shown = move.getValue().getAsString();
                // what it shows must have its picture: a renamed move is renamed to look right (its name is live text since Dec 22)
                String key = look.moveKey(shown);
                assertNotNull(key, "the shown name " + shown + " has no key in look.json kit.moves");
                assertTrue(kit.has("Skill_" + key) && kit.has("Mini_" + key), "the kit has no picture for " + shown);
                seen++;
            }
        }
        assertTrue(seen >= 1);
    }

    /**
     * Where a hit lands (0.1.17): ice lands as the ice impact, and a wolf's and a bear's blows as the claw swipe,
     * named by unit and move, but for a wolf's Bite, which is a bite (Angel, Dec 5: "either claws or a bite"; 0.1.20);
     * whoever else has a move of the same name keeps its element's (the Trork's Bite is a chop). Every name there is
     * a move its unit has and a prop that is in the pack, fitted to a unit, and no trial.
     */
    @Test
    void aWolfAndABearStrikeWithClawsAndIceLandsAsTheImpact() {
        assertEquals("Rpg_Prop_Ice_Impact", look.effect("land", "ice"));
        assertEquals("Rpg_Prop_Bite", look.lands("Wolf", "Bite"));
        assertEquals("Rpg_Prop_Claw_Swipe", look.lands("Wolf", "Strike"));
        assertEquals("Rpg_Prop_Claw_Swipe", look.lands("Wolf", "Rend"));
        assertEquals("Rpg_Prop_Claw_Swipe", look.lands("Bear", "Maul"));
        assertEquals("Rpg_Prop_Claw_Swipe", look.lands("Bear", "Strike"));
        assertEquals("Rpg_Prop_Axe_Chop", look.lands("Trork Warrior", "Bite"), "a chop is an axe's (Dec 24)");
        assertEquals("Rpg_Prop_Arrow_Hit", look.lands("Skeleton Archer", "Shot"));
        assertEquals("Rpg_Prop_Arcane_Hit", look.lands("Mage", "Strike"));
        assertEquals("Rpg_Prop_Fire_Burst", look.effect("land", "fire"));
        assertEquals("Rpg_Prop_Rot_Fist", look.lands("Aberrant Brute", "Heavy Swing"), "a fist is no blade");
        assertEquals("Rpg_Prop_Rot_Bite", look.lands("Zombie", "Bite"), "the dead bite with teeth gone brown (Dec 24)");
        assertNull(look.lands("Wolf", "Howl"));
        assertNull(look.lands("Bear", null));
        assertNull(look.lands(null, "Bite"));
        assertNull(look.lands("about", "Bite"));
        int seen = 0;
        JsonObject lands = look.look.getAsJsonObject("lands");
        for (Map.Entry<String, JsonElement> unit : lands.entrySet()) {
            if (unit.getKey().equals("about")) continue;
            Set<String> moves = new HashSet<>();
            int kinds = 0;
            // one name can be an enemy and an ally (a wolf): a move of either
            for (UnitDef d : defs(unit.getKey())) {
                kinds++;
                for (UnitDef.Move m : d.ai) moves.add(m.skill.name);
                for (UnitDef.Learn l : d.kit) moves.add(l.skill.name);
                if (d.sig != null) moves.add(d.sig.name);
            }
            if (LandsTest.creatures().containsKey(unit.getKey())) {     // one of the three lands' (rules/content/foes.json)
                kinds++;
                moves.addAll(LandsTest.creatures().get(unit.getKey()));
            }
            if (unit.getKey().equals("Aberrant Brute")) moves.add(dev.fragment.rpg.rules.Intent.BURST);                       // what the rules show for them of themselves
            if (unit.getKey().equals("Trork Chieftain")) moves.add(dev.fragment.rpg.rules.Intent.EARTHSPLITTER);              // (Rules.BLOAT, EARTHSPLIT)
            assertTrue(kinds > 0, "look.json lands names a unit the rules do not have: " + unit.getKey());
            for (Map.Entry<String, JsonElement> move : unit.getValue().getAsJsonObject().entrySet()) {
                assertTrue(moves.contains(move.getKey()), unit.getKey() + " has no move named " + move.getKey());
                hitProp(move.getValue().getAsString(), unit.getKey() + "'s " + move.getKey());
                seen++;
            }
        }
        assertTrue(seen >= 5, "a wolf's three blows and a bear's two");
        hitProp(look.effect("land", "ice"), "ice");
    }

    /** A hit's prop: in the pack, hung at a chest's height, fitted to a unit, and no trial. */
    private static void hitProp(String id, String whose) {
        Prop.Def def = Prop.def(id);
        assertNotNull(def, whose + " lands as " + id + ", which props.json does not have");
        assertTrue(!def.trial(), whose + " lands as a trial: " + id);
        assertTrue(!def.ground() && def.fits() > 0 && def.front() > 0, id + " is no hit: it stands on the ground or has no fit");
        assertTrue(!id.endsWith("_L"), whose + " lands as " + id + ", a twin: look.json names the prop, and a fight takes its twin for an enemy's blow");
    }

    private java.util.List<UnitDef> defs(String name) {
        java.util.List<UnitDef> out = new java.util.ArrayList<>();
        for (UnitDef d : data.enemies()) if (d.name.equals(name)) out.add(d);
        for (UnitDef d : data.allies()) if (d.name.equals(name)) out.add(d);
        for (UnitDef d : data.heroes()) if (d.name.equals(name)) out.add(d);
        if (out.isEmpty() && name.equals("Ranger")) out.add(data.hero(name));     // (R3) the class behind her key
        if (out.isEmpty() && name.equals("Skald")) out.add(data.hero(name));      // (R6) the class behind her key
        return out;
    }

    private UnitDef def(String name) {
        for (UnitDef d : data.enemies()) if (d.name.equals(name)) return d;
        for (UnitDef d : data.allies()) if (d.name.equals(name)) return d;
        for (UnitDef d : data.heroes()) if (d.name.equals(name)) return d;
        return null;
    }

    @Test
    void aBoltFliesForTheElementsThatHaveAModel() {
        // since Dec 24 every one of them is a body of ours (rpg/casts.json, CastsTest) but arcane's
        assertEquals("Rpg_Cast_Arrow", look.flight("plain"));
        assertEquals("Rpg_Cast_Ice", look.flight("ice"));
        assertEquals("Rpg_Cast_Fire", look.flight("fire"));
        assertEquals("Rpg_Cast_Light", look.flight("light"));
        assertEquals("Rpg_Cast_Storm", look.flight("wind"));
        assertEquals("Rpg_Cast_Stone", look.flight("earth"));
        // 0.1.29: the game's void blast (its Fireball model in the void texture, two violet ribbons; read in Assets.zip
        // 0.7.7), where an arcane bolt was three puffs of the lime Flying_Orb
        assertEquals("Eye_Void_Blast", look.flight("arcane"));
        assertNull(look.flight("about"));
        assertNull(look.flight(null));
    }

    @Test
    void aStandInCanBeTriedByNameAndOnlyANameThatIsThere() {
        Look l = Look.load();
        assertNull(l.name("flight.ice", "Ice_Ball"));
        assertEquals("Ice_Ball", l.flight("ice"));
        assertNull(l.name("effects.land.ice", "Effect_Snow_Impact"));
        assertEquals("Effect_Snow_Impact", l.effect("land", "ice"));
        assertNotNull(l.name("flight.water", "Ice_Ball"), "a key that is not there is refused");
        assertNotNull(l.name("flight", "Ice_Ball"));
        assertNotNull(l.name("kit.heads.Wolf_Black", "x"), "what is not a name is refused");
        assertEquals("Rpg_Cast_Ice", look.flight("ice"), "another copy of the file is untouched");
    }

    /**
     * A hit's tint starts with a white flash (P3 rule 2; 0.1.22): the pack's entity effect for it is there and names
     * a ModelVFX that is there and white from its first frame; every element has its colour for the rest but a plain
     * blow, which only flashes.
     */
    @Test
    void aHitFlashesThenShowsItsElementsColourAndAPlainBlowOnlyFlashes() throws java.io.IOException {
        assertEquals("FragmentRPG_Flash", look.flash());
        java.nio.file.Path fx = java.nio.file.Path.of("assets/Server/Entity/Effects/FragmentRPG", look.flash() + ".json");
        assertTrue(java.nio.file.Files.exists(fx), "the pack has no entity effect " + look.flash());
        JsonObject effect = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(fx)).getAsJsonObject();
        String vfx = effect.getAsJsonObject("ApplicationEffects").get("ModelVFXId").getAsString();
        java.nio.file.Path model = java.nio.file.Path.of("assets/Server/Entity/ModelVFX/FragmentRPG", vfx + ".json");
        assertTrue(java.nio.file.Files.exists(model), "the flash names a ModelVFX the pack does not have: " + vfx);
        JsonObject m = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(model)).getAsJsonObject();
        assertEquals("PostColor", m.get("SwitchTo").getAsString());
        dev.fragment.rpg.stage.Actions actions = dev.fragment.rpg.stage.Actions.defaults();
        JsonObject range = m.getAsJsonObject("AnimationRange");
        assertTrue(range.get("X").getAsDouble() == 1.0 && range.get("Y").getAsDouble() == 1.0, "the flash is white from its first frame");
        assertTrue(actions.flash >= 33 && actions.flash <= 133, "a flash is one to four ticks: " + actions.flash + " ms");
        assertTrue(look.bare("plain"), "a plain blow has no colour of its own");
        for (String element : new String[]{"fire", "ice", "arcane", "earth", "wind", "light"}) {
            assertTrue(!look.bare(element), element + " has its colour after the flash");
            String id = "FragmentRPG_Tint_" + Character.toUpperCase(element.charAt(0)) + element.substring(1);
            assertTrue(java.nio.file.Files.exists(java.nio.file.Path.of("assets/Server/Entity/Effects/FragmentRPG", id + ".json")), "no tint for " + element);
        }
        assertTrue(!look.bare(null) && !look.bare("about"));
        Look l = Look.load();
        assertNull(l.name("flash.effect", "FragmentRPG_Trial_Flash_Hot70"), "another flash can be tried for a session (/rpg look)");
        assertEquals("FragmentRPG_Trial_Flash_Hot70", l.flash());
    }

    /**
     * A landing's picture has its sound where no blow is known (the checks play them), a weight has its layer, and a role
     * of the table is found by its name alone (SoundTest holds what every name is).
     */
    @Test
    void aLandingsPictureHasItsSoundAndAWeightHasItsLayer() {
        assertEquals("SFX_Rpg_Hit_Claw_Light", look.landSound("Rpg_Prop_Claw_Swipe"));
        assertEquals("SFX_Rpg_Hit_Bite_Light", look.landSound("Rpg_Prop_Bite"));
        assertNull(look.landSound("Rpg_Prop_Ice_Impact"), "ice sounds as ice");
        assertNull(look.landSound("Impact_Mace_Basic"));
        assertNull(look.landSound("about"));
        assertNull(look.landSound(null));
        JsonObject by = look.look.getAsJsonObject("sounds").getAsJsonObject("lands");
        int seen = 0;
        for (Map.Entry<String, JsonElement> e : by.entrySet()) {
            if (e.getKey().equals("about")) continue;
            Prop.Def def = Prop.def(e.getKey());
            assertNotNull(def, "sounds.lands names what is no prop: " + e.getKey());
            assertTrue(!def.trial() && !def.id().endsWith("_L"), e.getKey() + " is a trial or a twin");
            seen++;
        }
        assertEquals(4, seen);
        for (String role : new String[]{"hit-heavy", "hit-crit", "hit-kill"}) {
            assertNotNull(look.sound(role, null), role);
            assertEquals(look.sound(role, null), look.sound(role, "fire"), "a layer is the same under every element");
        }
        assertEquals(1f, look.volume("hit"));
        assertEquals(1f, look.volume(null));
        assertNull(look.sound("lands", null), "the table of prop sounds is no role");
        assertNull(look.sound("volume", null));
        assertNull(look.sound("units", null), "nor is any other table");
        Look l = Look.load();
        assertNull(l.name("sounds.hit-crit", "SFX_Ice_Break"), "a layer can be tried for a session (/rpg look)");
        assertEquals("SFX_Ice_Break", l.sound("hit-crit", null));
    }

    /**
     * A flying model leaves early enough to be seen arriving with its hit: the client shows it late (look.json
     * flight.lead), and it never flies its way in under half the travel. A shake has a beat for every 66 ms.
     */
    @Test
    void aBoltLeadsItsHitAndAShakeHasItsBeats() {
        assertEquals(80, look.flightLead());
        assertNull(look.flight("lead"), "the lead is no element");
        assertEquals(80, EffectCue.flightMs(160, 80), "a Frost Bolt");
        assertEquals(120, EffectCue.flightMs(200, 80), "a Fireball");
        assertEquals(60, EffectCue.flightMs(120, 80), "never under half the travel");
        assertEquals(420, EffectCue.flightMs(500, 80), "an arrow");
        assertEquals(160, EffectCue.flightMs(160, 0));
        assertEquals(1, EffectCue.flightMs(0, 80));
        dev.fragment.rpg.stage.Actions a = dev.fragment.rpg.stage.Actions.defaults();
        assertEquals(1, BattleCamera.beats(a.light.shake()));
        assertEquals(2, BattleCamera.beats(a.heavy.shake()));
        assertEquals(3, BattleCamera.beats(a.crit.shake()));
        assertEquals(4, BattleCamera.beats(a.kill.shake()));
        assertEquals(1, BattleCamera.beats(0), "an old cue with no length is one throw, as a jolt was");
    }

    /**
     * The camera keeps where the client's picture is by the client's own law, so that a shake can ride on a glide:
     * of the way left, a share of the lerp speed goes every sixtieth of a second (at 0.12, 0.77 of it is left after
     * a thirtieth, as measured in a recording on Dec 5); a speed of 1 is there at once; the yaw goes the short way.
     */
    /**
     * A hit's stop stops the client's glide (check 18 stop, Dec 5), so the camera's own clock stands still through
     * it: what it counts on that clock, where the picture is and which beat a shake is on, waits the stop out.
     */
    @Test
    void theCamerasClockStandsStillThroughAStop() {
        BattleCamera c = new BattleCamera(null);
        assertEquals(1000, c.clock(1000), "with no stop it is the world's time");
        c.pause(1033);
        assertEquals(1033, c.clock(1033));
        assertEquals(1033, c.clock(1100), "inside a stop it stands still");
        c.pause(1080);
        assertEquals(1033, c.clock(1120), "a stop that is on is not begun again");
        c.resume(1133);
        assertEquals(1100, c.clock(1200), "after it, it runs on from where it stood: 100 ms were lost");
        c.resume(1250);
        assertEquals(1150, c.clock(1250), "giving time back twice loses nothing more");
        c.pause(1300);
        c.resume(1366);
        assertEquals(1234, c.clock(1400), "the stops add up: 100 and 66 ms");
        // a stop is whole ticks, a beat of a shake two: a heavy hit's stop (66 ms) is one beat, a kill's (133) two
        assertEquals(1, BattleCamera.beats(66));
        assertEquals(2, BattleCamera.beats(133));
    }

    /** A stop's own bounds are the time lever's (TempoTest); the fight's are the stage's (BarTest). Here: what the world reads of them. */
    @Test
    void aStopBeginsATickAfterItsHit() {
        dev.fragment.rpg.stage.Actions a = dev.fragment.rpg.stage.Actions.defaults();
        assertEquals(RpgPlugin.TICK_MS, a.stopAfter, "the world's tick and the stage's are one");
        assertEquals(RpgPlugin.TICK_MS, dev.fragment.rpg.stage.Actions.TICK);
    }

    @Test
    void aGlideIsTheClientsLaw() {
        double[] shown = {0, 0, 0, 0, 0}, goal = {10, 2, -4, 0.5, -0.2};
        BattleCamera.glide(shown, goal, 0.12f, 1000 / 30);
        assertEquals(10 * (1 - Math.pow(0.88, 1.98)), shown[0], 1e-6);
        assertEquals(0.2255, shown[0] / 10, 0.003, "a thirtieth of a second at 0.12 covers 22.5 percent of the way");
        assertEquals(shown[0] / 10, shown[3] / 0.5, 1e-9, "every part of the pose goes the same share");
        for (int i = 0; i < 29; i++) BattleCamera.glide(shown, goal, 0.12f, 1000 / 30);
        assertEquals(10, shown[0], 0.01, "a glide at 0.12 is over within a second");
        double[] at = {0, 0, 0, 0, 0};
        BattleCamera.glide(at, goal, 1f, 1);
        assertEquals(10, at[0], 1e-12, "a speed of 1 is there at once");
        double[] still = {1, 1, 1, 1, 1};
        BattleCamera.glide(still, goal, 0.12f, 0);
        assertEquals(1, still[0], 1e-12, "no time, no way");
        double[] turn = {0, 0, 0, 3.0, 0}, round = {0, 0, 0, -3.0, 0};
        BattleCamera.glide(turn, round, 0.5f, 1000 / 60);
        double turned = Math.atan2(Math.sin(turn[3] - 3.0), Math.cos(turn[3] - 3.0));
        assertTrue(turned > 0 && turned < 0.29, "from 3.0 to -3.0 radians is a short way through pi, not the long way back through 0: turned " + turned);
        Vector3d from = new Vector3d(0, 3, 0), to = new Vector3d(0, 0, -3);
        double[] pose = new double[5];
        BattleCamera.pose(from, to, pose);
        assertEquals(0, pose[3], 1e-9, "looking along -z is yaw 0");
        assertEquals(-Math.PI / 4, pose[4], 1e-9, "looking down at 45 degrees");
    }

    @Test
    void theHeroCanFallAndLie() {
        assertNotNull(look.player.clips().get("down"), "the player has no down clip: the hero would stand at 0 health");
        assertNotNull(look.player.clips().get("lie"), "the player has no lying clip: the hero would stand up again");
        assertNull(look.player.clips().get("down").set(), "the hero's down clip is one of its model's own sets");
        assertTrue(look.player.downMs() >= 300 && look.player.downMs() <= 700, "the hero's fall lasts " + look.player.downMs() + " ms");
    }

    /**
     * A model of ours that a unit wears (clips.json "model"; 0.1.34, the Ghoul's standing idle): it is in the pack, a
     * child of the creature's own model, every clip it names is in the pack and loops back to where it began, and the
     * unit's box is the one written beside the pose in tools/stand_rpg.py.
     */
    @Test
    void aModelOfOursIsInThePackAndItsIdleLoops() throws java.io.IOException {
        java.nio.file.Path root = java.nio.file.Path.of("assets");
        int seen = 0;
        for (Map.Entry<String, JsonElement> e : look.clips.getAsJsonObject("units").entrySet()) {
            JsonObject u = e.getValue().getAsJsonObject();
            if (!u.has("model")) continue;
            String model = u.get("model").getAsString();
            java.nio.file.Path file = root.resolve("Server/Models/" + model + ".json");
            assertTrue(java.nio.file.Files.exists(file), e.getKey() + " wears " + model + ", which the pack does not have");
            JsonObject m = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(file)).getAsJsonObject();
            assertEquals(u.get("role").getAsString(), m.get("Parent").getAsString(), model + " is a child of its creature's own model");
            assertEquals(model, look.dressed(u.get("role").getAsString()).model(), "a check that spawns the role dresses it too");
            for (Map.Entry<String, JsonElement> set : m.getAsJsonObject("AnimationSets").entrySet()) {
                for (JsonElement a : set.getValue().getAsJsonObject().getAsJsonArray("Animations")) {
                    String path = a.getAsJsonObject().get("Animation").getAsString();
                    java.nio.file.Path clip = root.resolve("Common/" + path);
                    assertTrue(java.nio.file.Files.exists(clip), set.getKey() + " plays " + path + ", which the pack does not have");
                    assertTrue(a.getAsJsonObject().get("Looping").getAsBoolean(), set.getKey() + " is an idle: it loops");
                    JsonObject anim = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(clip)).getAsJsonObject();
                    int length = anim.get("duration").getAsInt();
                    for (Map.Entry<String, JsonElement> node : anim.getAsJsonObject("nodeAnimations").entrySet()) {
                        for (String kind : new String[]{"position", "orientation"}) {
                            var keys = node.getValue().getAsJsonObject().getAsJsonArray(kind);
                            if (keys.size() < 2) continue;
                            JsonObject first = keys.get(0).getAsJsonObject(), last = keys.get(keys.size() - 1).getAsJsonObject();
                            assertEquals(0, first.get("time").getAsInt());
                            assertEquals(length, last.get("time").getAsInt(), node.getKey() + " " + kind + " is keyed to the loop's end");
                            assertEquals(first.get("delta"), last.get("delta"), node.getKey() + " " + kind + " ends where it began");
                        }
                    }
                }
            }
            seen++;
        }
        assertEquals(1, seen, "one unit wears a model of ours: the Ghoul");
        Stage.Size ghoul = look.unit("Ghoul").box();
        assertEquals(new Stage.Size(1.04, 0.38, 0.69, 2.19), new Stage.Size(ghoul.nose(), ghoul.tail(), ghoul.halfWide(), ghoul.tall()), "the Ghoul's box is its stand's (tools/stand_rpg.py)");
    }

    /**
     * No hero shows the Mage's staff for a move of its own (night K1, Dec 16): every skill a class learns and its
     * Signature has a picture of its own for that class, the Mage's Strike being the staff itself; every class has its
     * cell for the first question and its face; every card shows the one skill it changes or its tag's mark, and every
     * evolution its base skill's picture.
     */
    @Test
    void noHeroMoveCardOrClassShowsTheStaff() {
        RulesData data = RulesData.defaults();
        // the classes offered, and the Ranger behind her switch (RANGER=0 by default: not offered, but held to it all the
        // same, so the day she is offered no cell of hers shows the Mage's staff; night K2)
        java.util.List<UnitDef> all = new java.util.ArrayList<>(data.heroes());
        assertTrue(all.stream().noneMatch(h -> h.name.equals("Ranger")), "the Ranger stays unoffered");
        all.add(data.hero("Ranger"));
        // and the Skald behind hers (SKALD=0 by default; night K3), held to the same
        assertTrue(all.stream().noneMatch(h -> h.name.equals("Skald")), "the Skald stays unoffered");
        all.add(data.hero("Skald"));
        Deck deck = new Deck(dev.fragment.rpg.rules.Rules.defaults(), dev.fragment.rpg.stage.Actions.defaults(), look, kit);
        for (UnitDef d : all) {
            Set<String> moves = new HashSet<>();
            for (UnitDef.Learn l : d.kit) moves.add(l.skill.name);
            if (d.sig != null) moves.add(d.sig.name);
            for (String m : moves) {
                String key = look.moveKey(d.name, look.shown(d.name, m));
                assertNotNull(key, d.name + "'s " + m + " has no picture");
                assertTrue(kit.has("Skill_" + key), d.name + "'s " + m + ": no Skill_" + key);
                if (!(d.name.equals("Mage") && m.equals("Strike"))) assertTrue(!key.equals("Strike"), d.name + "'s " + m + " shows the staff");
            }
            assertTrue(kit.has(look.roadPiece(dev.fragment.rpg.stage.Road.CLASS + d.name)), d.name + ": no cell for the first question");
            assertEquals("Class_" + d.name, look.roadPiece(dev.fragment.rpg.stage.Road.CLASS + d.name));
            assertEquals("Face_" + d.name, look.classFace(d.name));
            assertTrue(kit.has("Face_" + d.name));
            if (d.power != null) {
                String pp = deck.powerPiece(d.power);
                assertTrue(kit.has(pp) && !pp.equals("Skill_Strike"), d.name + "'s power " + d.power.label + " shows " + pp);
            }
        }
        assertEquals("Shot", look.moveKey("Ranger", "Strike"), "her Strike is the arrow");
        assertEquals("Skill_Steady", deck.powerPiece(UnitDef.Power.STEADY));
        Set<String> hers = new HashSet<>();
        for (String m : new String[]{"Strike", "Aimed Shot", "Pinning Shot", "Arrow Rain", "Quarry", "Piercing Shot", "Skyfall"})
            hers.add(look.moveKey("Ranger", m));
        hers.add("Steady");
        assertEquals(8, hers.size(), "each of her moves and her power has its own picture: " + hers);
        assertEquals("Sceptre", look.moveKey("Skald", "Strike"), "her Strike is a spell: the sceptre, as the Healer's");
        assertEquals("Skill_Encore", deck.powerPiece(UnitDef.Power.ENCORE));
        Set<String> skald = new HashSet<>();
        for (String m : new String[]{"War Chant", "Jeer", "Rousing Air", "Tempo", "Dirge", "Anthem"}) skald.add(look.moveKey("Skald", m));
        skald.add("Encore");
        assertEquals(7, skald.size(), "each of her own moves and her power has its own picture: " + skald);
        for (String t : new String[]{"verse", "jeer", "tempo", "fate"}) {
            String piece = look.roadPiece(dev.fragment.rpg.stage.Road.TAG + t);
            assertTrue(piece != null && kit.has(piece) && !piece.equals("Skill_Strike"), "her tag " + t + " shows " + piece);
        }
        assertEquals("Card_Verse", look.roadPiece(dev.fragment.rpg.stage.Road.TAG + "verse"));
        assertEquals("Card_Jeer", look.roadPiece(dev.fragment.rpg.stage.Road.TAG + "jeer"));
        assertEquals("Card_Tempo", look.roadPiece(dev.fragment.rpg.stage.Road.TAG + "tempo"));
        assertEquals("Blade", look.moveKey("Warrior", "Strike"));
        assertEquals("Blade", look.moveKey("Tank", "Strike"));
        assertEquals("Sceptre", look.moveKey("Healer", "Strike"));
        assertEquals("Strike", look.moveKey("Mage", "Strike"));
        assertEquals("Strike", look.moveKey(null, "Strike"));
        dev.fragment.rpg.rules.Cards cards = dev.fragment.rpg.rules.Cards.defaults();
        int ones = 0;
        for (dev.fragment.rpg.rules.Cards.Card c : cards.cards.values()) {
            String pic = dev.fragment.rpg.stage.Road.cardPicture(c);
            String piece;
            if (pic.startsWith(dev.fragment.rpg.stage.Road.SKILL)) {
                ones++;
                piece = "Skill_" + look.moveKey(c.cls(), pic.substring(dev.fragment.rpg.stage.Road.SKILL.length()));
            } else {
                piece = look.roadPiece(pic);
            }
            assertTrue(kit.has(piece) && !piece.equals("Skill_Strike"), c.id() + " shows " + piece);
        }
        assertTrue(ones >= 2, "Radiance and Lightning Rod show the skill they change");
        assertEquals("Smite", dev.fragment.rpg.stage.Road.cardSkill(cards.card("Radiance")));
        assertEquals("Slam", dev.fragment.rpg.stage.Road.cardSkill(cards.card("Lightning Rod")));
        assertNull(dev.fragment.rpg.stage.Road.cardSkill(cards.card("Shield Slam")), "two skills: its tag");
        assertNull(dev.fragment.rpg.stage.Road.cardSkill(cards.card("Kindly Light")), "a Strike: its tag");
        for (String t : new String[]{"bow", "hunt", "mark"}) assertTrue(kit.has(look.roadPiece(dev.fragment.rpg.stage.Road.TAG + t)), t);
        for (dev.fragment.rpg.rules.Cards.Evo e : cards.evos.values()) {
            String key = look.moveKey(e.cls(), e.base());
            assertTrue(key != null && !key.equals("Strike") && kit.has("Skill_" + key), e.id() + "'s base " + e.base() + " has no picture");
        }
        noCreatureOrAllyMoveShowsTheStaff(data);
    }

    /**
     * The moves left on the staff on purpose, by unit and move, each with its reason (night K4, Dec 17). None: every
     * creature's and ally's move has a picture of its own idea. A move put here is let through the checks below.
     */
    private static final Map<String, String> LEFT_ON_THE_STAFF = Map.of();

    /**
     * No creature's or ally's move shows the Mage's staff (night K4, Dec 17): an enemy's shown move (its plate and its
     * card) and an ally's cell read a move's picture as Deck.skillPiece does (look.json names, then kit.unitMoves, then
     * kit.moves), and every move on a creature's list, every move the rules add by key (the Aberrant Brute's Burst, the
     * Trork Chieftain's Earthsplitter, the witch's told Chant: Intent.choose), and every ally's kit move has a piece of
     * its own that is not the staff; no unit shows two of its moves with one picture; the two boss blows have their own.
     */
    private void noCreatureOrAllyMoveShowsTheStaff(RulesData data) {
        Map<String, java.util.List<String>> added = Map.of(dev.fragment.rpg.rules.Unit.BRUTE, java.util.List.of(dev.fragment.rpg.rules.Intent.BURST),
                dev.fragment.rpg.rules.Unit.CHIEFTAIN, java.util.List.of(dev.fragment.rpg.rules.Intent.EARTHSPLITTER),
                dev.fragment.rpg.rules.Unit.WITCH, java.util.List.of(dev.fragment.rpg.rules.Intent.CHANT));
        java.util.List<UnitDef> units = new java.util.ArrayList<>(data.enemies());
        units.addAll(data.allies());
        assertTrue(data.enemies().size() >= 8 && data.allies().size() >= 3, "the creatures and the allies are read");
        int moves = 0;
        for (UnitDef d : units) {
            java.util.List<String> ms = new java.util.ArrayList<>();
            if (d.seat == UnitDef.Seat.ENEMY) {
                for (UnitDef.Move mv : d.ai) ms.add(mv.skill.name);
                for (String a : added.getOrDefault(d.name, java.util.List.of())) {
                    assertTrue(data.has(a), "the rules add " + a + " to the " + d.name);
                    ms.add(a);
                }
            } else {
                for (UnitDef.Learn l : d.kit) ms.add(l.skill.name);
                if (d.sig != null) ms.add(d.sig.name);
            }
            Map<String, String> seen = new java.util.HashMap<>();
            for (String m : ms) {
                if (LEFT_ON_THE_STAFF.containsKey(d.name + "/" + m)) continue;
                String key = look.moveKey(d.name, look.shown(d.name, m));
                assertNotNull(key, d.seat + " " + d.name + "'s " + m + " has no picture");
                assertTrue(kit.has("Skill_" + key), d.name + "'s " + m + ": no Skill_" + key);
                assertTrue(!key.equals("Strike"), d.seat + " " + d.name + "'s " + m + " shows the staff");
                String other = seen.put(key, m);
                assertTrue(other == null || other.equals(m), d.name + " shows " + other + " and " + m + " with one picture, Skill_" + key);
                moves++;
            }
        }
        assertTrue(moves >= 30, "only " + moves + " moves read");
        assertEquals("Burst", look.moveKey(dev.fragment.rpg.rules.Unit.BRUTE, dev.fragment.rpg.rules.Intent.BURST));
        assertEquals("Earthsplitter", look.moveKey(dev.fragment.rpg.rules.Unit.CHIEFTAIN, dev.fragment.rpg.rules.Intent.EARTHSPLITTER));
        assertEquals("Talon", look.moveKey("Owl", "Strike"), "the Owl's Strike is its talons");
        assertEquals("Rend", look.moveKey(dev.fragment.rpg.rules.Unit.GHOUL, "Rend"), "the Ghoul's Rend is its own");
        assertEquals("Bite", look.moveKey("Wolf", "Rend"), "the Wolf's Rend stays the bite");
        Set<String> mine = new HashSet<>();
        for (String k : new String[]{"Burst", "Earthsplitter", "Hex", "Chant", "Talon", "Gust", "Rend", "Pounce"}) {
            assertTrue(kit.has("Skill_" + k), "Skill_" + k);
            mine.add(k);
        }
        assertEquals(8, mine.size());
    }

    /** Whoever has something to learn waits for the player (look.json walk.picks); one word puts the old way back, in the file or for one start. */
    @Test
    void thePicksGoOnFootUntilSomebodySaysRow() {
        Look l = Look.load();
        assertTrue(l.onFoot());
        l.picks("row");
        assertFalse(l.onFoot());
        l.picks("foot");
        for (String off : new String[]{"row", "false"}) {
            System.setProperty("fragment.rpg.walk.picks", off);
            try {
                assertFalse(l.onFoot(), off);
            } finally {
                System.clearProperty("fragment.rpg.walk.picks");
            }
        }
        assertTrue(l.onFoot());
        assertTrue(l.walk("screen") && l.walk("shot"), "the switches beside it are as they were");
    }

    /**
     * Check 21's reels (the art pass, Dec 17) are data a tester types by name: each line is a role the game spawns and
     * at least one clip, a clip is one word that parses, and a reel repeats no line. Whether the game has the clip is
     * what the check is for; this holds only that a reel cannot be malformed.
     */
    @Test
    void theClipReelsAreWellFormed() {
        assertFalse(look.check21.isEmpty(), "clips.json has no check21 reels");
        for (Map.Entry<String, List<String>> e : look.check21.entrySet()) {
            assertFalse(e.getValue().isEmpty(), e.getKey() + " is an empty reel");
            assertEquals(e.getValue().size(), new java.util.HashSet<>(e.getValue()).size(), e.getKey() + " repeats a line");
            for (String line : e.getValue()) {
                String[] w = line.trim().split("\\s+");
                assertTrue(w.length >= 2, e.getKey() + ": \"" + line + "\" names no clip");
                assertTrue(w[0].matches("[A-Z][A-Za-z0-9_]*"), e.getKey() + ": \"" + w[0] + "\" is no role's name");
                assertTrue(w.length <= 9, e.getKey() + ": \"" + line + "\" is over 20 seconds of clips");
                for (int i = 1; i < w.length; i++) {
                    Look.Clip c = Look.Clip.parse(w[i]);
                    assertNotNull(c, w[i]);
                    assertTrue(c.name().matches("[A-Z][A-Za-z0-9]*") && (c.set() == null || c.set().matches("[A-Z][A-Za-z0-9_]*")),
                            e.getKey() + ": \"" + w[i] + "\" is not a set or Set:Clip");
                }
            }
        }
    }
}
