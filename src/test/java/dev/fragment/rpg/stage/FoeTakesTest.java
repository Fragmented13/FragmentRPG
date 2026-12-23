package dev.fragment.rpg.stage;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.FoesTakeScene;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.function.Consumer;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The tricks of the lands' creatures on film (rpg/foe_takes.json, /rpg check 21 foes): a scene of a few moves for each, played by the
 * rules with the dice laid out and written down cue by cue, as the evolutions' takes are. {@code -Dtakes.write=true} writes the file anew;
 * do that whenever tricks.json or the stage changes and this test says so.
 */
class FoeTakesTest {
    private static final Path FILE = Path.of("src", "main", "resources", "rpg", "foe_takes.json");
    /** The hero the player is in all of them, first in the band. */
    private static final List<String> BAND = List.of("Mage", "Tank", "Warrior", "Healer");

    /** One take: the land, the creature its line is about, what it does and what to do (one plain sentence or two, 78 letters), who stands there, what happens. */
    private record Script(int land, String name, String tells, List<String> foes, Set<String> shows, Consumer<Run> plays) { }

    /** A script on its way: every step is told as a segment of its own. */
    private static final class Run {
        final FoesTakeScene s;
        final StagePlayer stage;
        final List<Segment> steps = new ArrayList<>();
        final List<int[]> hp = new ArrayList<>();
        final int first;

        Run(Script x) {
            Rules k = Rules.before();
            k.set("FOES", 2);
            k.set("ELEMENTS", 1);
            k.set("WOUNDS", 1);
            for (String off : List.of("CARDS", "REACT", "CHIEF_WILD", "BLOAT", "FRONT_STAND", "GUARD_SIDE", "GROWTH")) k.set(off, 0);
            StagePlayer[] made = {null};
            s = new FoesTakeScene(k, 3, BAND, x.foes, r -> made[0] = new StagePlayer(r, Actions.defaults(), Clips.defaults().armed("Mage"), new StagePlayer.Options()));
            stage = made[0];
            first = s.f.foes.size();
        }

        /** The scene begins: what stands from the start is there. */
        void go() {
            stage.watch(s.f.party, s.f.foes);
            for (Unit u : s.f.party) hp.add(new int[]{u.hp, u.maxHp});
            for (Unit u : s.f.foes) hp.add(new int[]{u.hp, u.maxHp});
            s.tells();
            cut();
        }

        void cut() {
            for (int i = hp.size() - BAND.size(); i < s.f.foes.size(); i++) hp.add(new int[]{s.f.foes.get(i).maxHp, s.f.foes.get(i).maxHp});
            Segment seg = stage.take();
            if (!seg.cues.isEmpty() || seg.length > 0) steps.add(seg);
        }

        void acts(int foe, String move, String at, int... dice) {
            Unit e = s.foe(foe);
            s.shows(e, move, at == null ? null : s.hero(at), false, 0);
            s.acts(e, dice);
            cut();
        }

        void does(String hero, String move, int foe, int... dice) {
            s.does(s.hero(hero), move, List.of(s.foe(foe)), dice);
            cut();
        }

        void waits(int ms) {
            steps.add(new Segment(List.of(), List.of(), ms));
        }
    }

    private static Script take(int land, String name, String tells, List<String> foes, Set<String> shows, Consumer<Run> plays) {
        return new Script(land, name, tells, foes, shows, plays);
    }

