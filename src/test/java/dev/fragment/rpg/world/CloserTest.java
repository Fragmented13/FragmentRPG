package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.StagePlayer;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * A fight that thins out is seen from nearer (Dec 23): as a round opens with fewer enemies than the last one did, those that are left close up in the middle of
 * their side and the eye comes in. Angel's first mini-boss was ten rounds of a Brute 172 px tall at the edge of an empty meadow; alone it stands over 300 now.
 */
class CloserTest {
    private static final Look LOOK = Look.load();
    private static final RulesData D = RulesData.defaults();
    private static final Stage.Lens LENS = LOOK.lens(Stage.Ranks.COLUMNS);

    private static Rules lands() {
        Rules k = Rules.play();
        k.lay("foes");
        return k;
    }

    /** Every room of the lands against the four, and the same room as its enemies fall from the last to the first: nobody smaller, nobody hidden or out of the picture, never nearer than it may. */
    @Test
    void whatIsLeftIsSeenFromNearer() {
        Rules k = lands();
        List<Stage.Size> mine = new ArrayList<>();
        List<Boolean> mineBack = List.of(false, false, true, true);
        for (int i = 0; i < 4; i++) mine.add(Look.PERSON);
        double least = 1, first = 0, last = 0;
        int rooms = 0;
        for (Foes.Room r : k.foes().rooms()) {
            List<Stage.Size> theirs = new ArrayList<>();
            List<Boolean> back = new ArrayList<>();
            for (String n : r.foes()) {
                theirs.add(LOOK.unit(n).box().scaled(StageTable.scale(n)));
                UnitDef d = k.foes().creature(n).def();
                back.add((d == null ? D.enemy(n) : d).rank == UnitDef.Rank.BACK);
            }
            Stage.Columns c = Stage.columns(mine, mineBack, theirs, back, LOOK.numbers(), LOOK.rankNumbers(), LENS, Lineup.ASPECT, null, LOOK.nearest());
            double was = 0, near = 9;
            for (int left = r.foes().size(); left >= 1; left--) {
                List<Stage.Seat> seats = left == r.foes().size() ? c.seats()
                        : Stage.enemiesAgain(c.seats().subList(0, 4), c.partySpread(), theirs.subList(0, left), back.subList(0, left), null, LOOK.numbers(), LOOK.rankNumbers(), LENS, Lineup.ASPECT, null, LOOK.nearest()).seats();
                Stage.Shot s = Lineup.overview(LOOK, seats, null);
                if (s.back() > near - 0.04) continue;           // not worth their walk (Battle.closeUp)
                near = s.back();
                String where = r.id() + " with " + left + " left";
                assertTrue(s.back() >= LOOK.nearest() - 1e-9, where);
                for (double[] x : Packs.shown(seats, s)) least = Math.min(least, x[0]);
                for (Stage.Seat x : seats) {                    // (bodies, not boxes: a tentacle may reach over the edge)
                    double[] on = Sight.body(x, s, LOOK.fov(), 0);
                    assertTrue(on[0] >= 60 && on[2] <= 1860 && on[1] > 230 && on[3] < 860, where + ": out of the picture, " + java.util.Arrays.toString(on));
                }
                double tall = Stage.covered(seats, s, LOOK.fov(), 1920, 1080, 8).get(0).tallPx();
                assertTrue(tall >= was * 0.97, where + ": the band is seen smaller, " + tall + " after " + was);
                was = tall;
                if (left == r.foes().size()) first += tall;
            }
            last += was;
            rooms++;
        }
        System.out.printf(Locale.ROOT, "CLOSER: %d rooms, a hero of the front %.0f px tall as they open, %.0f with one enemy left; the most covered shows %.2f of itself%n", rooms, first / rooms, last / rooms, least);
        assertTrue(last > 1.08 * first, first / rooms + " to " + last / rooms);       // (1.2 until the ranks stood close, Dec 24: a fight is seen from near as it opens, 181 px where it was 151)
        assertTrue(least > 0.7, "somebody is hidden: " + least);
    }

    /** The stage says so once, as the round opens, and only when fewer stand than when the last one did. */
    @Test
    void theyCloseUpAsARoundOpens() {
        Rules k = lands();
        int closed = 0, rounds = 0;
        for (Foes.Room r : k.foes().rooms()) {
            dev.fragment.rpg.rules.Stage st = Run.plan(k).get(Math.min(Run.plan(k).size(), 9 * r.land()) - 1);
            List<Unit> party = Run.party(k, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), st.level);
            for (Unit p : party) if (p.hero) Grown.put(k, D.growth(), p, null);
            StagePlayer stage = new StagePlayer(k, Actions.defaults(), new StagePlayer.Options());
            Fight f = new Fight(k, D, party, Foes.stand(k, D, r.foes(), st, 4), new Rng(11), new Supplies(3), stage);
            stage.watch(f.party, f.foes);
            SimPlayer player = new SimPlayer(k, D);
            int stood = -1;
            java.util.Set<Unit> down = new java.util.HashSet<>(), came = new java.util.LinkedHashSet<>(f.foes);
            while (true) {
                Unit u = f.advance();
                Segment seg = stage.take();
                List<Cue> cues = new ArrayList<>(seg.cues);
                for (int i = 0; i < cues.size(); i++) {
                    Cue c = cues.get(i);
                    if (c.kind == Cue.Kind.CLIP && c.what.equals("down") && c.unit.side == Unit.ENEMIES) down.add(c.unit);
                    if (c.kind == Cue.Kind.MOVE && c.what.equals("arrive")) {
                        came.add(c.unit);
                        down.remove(c.unit);
                    }
                    if (c.kind != Cue.Kind.PANEL || !c.what.equals("strip")) continue;
                    rounds++;
                    Cue again = null;
                    for (Cue o : cues) if (o.at == c.at && o.kind == Cue.Kind.MOVE && o.what.equals("closeUp")) again = o;
                    if (again != null) {
                        closed++;
                        Cue eye = null;
                        for (Cue o : cues) if (o.kind == Cue.Kind.CAMERA && o.what.equals("overview") && o.at == again.at + Actions.TICK) eye = o;
                        assertTrue(eye != null, r.id() + ": they close up and the picture stays where it was");
                    }
                    int stand = came.size() - down.size();
                    if (stood >= 0 && stand >= stood && down.isEmpty()) assertEquals(null, again, r.id() + ": nobody has fallen and they close up");
                    stood = stand;
                }
                if (u == null) break;
                dev.fragment.rpg.stage.Plays.answer(f, player, u);
            }
        }
        System.out.println("CLOSER: they closed up at " + closed + " of " + rounds + " rounds");
        assertTrue(closed > 30, closed + " of " + rounds);
    }
}
