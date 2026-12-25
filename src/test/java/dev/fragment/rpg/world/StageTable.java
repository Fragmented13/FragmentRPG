package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Stage;

import java.util.ArrayList;
import java.util.List;

/**
 * Prints how named fights stand at stage.json's numbers: each unit's seat, how much of it shows and how tall it is at
 * 1920 by 1080. A tool for tuning away from the game and for the notes (what /rpg stage prints in it):
 * java -cp target/classes:target/test-classes:(gson) dev.fragment.rpg.world.StageTable [key=value ...]
 * How near every pack of the lands is seen, the worst first, is Packs' table (dev.fragment.rpg.world.Packs [journeys] [key=value ...]).
 * where key is a path in stage.json (camera.fov=50), or one of echelon, line and columns: how the two ranks stand (a
 * trial; ranks by the d20 rules). A test helper: game code never calls it.
 */
public final class StageTable {
    static final String[][][] FIGHTS = {
            {{"test"}, {"Mage", "Bear"}, {"Wolf", "Skeleton Archer", "Trork Warrior"}},
            {{"solo"}, {"Mage", "Bear", "Wolf", "Owl"}, {"Wolf", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"coop"}, {"Tank", "Warrior", "Mage", "Healer"}, {"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"boss"}, {"Mage", "Bear", "Wolf", "Owl"}, {"Trork Chieftain", "Trork Warrior", "Ghoul"}},
            {{"mini"}, {"Mage", "Bear", "Wolf", "Owl"}, {"Aberrant Brute", "Zombie", "Skeleton Archer"}},
            {{"wolves"}, {"Mage", "Bear", "Wolf", "Wolf"}, {"Wolf", "Wolf", "Wolf", "Wolf"}},
            {{"duel"}, {"Mage"}, {"Wolf"}},
    };

    /** The size a creature stands at in his game, beside its box: the one its look names (clips.json scale), else the middle of what the game draws its role at (its model asset's MinScale and MaxScale, 0.8.3). */
    static double scale(String unit) {
        Look.UnitLook l = LOOK.unit(unit);
        if (l != null && l.scale() > 0) return l.scale();
        return switch (unit) {
            case "Wolf" -> 0.85;
            case "Bear" -> 1.075;
            case "Trork Warrior", "Trork Doctor Witch", "Aberrant Brute", "Trork Sentry", "Goblin Guardian" -> 1.1;
            case "Trork Chieftain", "Goblin Miner" -> 1.15;
            case "Goblin Burner" -> 1.2;
            case "Goblin Mace" -> 1.4;
            default -> 1.0;
        };
    }

    private static final Look LOOK = Look.load();
    private static final Kit KIT = Kit.load();

    /** A formation as Lineup stands it, away from the game: its names (the party by threat, then the enemies), seats, ranks and shot. */
    record Stood(List<String> names, List<Boolean> back, List<Stage.Seat> seats, Stage.Shot shot, int party, double partySpread, double enemySpread) { }

    /**
     * Stands a named party against named enemies one of the three ways, as Lineup.lay does it: the party by threat (the
     * rules the stage plays today), each unit's rank by the d20 rules, each creature at the middle of its scale.
     */
    static Stood stand(Look look, String[] party, String[] enemies, Stage.Ranks ranks) {
        RulesData data = RulesData.defaults();
        dev.fragment.rpg.rules.RulesData d20 = dev.fragment.rpg.rules.RulesData.defaults();
        List<UnitDef> p = new ArrayList<>();
        List<Boolean> heroes = new ArrayList<>();
        for (String n : party) {
            UnitDef d;
            boolean hero = true;
            try {
                d = data.hero(n);
            } catch (IllegalArgumentException e) {
                d = data.ally(n);
                hero = false;
            }
            p.add(d);
            heroes.add(hero);
        }
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < p.size(); i++) order.add(i);
        order.sort((x, y) -> Double.compare(p.get(y).threat, p.get(x).threat));
        List<String> names = new ArrayList<>();
        List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>();
        List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
        for (int i : order) {
            UnitDef d = p.get(i);
            names.add(d.name);
            mine.add(look.unit(d.name) == null ? look.player.box() : look.unit(d.name).box().scaled(scale(d.name)));
            mineBack.add(Ranked.back(d20, d.name, heroes.get(i) ? Ranked.HERO : Ranked.ALLY));
        }
        for (String n : enemies) {
            names.add(n);
            theirs.add(look.unit(n).box().scaled(scale(n)));
            theirsBack.add(Ranked.back(d20, n, Ranked.ENEMY));
        }
        Stage.Lens lens = look.lens(ranks);
        List<Boolean> back = new ArrayList<>(mineBack);
        back.addAll(theirsBack);
        if (ranks == Stage.Ranks.COLUMNS) {
            Stage.Corner corner = look.rankNumbers().close() == null ? null : BattleHud.corner(KIT, java.util.Arrays.stream(enemies).anyMatch(n -> dev.fragment.rpg.stage.Moments.defaults().stars().containsKey(n)), enemies.length);
            Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, look.numbers(), look.rankNumbers(), lens, Lineup.ASPECT, corner, look.rankNumbers().close() == null ? 1 : look.nearest());
            return new Stood(names, back, c.seats(), c.shot(), mine.size(), c.partySpread(), c.enemySpread());
        }
        List<Stage.Seat> seats = ranks == Stage.Ranks.ECHELON ? Stage.formation(mine, theirs, look.numbers(), lens)
                : Stage.formation(mine, mineBack, theirs, theirsBack, look.numbers(), look.rankNumbers(), lens, ranks);
        return new Stood(names, back, seats, Stage.fit(seats, lens, Lineup.ASPECT), mine.size(), 0, 0);
    }