    private static final List<Script> SCRIPTS = List.of(
        take(1, "Trork Sentry", "It has one spear. After a throw it stands in front until it has it back.", List.of("Trork Warrior", "Trork Sentry"), Set.of("WORN on spear", "MOVE regroup"), r -> {
            r.go();
            r.acts(1, "Spear Throw", "Healer", 18);
            r.acts(1, "Boot", "Tank", 16);
        }),
        take(1, "Trork Doctor Witch", "She kneels and chants, and the others roll higher. One hit stops her.", List.of("Trork Warrior", "Wolf", "Trork Doctor Witch"), Set.of("WORN on lantern", "WORN off "), r -> {
            r.go();
            r.acts(2, "Kneeling Chant", null);
            r.does("Mage", "Strike", 2, 18);
        }),
        take(1, "Spider", "It ties one of you to it. A hit on the Spider cuts the thread.", List.of("Spider", "Wolf"), Set.of("LINK on silk", "LINK off "), r -> {
            r.go();
            r.acts(0, "Silk Thread", "Warrior", 18);
            r.waits(700);
            r.does("Warrior", "Strike", 0, 18);
        }),
        take(1, "Fen Stalker", "It leaps in among your back row and stays. One hit throws it out.", List.of("Fen Stalker", "Trork Warrior"), Set.of("MOVE among", "MOVE thrown"), r -> {
            r.go();
            r.acts(0, "Long Leap", "Healer", 18);
            r.waits(900);
            r.does("Tank", "Strike", 0, 18);
        }),
        take(1, "Mosshorn", "It runs down one of you and the one behind. Guard, and it crashes.", List.of("Mosshorn", "Wolf"), Set.of("GROUND lay track"), r -> {
            r.s.shows(r.s.foe(0), "Stampede", r.s.hero("Tank"), true, 0);
            r.go();
            r.waits(700);
            r.s.does(r.s.hero("Tank"), "Guard", List.of(r.s.foe(0)));
            r.s.hero("Tank").guard = true;
            r.cut();
            r.acts(0, "Stampede", "Tank", 9);
        }),
        take(1, "Root Spirit", "Its spores keep mana from a whole row. Fire or lightning clears them.", List.of("Trork Warrior", "Root Spirit"), Set.of("WORN on cloud", "GROUND lay spores"), r -> {
            r.go();
            r.acts(1, "Spore Cloud", null);
            r.waits(900);
            r.does("Mage", "Fireball", 1, 18);
        }),
        take(1, "Hedera", "Each Root Spirit feeds her as her turn starts. Kill them first.", List.of("Hedera!", "Root Spirit", "Root Spirit"), Set.of("LINK on root"), r -> {
            r.s.foe(0).hp = r.s.foe(0).maxHp / 2;
            r.go();
            r.s.starts(r.s.foe(0));
            r.cut();
            r.does("Mage", "Fireball", 1, 20);
        }),
        take(1, "Trork Chieftain", "At half health he falls to his knees: every hit on him is critical.", List.of("Trork Chieftain!", "Trork Warrior"), Set.of("scene Trork Chieftain/kneels", "scene Trork Chieftain/rises"), r -> {
            r.s.foe(0).hp = r.s.foe(0).maxHp / 2 + 4;
            r.go();
            r.does("Warrior", "Strike", 0, 18);
            for (Unit p : r.s.f.party) r.s.foe(0).tk.had.add(p.slot);
            r.s.settles();
            r.s.acts(r.s.foe(0));
            r.cut();
        }),

        take(2, "Goblin Scrapper", "When another enemy dies it is too scared to act. Leave it alone then.", List.of("Goblin Scrapper", "Goblin Scrapper", "Goblin Miner"), Set.of("CLIP cower"), r -> {
            r.s.foe(2).hp = 5;
            r.go();
            r.does("Warrior", "Strike", 2, 18);
            r.waits(900);
        }),
        take(2, "Goblin Thief", "It takes a potion and runs in two turns. Kill it first and get it back.", List.of("Goblin Thief", "Goblin Scrapper"), Set.of("WORN on flask", "MOTE fly coin"), r -> {
            r.go();
            r.acts(0, "Light Fingers", "Mage", 18);
            r.waits(700);
            r.s.foe(0).hp = 4;
            r.stage.seen();
            r.does("Warrior", "Strike", 0, 18);
        }),
        take(2, "Goblin Lobber", "It lights a bomb for next turn. Two hits, and it drops it on its friends.", List.of("Goblin Scrapper", "Goblin Lobber", "Goblin Lobber"), Set.of("WORN on charge", "GROUND lay scorch"), r -> {
            r.s.shows(r.s.foe(1), "Lit Bomb", null, true, 2);
            r.go();
            r.waits(700);
            r.does("Mage", "Fireball", 1, 20);
        }),
        take(2, "Goblin Miner", "If its pick misses you it gets stuck: it loses a turn.", List.of("Goblin Miner", "Goblin Scrapper"), Set.of("GROUND lay cracked", "CLIP stuck"), r -> {
            r.go();
            r.acts(0, "Downstrike", "Tank", 2);
            r.waits(1200);
            r.does("Warrior", "Strike", 0, 18, 12);
        }),
        take(2, "Goblin Guardian", "Its door shields its back row. Three hits break it, heavy ones count twice.", List.of("Goblin Guardian", "Goblin Lobber"), Set.of("WORN on door", "WORN count ", "CLIP door-broken"), r -> {
            r.go();
            r.waits(500);
            r.does("Warrior", "Strike", 0, 18);
            r.does("Tank", "Shield Bash", 0, 18);
        }),
        take(2, "Goblin Burner", "Fire jumps from a burning hero to the next one. A guard puts it out.", List.of("Goblin Burner", "Goblin Scrapper"), Set.of("MOTE fly fire"), r -> {
            r.go();
            r.acts(0, "Fire Spray", null, 18);
            r.s.hero("Tank").burnT = 0;
            r.stage.seen();
            r.s.ends(r.s.hero("Warrior"));
            r.cut();
        }),
        take(2, "Goblin Mace", "It hits your front row and its own friends beside it.", List.of("Goblin Mace", "Goblin Scrapper", "Goblin Scrapper"), Set.of("MARK threat", "NUMBER damage"), r -> {
            r.s.shows(r.s.foe(0), "Great Mace", null, true, 5);
            r.go();
            r.waits(900);
            r.acts(0, "Great Mace", null, 18);
        }),
        take(2, "Magma Toad", "It pulls a hero out of your back row. They step back after their turn.", List.of("Magma Toad", "Goblin Scrapper"), Set.of("LINK on tongue", "MOVE pulled", "MOVE steps"), r -> {
            r.go();
            r.acts(0, "Long Tongue", "Mage", 18);
            r.waits(1200);
            r.s.ends(r.s.hero("Mage"));
            r.cut();
        }),
        take(2, "Firesteel Golem", "It heats up: cold it takes half, white-hot it takes more. Ice cracks it.", List.of("Firesteel Golem!", "Goblin Scrapper"), Set.of("BODY tint cold", "BODY tint heat2", "BODY tint heat3"), r -> {
            r.go();
            r.waits(900);
            r.s.foe(0).tk.n = 1;
            r.cut();
            r.does("Mage", "Fireball", 0, 18);
            r.s.foe(0).tk.n = 3;
            r.cut();
            r.waits(1100);
            r.does("Mage", "Frost Bolt", 0, 18);
        }),
        take(2, "Feastmaster", "He rings, and a goblin brings him dinner that heals him. Kill it first.", List.of("Feastmaster!", "Goblin Scrapper"), Set.of("MOVE arrive", "WORN on dish", "MOVE leave"), r -> {
            r.s.foe(0).hp = r.s.foe(0).maxHp * 9 / 10;
            r.go();
            r.acts(0, "Dinner Bell", null);
            r.waits(700);
            r.acts(2, "Serves", null);
        }),
        take(2, "Feastmaster, later", "Hurt, he throws the goblins beside him. Leave him none.", List.of("Feastmaster!", "Goblin Scrapper", "Goblin Scrapper"), Set.of("scene Feastmaster/enough", "MOVE aloft", "MOVE tossed"), r -> {
            r.s.foe(0).hp = (int) (r.s.foe(0).maxHp * Math.max(0.5, r.s.foe(0).enrage)) + 2;
            r.go();
            r.does("Warrior", "Strike", 0, 18);
            if (Boolean.getBoolean("takes.say")) System.out.println("   enough? " + r.s.foe(0).hp + " of " + r.s.foe(0).maxHp + " at " + r.s.foe(0).enrage + " on " + r.s.foe(0).tk.on);
            r.acts(0, "Goblin Toss", "Healer", 18);
        }),

        take(3, "Void Larva", "It swells, and in its third turn it is a Crawler. Kill it while it is small.", List.of("Void Larva", "Voidtaken Goblin"), Set.of("BODY grow", "MOVE arrive"), r -> {
            r.go();
            r.waits(400);
            r.s.foe(0).tk.left = 1;
            r.cut();
            r.waits(900);
            r.s.starts(r.s.foe(0));
            r.s.shows(r.s.foe(0), "Hatches", null, false, 0);
            if (r.s.f.foes.size() == 2) r.s.acts(r.s.foe(0));
            r.cut();
        }),
        take(3, "Void Crawler", "It digs in, and comes up under whoever moved last. A guard is not felt.", List.of("Void Crawler", "Voidtaken Goblin"), Set.of("MOVE under", "GROUND lay mound", "MOVE up"), r -> {
            r.go();
            r.acts(0, "Burrow", null);
            r.does("Warrior", "Strike", 1, 14);
            r.waits(500);
            r.acts(0, "From Below", "Warrior", 18);
        }),
        take(3, "Voidtaken Goblin", "A Larva crawls out when it dies, unless a critical hit or light ends it.", List.of("Voidtaken Goblin", "Void Tentacle"), Set.of("WORN on bump", "MOVE arrive"), r -> {
            r.s.foe(0).hp = 4;
            r.go();
            r.waits(700);
            r.does("Mage", "Fireball", 0, 15);
        }),
        take(3, "Void Spectre", "As mist only spells hurt it. After it strikes it has a body for a turn.", List.of("Void Spectre", "Void Larva"), Set.of("WORN on mist", "WORN off "), r -> {
            r.go();
            r.waits(700);
            r.does("Warrior", "Strike", 0, 18);
            r.acts(0, "Cold Hand", "Healer", 18);
        }),
        take(3, "Void Eye", "It stares at whoever hit it last, and all of them hit that hero more.", List.of("Voidtaken Goblin", "Void Eye"), Set.of("LINK on gaze", "LINK on void"), r -> {
            r.go();
            r.does("Mage", "Strike", 1, 16);
            r.waits(500);
            r.acts(1, "Void Ray", "Mage", 18);
        }),
        take(3, "Void Necromancer", "She calls back the last one you killed. Two hits on her stop it.", List.of("Voidtaken Goblin", "Void Necromancer"), Set.of("MOVE arrive"), r -> {
            r.s.foe(0).hp = 4;
            r.go();
            r.does("Warrior", "Strike", 0, 20);
            r.waits(400);
            r.acts(1, "Call Back", null);
        }),
        take(3, "Void Tentacle", "Swords reach only the Tentacle. Arrows and spells fly past it.", List.of("Void Tentacle", "Void Eye"), Set.of("PLATE keyword-on"), r -> {
            r.go();
            r.acts(0, "Lash", "Tank", 16);
            r.does("Mage", "Fireball", 1, 16);
        }),
        take(3, "Void Fiend", "Its sword falls on whoever is hurt worst. Heal them, or hit it five times.", List.of("Void Fiend", "Void Larva"), Set.of("WORN on marked", "MARK threat"), r -> {
            r.s.hero("Healer").hp = r.s.hero("Healer").maxHp / 2;
            r.s.shows(r.s.foe(0), "Headsman", r.s.hero("Healer"), true, 5);
            r.go();
            r.waits(900);
            r.acts(0, "Headsman", "Healer", 18);
        }),
        take(3, "Voidtaken Bear", "The same kind of blow twice only grazes it. Take turns.", List.of("Voidtaken Bear!", "Void Larva"), Set.of("BODY tint fire", "BODY tint ice"), r -> {
            r.go();
            r.does("Mage", "Fireball", 0, 18);
            r.does("Mage", "Frost Bolt", 0, 18);
        }),
        take(3, "Void Guardian", "Bent over, it shows the sword in its chest. Five hits pull it out.", List.of("Void Guardian!", "Void Larva"), Set.of("WORN on sword", "WORN on sword lit", "WORN count ", "scene Void Guardian/freed", "MOVE crosses", "MOVE arrive"), r -> {
            r.s.foe(0).tk.left = 3;
            r.go();
            r.acts(0, "Mountain Slam", null, 9);
            r.does("Warrior", "Strike", 0, 18);
            r.does("Mage", "Fireball", 0, 20);
            r.s.round();
            r.cut();
        })
    );

