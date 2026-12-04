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
 * where key is a path in stage.json (camera.fov=50). A test helper: game code never calls it.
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

    static double scale(String unit) {
        return switch (unit) {
            case "Wolf" -> 0.85;
            case "Bear" -> 1.075;
            case "Trork Warrior", "Trork Doctor Witch", "Aberrant Brute" -> 1.1;
            case "Trork Chieftain" -> 1.15;
            default -> 1.0;
        };
    }

    public static void main(String[] args) {
        Look look = Look.load();
        for (String a : args) {
            String[] kv = a.split("=");
            String why = look.set(kv[0], Double.parseDouble(kv[1]));
            if (why != null) throw new IllegalArgumentException(why);
        }
        RulesData data = RulesData.defaults();
        for (String[][] f : FIGHTS) {
            List<UnitDef> p = new ArrayList<>();
            for (String n : f[1]) {
                UnitDef d;
                try {
                    d = data.hero(n);
                } catch (IllegalArgumentException e) {
                    d = data.ally(n);
                }
                p.add(d);
            }
            p.sort((x, y) -> Double.compare(y.threat, x.threat));
            List<String> names = new ArrayList<>();
            List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
            for (UnitDef d : p) {
                names.add(d.name);
                mine.add(look.unit(d.name) == null ? look.player.box() : look.unit(d.name).box().scaled(scale(d.name)));
            }
            for (String n : f[2]) {
                names.add(n);
                theirs.add(look.unit(n).box().scaled(scale(n)));
            }
            List<Stage.Seat> seats = Stage.formation(mine, theirs, look.numbers(), look.lens());
            Stage.Shot shot = Stage.fit(seats, look.lens(), Lineup.ASPECT);
            List<Stage.Seen> seen = Stage.covered(seats, shot, look.fov(), 1920, 1080, 4);
            System.out.printf("%s: eye f %.2f r %.2f u %.2f, %.2f times back, looks at f %.2f%n", f[0][0], shot.eye()[0], shot.eye()[1], shot.eye()[2], shot.back(), shot.at()[0]);
            for (int i = 0; i < seats.size(); i++) {
                Stage.Seat s = seats.get(i);
                Stage.Seen v = seen.get(i);
                System.out.printf("   %-16s f %6.2f r %5.2f  %3.0f%% shown  %3.0f px tall  x %4.0f..%4.0f  y %4.0f..%4.0f%n", names.get(i), s.f(), s.r(), 100 * v.shown(), v.tallPx(), v.x0(), v.x1(), v.y0(), v.y1());
            }
        }
    }
}