    public static void main(String[] args) {
        Look look = Look.load();
        for (String a : args) {
            // a trial (Dec 11): the two ranks as the echelon, the line or the columns, as /rpg stage's own words
            if (a.equals("echelon") || a.equals("line") || a.equals("columns")) {
                look.set("seats.ranks", a.equals("columns") ? 2 : a.equals("line") ? 1 : 0);
                continue;
            }
            String[] kv = a.split("=");
            String why = look.set(kv[0], Double.parseDouble(kv[1]));
            if (why != null) throw new IllegalArgumentException(why);
        }
        Stage.Ranks ranks = look.ranks();
        for (String[][] f : FIGHTS) {
            Stood st = stand(look, f[1], f[2], ranks);
            List<Stage.Seat> seats = st.seats();
            Stage.Shot shot = st.shot();
            List<Stage.Seen> seen = Stage.covered(seats, shot, look.fov(), 1920, 1080, 4);
            double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
            for (Stage.Seat s : seats) {
                lo = Math.min(lo, s.f0());
                hi = Math.max(hi, s.f1());
            }
            if (ranks == Stage.Ranks.ECHELON) {
                System.out.printf("%s: eye f %.2f r %.2f u %.2f, %.2f times back, looks at f %.2f%n", f[0][0], shot.eye()[0], shot.eye()[1], shot.eye()[2], shot.back(), shot.at()[0]);
            } else {
                System.out.printf("%s, %s: eye f %.3f r %.3f u %.3f, %.2f times back, looks at f %.3f r %.3f; %.1f blocks end to end%s%n", f[0][0], ranks == Stage.Ranks.COLUMNS ? "columns" : "line",
                        shot.eye()[0], shot.eye()[1], shot.eye()[2], shot.back(), shot.at()[0], shot.at()[1], hi - lo,
                        ranks == Stage.Ranks.COLUMNS ? String.format("; rows %.1f and %.1f apart", st.partySpread(), st.enemySpread()) : "");
            }
            for (int i = 0; i < seats.size(); i++) {
                Stage.Seat s = seats.get(i);
                Stage.Seen v = seen.get(i);
                if (ranks == Stage.Ranks.ECHELON) {
                    System.out.printf("   %-16s f %6.2f r %5.2f  %3.0f%% shown  %3.0f px tall  x %4.0f..%4.0f  y %4.0f..%4.0f%n", st.names().get(i), s.f(), s.r(), 100 * v.shown(), v.tallPx(), v.x0(), v.x1(), v.y0(), v.y1());
                } else {
                    System.out.printf("   %-16s %-5s f %7.3f r %6.3f  %3.0f%% shown  %5.1f px tall  x %4.0f..%4.0f  y %4.0f..%4.0f%n", st.names().get(i), st.back().get(i) ? "back" : "front", s.f(), s.r(),
                            100 * v.shown(), v.tallPx(), v.x0(), v.x1(), v.y0(), v.y1());
                }
            }
        }
    }
}