    private static Set<String> seen(List<Segment> steps) {
        Set<String> out = new TreeSet<>();
        for (Segment s : steps) {
            for (Beat b : s.beats) if (b.once != null) out.add("scene " + b.once);
            for (Cue c : s.cues) {
                out.add(c.kind + " " + c.what);
                out.add(c.kind + " " + c.what + " " + (c.text == null ? "" : c.text));
            }
        }
        return out;
    }

    private static JsonObject write(Script x) {
        Run r = new Run(x);
        x.plays.accept(r);
        while (r.steps.size() > 1 && r.steps.get(r.steps.size() - 1).cues.isEmpty()) r.steps.remove(r.steps.size() - 1);
        Set<String> seen = seen(r.steps);
        if (Boolean.getBoolean("takes.say")) {
            System.out.println("== " + x.name);
            for (Segment y : r.steps) System.out.println("   " + y.length + " ms " + y.beats.stream().map(b -> b.name + "@" + b.start + "+" + b.length).toList());
        }
        for (String s : x.shows) assertTrue(seen.contains(s), x.name + " does not show " + s + ": " + r.steps.stream().map(y -> y.beats.stream().map(b -> b.name).toList()).toList() + " " + seen);
        List<Unit> all = new ArrayList<>(r.s.f.party);
        all.addAll(r.s.f.foes);
        JsonObject o = new JsonObject();
        o.addProperty("cls", String.valueOf(x.land));
        o.addProperty("of", x.name.contains(",") ? x.name.substring(0, x.name.indexOf(',')) : x.name);
        o.addProperty("tells", x.tells);
        o.addProperty("scene", "FoeTakesTest");
        JsonArray band = new JsonArray(), names = new JsonArray(), hp = new JsonArray(), steps = new JsonArray();
        BAND.forEach(band::add);
        StringBuilder foes = new StringBuilder();
        for (Unit u : r.s.f.foes) {
            names.add(u.name);
            foes.append(u.rank == UnitDef.Rank.BACK ? 'b' : 'f');
        }
        for (int[] h : r.hp) {
            JsonArray a = new JsonArray();
            a.add(h[0]);
            a.add(h[1]);
            hp.add(a);
        }
        o.add("party", band);
        o.addProperty("foes", foes.toString());
        o.add("names", names);
        o.addProperty("later", r.s.f.foes.size() - r.first);
        o.add("hp", hp);
        for (Segment s : r.steps) {
            JsonObject y = new JsonObject();
            JsonArray beats = new JsonArray(), cues = new JsonArray();
            for (Beat b : s.beats) beats.add(Takes.write(b, all));
            for (Cue c : s.cues) cues.add(Takes.write(c, all));
            y.addProperty("ms", s.length);
            y.add("beats", beats);
            y.add("cues", cues);
            steps.add(y);
        }
        o.add("steps", steps);
        return o;
    }

