package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Loaded;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The three actions the design doc's Motion tab times beat by beat ("One turn, timed"), as the cue lists the stage
 * player writes for them: an enemy's move (the tab's Charge), Lava Wave and a Strike. The times in the expected lists
 * are typed from the tab. Damage and health are left out of the lines, so a retuned rule does not change them.
 */
class StagePlayerTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final Actions A = Actions.defaults();
    /** The Mage is the player's own hero, empty-handed, as in a fight (world.Battle.clips); the others are the band's people. */
    private static final Clips MINE = Clips.defaults().barehanded("Mage");

    static final Player GUARDS = new Player() {
        @Override
        public Quick quick(Fight fight, Unit member) {
            return Quick.NONE;
        }

        @Override
        public Order order(Fight fight, Unit member) {
            return Order.guard();
        }

        @Override
        public int flip(Fight fight, Roll roll) {
            return -1;
        }

        @Override
        public boolean onrush(Fight fight, Unit member) {
            return false;
        }
    };

    /**
     * A cue's line without the fight's own numbers: what was hit for how much, and what a die needed. A reading keeps
     * its word ([Hit], [Miss]) and the ribbon its die ([15]); the needs are the rules' numbers, which a retune changes.
     */
    static String mask(String line) {
        return line.replaceAll("NUMBER (damage|crit|graze) (.+?) \\d+ \"", "NUMBER hit $2 \"")
                .replaceAll("(PLATE hp .+?) -?\\d+\\.\\.-?\\d+$", "$1")
                .replaceAll("\\[(\\S+)[^\\]]*\\]", "[$1]")
                .trim();
    }

    /** Plays on to the next answer the party must give, keeping a hero's dice as they lie. */
    private static Unit next(Fight f) {
        Unit u = f.advance();
        while (u != null && f.asks() == Fight.Ask.FLIP) {
            f.flip(-1);
            u = f.advance();
        }
        return u;
    }

    private static List<String> sheet(Segment seg, String beat) {
        Beat b = seg.beat(beat);
        assertNotNull(b, "no beat \"" + beat + "\" among " + seg.beats);
        List<String> out = new ArrayList<>();
        for (String line : seg.lines(b)) out.add(mask(line));
        return out;
    }

    private static void same(List<String> want, List<String> got) {
        for (int i = 0; i < Math.min(want.size(), got.size()); i++) assertEquals(want.get(i), got.get(i), "cue " + (i + 1) + "; the list was:\n" + String.join("\n", got));
        assertEquals(want.size(), got.size(), "number of cues; the list was:\n" + String.join("\n", got));
    }

    private static Unit sturdy(Unit u) {
        u.hp = 100000;          // nobody falls in these fights, so every hit plays its recoil
        return u;
    }

    /**
     * "Enemy move: the boar's Charge on Kira, 2.5 s". The shown move fires at 0.00, the wind-up starts at 0.30, the
     * dash at 0.80 for 0.50 (Angel's pick, Nov 29), the hold on the hit at 1.30 for 0.10 with a tint of 0.27 s (his
     * pick), the recoil at 1.40, the hand-off at 1.84 for 0.66 (proposed), and the next unit's ring and chime come
     * inside the hand-off.
     */
    @Test
    void anEnemysMoveIsTheTabsCharge() {
        Unit tank = sturdy(Unit.hero(K, D.hero("Tank"), 1));
        Unit zombie = Unit.enemy(K, D.enemy("Zombie"), Plays.stageAt(K, 1), K.NORMAL, false, 1);      // it only Bites
        StagePlayer stage = new StagePlayer(K, A, MINE, null);
        // the order roll puts the Zombie first (1 + 4 against 20 + 4), and its Bite rolls a 19: a hit, not a crit
        Fight f = new Fight(K, D, List.of(tank), List.of(zombie), new Loaded(1).d20(1, 20, 19), new Supplies(), stage);
        stage.watch(f.party, f.foes);
        assertEquals(tank, f.advance());
        Segment seg = stage.take();

        assertEquals(List.of("scene opens", "round", "turn Zombie", "Bite: Zombie", "turn Tank"), names(seg));
        Beat bite = seg.beat("Bite: Zombie");
        assertEquals(2500, bite.length);
        assertEquals(bite.start + 1840, bite.settleAt);
        assertEquals(bite.start + 2000, seg.beat("turn Tank").start, "the ring appears inside the hand-off, 0.5 s before its end");
        assertEquals(bite.end(), seg.length, "and the player may act when the hand-off ends");
        // whose blow a hit is: an action's beat names its unit and its move by the rules' names, and every moment of
        // it finds that beat, the hand-off the next turn's ring comes into included (a wolf's Bite lands as claws)
        assertTrue(bite.action);
        assertEquals("Bite", bite.move);
        assertEquals(zombie, bite.unit);
        assertEquals(bite, seg.action(bite.start));
        assertEquals(bite, seg.action(bite.start + 1300), "the hit");
        assertEquals(bite, seg.action(bite.end() - 1));
        assertNull(seg.action(bite.start - 1), "the Zombie's turn begins: no action yet");
        assertNull(seg.action(bite.end()));
        assertFalse(seg.beat("turn Tank").action);
        assertNull(seg.beat("turn Tank").move);
        assertNull(seg.beat("round").move);
        same(List.of(
                "0 PANEL skill-name Zombie 2500ms \"Bite\"",
                "0 PLATE intent-fire Zombie 300ms \"Bite\"",        // the move shown a turn ago lights up
                "0 MARK target Tank > Zombie 1300ms",               // the target is marked: a gem over it until the blow lands
                "0 CAMERA follow Zombie > Tank 300ms",              // the camera glides to both
                "0 SOUND announce \"plain\"",
                "300 CLIP windup Zombie 500ms \"Alerted\"",                     // it draws back
                "300 EFFECT gather Zombie 500ms \"plain\"",
                "300 SOUND windup \"plain\"",
                "550 PANEL roll Zombie 1950ms \"Bite\" [19]",       // its die lands on the ribbon in the middle of the wind-up
                "800 MOVE dash Zombie > Tank 500ms",                // it crosses the gap
                "800 CLIP run Zombie \"\"",                          // it lets go of its wind-up, so its legs run
                "800 SOUND travel \"plain\"",
                "1033 CLIP attack Zombie \"Zombie_Default:Bite\"",       // and bites 0.267 s before the hit, so that its teeth meet on it
                "1300 HOLD hit Zombie > Tank 100ms",                // both freeze
                "1300 TINT plain Tank 50 267ms",                     // a white flash for 0.05 s of its 0.27 s
                "1300 CAMERA jolt Tank 0.6 66ms",                   // a Bite is a light hit: a small throw, one beat
                "1300 EFFECT land Tank \"plain\"",
                "1300 NUMBER hit Tank \"plain\" [Hit]",            // the number, and what the die read as
                "1300 SOUND hit \"plain\"",
                "1300 PLATE hp Tank",                               // the bar drops at once
                "1300 PANEL signature Tank 0..5 225ms",             // a hit charges the Signature by 5
                "1400 PLATE drain Tank 225ms",                     // and its white part drains in five steps
                "1400 CLIP hurt Tank \"Rpg_Band:Hurt1\"",
                "1400 MOVE knockback Tank 0.6 440ms",              // knocked back a little, and returns
                "1400 MOVE home Zombie 440ms",                     // the enemy hops home
                "1400 SOUND recoil \"plain\"",
                "1840 PLATE intent Zombie \"Bite > Tank\"",        // its next move slides in
                "1840 CAMERA return 400ms",
                "1840 PANEL strip \"next\"",                       // the turn strip moves one place
                "1840 SOUND settle \"plain\"",
                "2000 MARK ring Tank",                              // your ring appears
                "2000 PANEL corner Tank \"Tank\"",
                "2000 SOUND turn",                                  // a soft chime for your turn
                "2000 PANEL skillbar-up Tank 225ms",
                "2000 PANEL mana Tank 8..13 225ms"                 // mana flows in: 32 x 0.25, plus a Flow of 5
        ), sheet(seg, "Bite: Zombie"));
    }

    /**
     * "Your action: Lava Wave, 2.7 s". Wind-up at 0.00 with mana draining from 28 to 6, release at 0.40, hits at 0.60,
     * 0.81 and 0.93 with holds of 0.08 s on the first and 0.06 s on the last, linger at 1.00, settle at 1.60 with the
     * Signature filling from 60 to 80.
     */
    @Test
    void lavaWaveIsTheTabsWave() {
        Unit mage = sturdy(Unit.hero(K, D.hero("Mage"), 7)), tank = sturdy(Unit.hero(K, D.hero("Tank"), 7));
        List<Unit> foes = new ArrayList<>();
        for (String name : new String[]{"Zombie", "Ghoul", "Trork Warrior"}) foes.add(sturdy(Unit.enemy(K, D.enemy(name), Plays.stageAt(K, 1), K.NORMAL, false, 1)));
        StagePlayer stage = new StagePlayer(K, A, MINE, null);
        // the Mage acts first (20 + 5), the Tank next (19 + 4), and her wave's die shows 14: a hit on all three, under
        // her Afterglow's 15 (a Trork's wild swings give a roll at it two dice, the higher kept: the second shows 3)
        Fight f = new Fight(K, D, List.of(mage, tank), foes, new Loaded(5).d20(20, 19, 1, 1, 1, 14, 3), new Supplies(), stage);
        stage.watch(f.party, f.foes);
        assertEquals(mage, next(f));
        mage.mana = 28.4;       // the tab's numbers: 28 mana in hand and a Signature at 60
        mage.sigc = 60;
        stage.take();
        f.act(Order.skill(D.skill("Lava Wave"), null));
        next(f);
        Segment seg = stage.take();

        Beat wave = seg.beat("Lava Wave: Mage");
        assertNotNull(wave);
        assertEquals(0, wave.start);
        assertEquals(2700, wave.length);
        assertEquals(1600, wave.settleAt);
        List<String> got = sheet(seg, "Lava Wave: Mage");
        assertEquals(2200, seg.beat("turn Tank").start, "the next turn opens half a second before the action ends");
        got.removeIf(line -> line.startsWith("2200 "));         // those cues are the next turn's
        same(List.of(
                "0 PANEL skill-name Mage 2700ms \"Lava Wave\"",
                "0 PANEL skillbar-away Mage 225ms",                 // confirming sends away the skill bar
                "0 PLATE hide Tank",                                // and the plates of units that are not involved
                "0 CLIP cast Mage 400ms \"Staff:CastSummonCharging\"",                           // staff raised
                "0 EFFECT gather Mage 400ms \"fire\"",              // a light grows, embers are drawn in
                "0 CAMERA push Mage 400ms",                         // the camera pushes toward you
                "0 SOUND windup \"fire\"",
                "0 PANEL mana Mage 28..6 400ms",                    // mana drains from 28 to 6
                "150 EFFECT travel Mage 450..780 850ms \"fire\" [run]",       // (Dec 24) the wave sets out low at her own feet, surges as it is let go and rolls through the hits
                "200 PANEL roll Mage 2500ms \"Lava Wave\" [14/3]",  // one roll for all three (two dice: the wild Trork is among them), mid wind-up
                "267 CLIP release Mage \"Staff:CastSummonCharged\"",      // the staff has come down as the wave leaves it
                "400 CAMERA follow Mage 200ms \"all\"",
                "400 SOUND travel \"fire\"",
                "600 HOLD hit Mage > Zombie 80ms",                  // the first hit holds 0.08 s
                "600 TINT fire Zombie 50 267ms",
                "600 CAMERA jolt Zombie 0.6 66ms",                  // each hit of a wave is a light one
                "600 EFFECT land Zombie \"fire\"",
                "600 NUMBER hit Zombie \"fire\" [Hit]",
                "600 SOUND hit \"fire\"",
                "600 PLATE hp Zombie",
                "680 PLATE drain Zombie 225ms",
                "680 CLIP hurt Zombie \"Rpg_Zombie:Hurt1\"",
                "680 MOVE knockback Zombie 0.6 300ms",
                "810 TINT fire Ghoul 50 267ms",                    // the one between does not hold
                "810 CAMERA jolt Ghoul 0.6 66ms",
                "810 EFFECT land Ghoul \"fire\"",
                "810 NUMBER hit Ghoul \"fire\" [Hit]",
                "810 SOUND hit 1 \"fire\"",                                  // a note higher each time
                "810 PLATE hp Ghoul",
                "810 PLATE drain Ghoul 225ms",
                "810 CLIP hurt Ghoul \"Hurt\"",
                "810 MOVE knockback Ghoul 0.6 300ms",
                "930 HOLD hit Mage > Trork Warrior 60ms",           // the last holds 0.06 s
                "930 TINT fire Trork Warrior 50 267ms",
                "930 CAMERA jolt Trork Warrior 0.6 66ms",
                "930 EFFECT land Trork Warrior \"fire\"",
                "930 NUMBER hit Trork Warrior \"fire\" [Hit]",
                "930 SOUND hit 2 \"fire\"",
                "930 PLATE hp Trork Warrior",
                "990 PLATE drain Trork Warrior 225ms",
                "990 CLIP hurt Trork Warrior \"Rpg_Trork:Hurt1\"",
                "990 MOVE knockback Trork Warrior 0.6 300ms",
                "1000 EFFECT stay-unit Zombie \"burn\"",            // flames stay on all three
                "1000 EFFECT stay-ground Zombie \"burn\"",          // and the ground stays scorched
                "1000 PLATE keyword-on Zombie \"burn\"",
                "1000 SOUND keyword \"burn\"",
                "1000 EFFECT stay-unit Ghoul \"burn\"",
                "1000 EFFECT stay-ground Ghoul \"burn\"",
                "1000 PLATE keyword-on Ghoul \"burn\"",
                "1000 EFFECT stay-unit Trork Warrior \"burn\"",
                "1000 EFFECT stay-ground Trork Warrior \"burn\"",
                "1000 PLATE keyword-on Trork Warrior \"burn\"",
                "1000 SOUND linger \"fire\"",
                "1600 CAMERA return 400ms",                         // camera back
                "1600 PLATE show Tank",                             // plates return
                "1600 PANEL signature Mage 60..80 225ms",           // the Signature fills from 60 to 80 in steps
                "1600 PANEL strip \"next\"",                        // the strip moves one place
                "1600 SOUND settle \"fire\""
        ), got);
    }

    /** "Strike, 1.4 s": a caster's bolt and a fighter's blow, both inside the same length. */
    /**
     * A splitting elite that falls leaves two (0.1.34): they arrive where it fell 0.6 s after its fall, each with its
     * plate and its health, as the elite's plate goes, and the enemies' side stands again with them for 0.5 s; the
     * blow's hand-off waits until they stand, so no turn opens while they take their seats.
     */
    /** What one casts on oneself flies nowhere: with nobody to go to it ran through the enemies as a wave (seen in his game, Dec 24). On a friend it flies to the friend. */
    @Test
    void whatOneCastsOnOneselfFliesNowhere() {
        for (boolean own : new boolean[]{true, false}) {
            Unit healer = sturdy(Unit.hero(K, D.hero("Healer"), 7)), tank = sturdy(Unit.hero(K, D.hero("Tank"), 7));
            Unit zombie = sturdy(Unit.enemy(K, D.enemy("Zombie"), Plays.stageAt(K, 1), K.NORMAL, false, 1));
            StagePlayer stage = new StagePlayer(K, A, MINE, null);
            Fight f = new Fight(K, D, List.of(healer, tank), List.of(zombie), new Loaded(5).d20(20, 19, 1), new Supplies(), stage);
            stage.watch(f.party, f.foes);
            assertEquals(healer, next(f));
            healer.mana = 30;
            stage.take();
            f.act(Order.skill(D.skill("Ward"), own ? healer : tank));
            next(f);
            Segment seg = stage.take();
            assertNotNull(seg.beat("Ward: Healer"));
            List<Cue> flies = seg.cues.stream().filter(c -> c.kind == Cue.Kind.EFFECT && c.what.equals("travel")).toList();
            assertEquals(own ? 0 : 1, flies.size(), own ? "on herself" : "on a friend");
            if (!own) assertEquals(tank, flies.getFirst().other);
        }
    }

    @Test
    void whatASplittingEliteLeavesArrivesWhereItFell() {
        Unit warrior = sturdy(Unit.hero(K, D.hero("Warrior"), 3));
        Unit elite = Unit.enemy(K, D.enemy("Zombie"), Plays.stageAt(K, 3), K.NORMAL, false, 1);
        elite.affix = Unit.Affix.SPLITTING;
        elite.hp = 1;
        StagePlayer stage = new StagePlayer(K, A, MINE, null);
        // the Warrior first (15 + 6 against 1 + 4), and his Strike shows 15: it falls, and a 15 keeps a Zombie down
        Fight f = new Fight(K, D, List.of(warrior), List.of(elite), new Loaded(2).d20(15, 1, 15), new Supplies(), stage);
        stage.watch(f.party, f.foes);
        assertEquals(warrior, f.advance());
        f.onrush(false);
        stage.take();
        f.act(Order.skill(D.strike(), elite));
        next(f);
        Segment seg = stage.take();

        assertEquals(3, f.foes.size(), "the rules put the two in the fight");
        Unit a = f.foes.get(1), b = f.foes.get(2);
        Beat blow = seg.beat("Strike: Warrior");
        List<String> got = seg.lines(blow);
        int down = -1;
        for (String line : got) if (line.contains("CLIP down Zombie")) down = Integer.parseInt(line.trim().split(" ")[0]);
        assertTrue(down > 0, "the elite falls in the blow:\n" + String.join("\n", got));
        int at = down + 600;
        for (Unit c : List.of(a, b)) {
            assertNotNull(c);
            assertNull(c.affix, "what it leaves is no elite");
        }
        String arrive = String.format("%5d MOVE arrive Zombie > Zombie 500ms", at);
        assertEquals(2, got.stream().filter(arrive::equals).count(), "both arrive where it fell, at once:\n" + String.join("\n", got));
        assertEquals(2, got.stream().filter(String.format("%5d PLATE show Zombie", at)::equals).count());
        assertEquals(a.maxHp, b.maxHp, "the two share the elite's health alike");
        assertEquals(2, got.stream().filter(String.format("%5d PLATE hp Zombie %d", at, a.maxHp)::equals).count(), "each plate comes up with its health");
        int stand = at + Math.max(500, A.small("fresh", 1));        // and until they would show a clip at all (small.fresh)
        assertEquals(stand, blow.settleAt, "the hand-off waits until they stand");
        assertEquals(stand + 600 - blow.start, blow.length, "and lasts as long as it does after any blow");
        assertTrue(seg.beat("turn Warrior") == null || seg.beat("turn Warrior").start >= stand, "no turn opens while they slide");
        int fall = -1;
        for (String line : got) if (line.contains("PLATE hide Zombie")) fall = Integer.parseInt(line.trim().split(" ")[0]);
        assertEquals(at, fall, "the elite's plate goes as the two come in:\n" + String.join("\n", got));
    }

    @Test
    void aStrikeTakesOnePointFourSeconds() {
        Unit mage = sturdy(Unit.hero(K, D.hero("Mage"), 1)), warrior = sturdy(Unit.hero(K, D.hero("Warrior"), 1));
        Unit zombie = sturdy(Unit.enemy(K, D.enemy("Zombie"), Plays.stageAt(K, 1), K.NORMAL, false, 1));
        StagePlayer stage = new StagePlayer(K, A, MINE, null);
        // the order: the Warrior (15 + 6), the Mage (10 + 5), the Zombie (1 + 4); both Strikes roll a 15, a hit
        Fight f = new Fight(K, D, List.of(mage, warrior), List.of(zombie), new Loaded(2).d20(10, 15, 1, 15, 15), new Supplies(), stage);
        stage.watch(f.party, f.foes);
        assertEquals(warrior, f.advance());
        assertEquals(Fight.Ask.ONRUSH, f.asks(), "the Warrior's Onrush is asked as his turn starts");
        f.onrush(false);
        stage.take();
        f.act(Order.skill(D.strike(), zombie));
        assertEquals(mage, next(f));
        Segment blow = stage.take();
        f.act(Order.skill(D.strike(), zombie));
        next(f);
        Segment bolt = stage.take();

        assertEquals(1780, blow.beat("Strike: Warrior").length);    // he runs in at the tab's dash: 0.38 s longer
        List<String> got = sheet(blow, "Strike: Warrior");
        assertEquals(1280, blow.beat("turn Mage").start);
        got.removeIf(line -> line.startsWith("1280 "));         // the Mage's turn opens inside the settle
        same(List.of(
                "0 PANEL skill-name Warrior 1780ms \"Strike\"",
                "0 PANEL skillbar-away Warrior 225ms",
                "0 PLATE hide Mage",
                "0 MARK target Zombie > Warrior 800ms",             // (Dec 24) a gem hangs over the one it is aimed at until it lands
                "0 CLIP windup Warrior 300ms \"Battleaxe:DownstrikeCharging\"",                      // a wind-up you can read: at least 0.3 s
                "0 EFFECT gather Warrior 300ms \"plain\"",
                "0 CAMERA push Warrior 300ms",
                "0 SOUND windup \"plain\"",
                "150 PANEL roll Warrior 1630ms \"Strike\" [15]",
                "300 MOVE dash Warrior > Zombie 500ms",
                "300 CAMERA follow Warrior > Zombie 500ms",
                "300 SOUND travel \"plain\"",
                "367 CLIP attack Warrior \"Battleaxe:SwingLeft\"",        // the axe comes round as the hit lands
                "800 HOLD hit Warrior > Zombie 80ms",
                "800 TINT plain Zombie 50 267ms",
                "800 CAMERA jolt Zombie 0.6 66ms",
                "800 EFFECT land Zombie \"plain\"",
                "800 NUMBER hit Zombie \"plain\" [Hit]",
                "800 SOUND hit \"plain\"",
                "800 PLATE hp Zombie",
                "880 PLATE drain Zombie 225ms",
                "880 CLIP hurt Zombie \"Rpg_Zombie:Hurt1\"",
                "880 MOVE knockback Zombie 0.6 300ms",
                "880 MOVE home Warrior 300ms",
                "880 SOUND recoil \"plain\"",
                "1180 CAMERA return 400ms",
                "1180 PLATE show Mage",
                "1180 PANEL mana Warrior 8..12 225ms",              // a Strike brings one more Flow: 4 + 4 + 4
                "1180 PANEL signature Warrior 0..20 225ms",
                "1180 PANEL strip \"next\"",
                "1180 SOUND settle \"plain\""
        ), got);

        assertEquals(1640, bolt.beat("Strike: Mage").length);       // its bolt flies for 0.36 s (the Motion tab, Dec 9)
        got = sheet(bolt, "Strike: Mage");
        same(List.of(
                "0 PANEL skill-name Mage 1640ms \"Strike\"",
                "0 PANEL skillbar-away Mage 225ms",
                "0 PLATE hide Warrior",
                "0 MARK target Zombie > Mage 660ms",
                "0 CLIP cast Mage 300ms \"Spellbook:CastHurlCharging\"",                           // a spark on the staff
                "0 EFFECT gather Mage 300ms \"arcane\"",
                "0 CAMERA push Mage 300ms",
                "0 SOUND windup \"arcane\"",
                "150 PANEL roll Mage 1490ms \"Strike\" [15]",
                "167 CLIP release Mage \"Spellbook:CastHurlCharged\"",
                "300 EFFECT travel Mage > Zombie 360ms \"arcane\"", // a small bolt, long enough in flight to be seen
                "300 CAMERA follow Mage > Zombie 360ms",
                "300 SOUND travel \"arcane\""
        ), got.subList(0, 13));
        assertTrue(got.contains("660 HOLD hit Mage > Zombie 80ms"));
        assertTrue(got.contains("660 NUMBER hit Zombie \"arcane\" [Hit]"));       // a puff, the number and the reading
        assertFalse(got.toString().contains("MOVE dash"), "a caster does not run in");
        assertFalse(got.toString().contains("stay-"), "a Strike leaves nothing behind");
    }

    static List<String> names(Segment seg) {
        List<String> out = new ArrayList<>();
        for (Beat b : seg.beats) out.add(b.name);
        return out;
    }
}
