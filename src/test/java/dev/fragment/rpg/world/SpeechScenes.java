package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Story;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/**
 * The caption (SpeechHud) as the commands a client would be sent, for tools/hud_proof.py to paint: a line of each kind, alone and over the
 * fight's panels. A picture of our own arithmetic, never of the client. {@code SpeechScenes <folder> [a file of lines: who|tag|words, + at
 * its end where another follows]}
 */
final class SpeechScenes {
    private SpeechScenes() { }

    /** The lines to look at: a hero met, one in a talk, a slate, a thing drawn, the keeper, the longest talk, the shortest bark. */
    static List<SpeechHud.Line> lines(Kit kit, Look look) {
        return List.of(
                line(kit, look, "Nell", "lost her nerve", "You're going in there? On purpose?", true),
                line(kit, look, "Hester", null, "I'm not following you. We're walking together.", true),
                line(kit, look, "Linnet", "lost her voice", "LINNET. That's me. Can I come?", true),
                line(kit, look, "Linnet", null, "[draws a heart. Crosses it out.]", false),
                line(kit, look, "Tally", null, "Four strangers. One morning. I didn't call you.", false),
                line(kit, look, "Barnaby", null, "Oh! Sorry!", false),
                line(kit, look, "Otto", null, "I stood fifteen years at one gate. This is exciting.", true),
                line(kit, look, "Quince", null, "I lost a thought. A big one. There was a person in it.", true));
    }

    static SpeechHud.Line line(Kit kit, Look look, String who, String tag, String text, boolean more) {
        Story story = Story.defaults();
        Story.Hero h = story.hero(who);
        boolean his = h == null;
        return new SpeechHud.Line(who, his ? story.colour : h.colour(), h == null ? null : h.cls(), Speech.face(who, h, his, kit, look), tag, text, his, who.equals(Speech.SLATE), more);
    }

    static UICommandBuilder shown(SpeechHud.Line l, boolean foot) {
        UICommandBuilder cmd = new UICommandBuilder();
        cmd.append(SpeechHud.FILE);
        cmd.append(SpeechHud.ROAD);
        if (foot) SpeechHud.onRoad(cmd, l);
        else SpeechHud.line(cmd, l);
        SpeechHud.at(cmd, foot, 0);
        SpeechHud.shown(cmd, true, foot);
        return cmd;
    }

    public static void main(String[] args) throws IOException {
        Path out = Path.of(args.length > 0 ? args[0] : "target/hud");
        Files.createDirectories(out);
        Kit kit = Kit.load();
        Look look = Look.load();
        int i = 0;
        List<SpeechHud.Line> lines = lines(kit, look);
        if (args.length > 1) {
            lines = new java.util.ArrayList<>();
            for (String s : Files.readAllLines(Path.of(args[1]))) {
                String[] w = s.split("\\|");
                boolean more = w[2].endsWith("+");
                lines.add(line(kit, look, w[0], w[1].isEmpty() ? null : w[1], more ? w[2].substring(0, w[2].length() - 1) : w[2], more));
            }
        }
        for (boolean foot : new boolean[]{false, true}) for (SpeechHud.Line l : lines) {
            JsonArray a = new JsonArray();
            for (CustomUICommand c : shown(l, foot).getCommands()) {
                JsonObject o = new JsonObject();
                o.addProperty("type", c.type.name());
                if (c.selector != null) o.addProperty("selector", c.selector);
                if (c.data != null) o.addProperty("data", c.data);
                if (c.text != null) o.addProperty("text", c.text);
                a.add(o);
            }
            Files.writeString(out.resolve((foot ? "road_" + (i++ - lines.size()) : "say_" + i++) + ".json"), new GsonBuilder().create().toJson(a), StandardCharsets.UTF_8);
        }
        System.out.println(i + " captions in " + out);
    }
}