    private static String fresh() {
        Gson g = new GsonBuilder().disableHtmlEscaping().serializeNulls().create();
        StringBuilder b = new StringBuilder("{\n \"about\": \"The tricks of the lands' creatures on film (/rpg check 21 foes; stage/Takes.java): a short scene for each on bodies that stand there for it, as cues. "
                + "cls: the land; names: who the enemies are, the last ones (later) not there as it begins. Written by FoeTakesTest (-Dtakes.write=true) from its scripts, played by the rules; never edited by hand.\",\n \"takes\": {\n");
        int i = 0;
        for (Script x : SCRIPTS) b.append("  ").append(g.toJson(x.name)).append(": ").append(g.toJson(write(x))).append(++i < SCRIPTS.size() ? ",\n" : "\n");
        return b.append(" }\n}\n").toString();
    }

    /** What happens to two bodies at the same moment has no order of its own (the stage goes through them as its maps hand them out): a step's cues by their time, then by what they say. */
    private static JsonElement ordered(JsonElement e) {
        if (e.isJsonObject()) {
            JsonObject o = new JsonObject();
            for (java.util.Map.Entry<String, JsonElement> x : e.getAsJsonObject().entrySet()) o.add(x.getKey(), ordered(x.getValue()));
            return o;
        }
        if (!e.isJsonArray()) return e;
        List<JsonElement> cues = new ArrayList<>();
        JsonArray out = new JsonArray();
        for (JsonElement x : e.getAsJsonArray()) {
            boolean cue = x.isJsonArray() && x.getAsJsonArray().size() > 1 && x.getAsJsonArray().get(1).isJsonPrimitive() && x.getAsJsonArray().get(1).getAsJsonPrimitive().isString();
            if (cue) cues.add(x);
            else out.add(ordered(x));
        }
        cues.sort(java.util.Comparator.comparingInt((JsonElement x) -> x.getAsJsonArray().get(0).getAsInt()).thenComparing(JsonElement::toString));
        cues.forEach(out::add);
        return out;
    }

