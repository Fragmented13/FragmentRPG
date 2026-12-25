package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What a scene tells of every enemy there is, as the stage says it (its numbers are the rules'): the 28 ordinary ones' cards, the eight bosses' crests, the cards of their other
 * moments. For TitleTest, and as scenes for tools/hud_proof.py:
 *
 *   java ... dev.fragment.rpg.world.TitleScenes <folder>               each as it stands
 *   java ... dev.fragment.rpg.world.TitleScenes <folder> film "Name"   one from its first step to its last, a file a step (its name ends in when it is, ms)
 */
final class TitleScenes {
    /** One of them: whom it is about, in which of its moments, what is said (with its stars), how long its beat is. */
    record Told(String name, String moment, String said, int lasts, boolean great, boolean star) {
        String file() {
            return (star ? great ? "boss_" : "line_" : "foe_") + Kit.key(name) + (star && !great ? "_" + moment : "");
        }

        long ms() {
            return lasts + Title.AFTER;
        }
    }

    private TitleScenes() { }

    /** Everything a scene ever tells of an enemy, played by the stage. */
    static List<Told> all() {
        Rules k = Rules.play();
        k.lay("foes");
        RulesData data = RulesData.defaults();
        dev.fragment.rpg.rules.Stage st = dev.fragment.rpg.rules.Run.plan(k).get(8);
        Map<String, Told> out = new LinkedHashMap<>();
        Moments m = Moments.defaults();
        List<String> names = new ArrayList<>(m.meets().keySet());
        for (String n : m.stars().keySet()) names.add(n);
        for (String n : names) {
            List<Unit> mine = new ArrayList<>();
            for (String c : List.of("Tank", "Warrior", "Mage", "Healer")) mine.add(Unit.hero(k, data.hero(c), 9));
            boolean star = m.stars().containsKey(n);
            for (String moment : star ? List.copyOf(m.stars().get(n).lines().keySet()) : List.of(Moments.MEETS)) {
                List<Unit> foes = Foes.stand(k, data, List.of(n), st, 4);
                StagePlayer stage = new StagePlayer(k, Actions.defaults(), new StagePlayer.Options());
                stage.watch(mine, foes);
                String said = null;
                int lasts = 0;
                if (List.of(Moments.ENTERS, Moments.TOLD, Moments.HALF, Moments.MEETS, Moments.FALLS).contains(moment)) {
                    for (Segment s : stage.reel(List.of(moment))) for (Cue c : s.cues) {
                        if (c.kind != Cue.Kind.SCENE || !c.what.equals("title")) continue;
                        said = c.text;
                        lasts = c.lasts;
                    }
                } else {                                        // (it kneels, it is free: what brings those on is a whole fight)
                    said = m.stars().get(n).lines().get(moment);
                    for (Moments.Beat b : m.of(foes.getFirst(), moment).beats()) if (b.does().equals("title")) lasts = b.ms();
                }
                if (lasts > 0) out.put(n + "/" + moment, new Told(n, moment, said, lasts, moment.equals(Moments.ENTERS), star));
            }
        }
        return List.copyOf(out.values());
    }

    /** The screen since ms after it began. */
    static UICommandBuilder draw(Kit kit, Told t, long since, boolean calm) {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : BattleHud.FILES) cmd.append(BattleHud.DIR + f);
        for (String panel : SceneCue.PANELS) BattleHud.show(cmd, panel, false);
        if (t.great()) Moment.draw(cmd, kit, Moment.boss(kit, t.name(), t.said()), since, t.ms(), calm);
        else Title.draw(cmd, kit, Title.of(kit, t.name(), t.said(), t.star()), since, t.ms(), calm);
        return cmd;
    }

    public static void main(String[] a) throws IOException {
        Path out = Path.of(a[0]);
        Files.createDirectories(out);
        Kit kit = Kit.load();
        boolean film = a.length > 2 && a[1].equals("film");
        for (Told t : all()) {
            if (!film) write(out.resolve(t.file() + ".json"), draw(kit, t, Math.min(1500, t.ms() - 300), false));
            else if (t.name().equals(a[2]) && (a.length < 4 || t.moment().equals(a[3]))) {
                for (long at = 0; at <= t.ms() + Moment.STEP; at += Moment.STEP) write(out.resolve(String.format("%s_%04d.json", t.file(), at)), draw(kit, t, at, false));
            }
        }
        System.out.println("written to " + out);
    }

    private static void write(Path to, UICommandBuilder cmd) throws IOException {
        JsonArray all = new JsonArray();
        for (CustomUICommand c : cmd.getCommands()) {
            JsonObject o = new JsonObject();
            o.addProperty("type", c.type.name());
            if (c.selector != null) o.addProperty("selector", c.selector);
            if (c.data != null) o.addProperty("data", c.data);
            if (c.text != null) o.addProperty("text", c.text);
            all.add(o);
        }
        Files.writeString(to, all.toString(), StandardCharsets.UTF_8);
    }
}