    @Test
    void everyTrickHasItsTakeAndItShowsWhatTheStageShowsNow() throws Exception {
        String now = fresh();
        if (Boolean.getBoolean("takes.write")) Files.writeString(FILE, now, StandardCharsets.UTF_8);
        assertEquals(ordered(JsonParser.parseString(now)), ordered(JsonParser.parseString(Files.readString(FILE))), "a trick shows something else now: FoeTakesTest with -Dtakes.write=true writes the file anew");
        Takes takes = Takes.parse(JsonParser.parseString(now).getAsJsonObject());
        assertEquals(SCRIPTS.size(), takes.all().size());
        Set<String> shown = new TreeSet<>();
        int[] land = new int[4];
        for (Takes.Take t : takes.all()) {
            shown.add(t.of());
            land[Integer.parseInt(t.cls())] += t.ms();
            assertTrue(t.tells().length() <= 78, t.form() + " says too much for the ribbon: " + t.tells().length());
            assertTrue(t.ms() <= 21_000, t.form() + " takes " + t.ms() + " ms");
        }
        for (Foes.Creature c : FoesInPlay.creatures()) if (c.trick() != null && !Set.of("Goblin Food Bearer", "Great Void Eye").contains(c.name())) assertTrue(shown.contains(c.name()), c.name() + " has no take");
        System.out.println("FoeTakesTest: land 1 " + land[1] / 1000 + " s, land 2 " + land[2] / 1000 + " s, land 3 " + land[3] / 1000 + " s, " + Files.size(FILE) / 1024 + " KB");
        assertEquals(1, takes.find("spider").size());
        assertEquals(2, takes.find("Feastmaster").size() + takes.find("Feastmaster, later").size());
        assertTrue(takes.find("2").size() > 8);
    }

    /** The creatures as the set the game plays them by has them. */
    private static final class FoesInPlay {
        static java.util.Collection<Foes.Creature> creatures() {
            Rules k = Rules.play();
            k.lay("foes");
            return k.foes().creatures();
        }
    }
}
