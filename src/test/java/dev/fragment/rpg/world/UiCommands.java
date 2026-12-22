package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * What the client is told, held to what it is known to take: every command names an element the markup has, sets one of the seven
 * properties the code has ever set in his game, and names a texture the kit has. A command it does not take throws a player out.
 */
final class UiCommands {
    static final Path UI = Fixtures.root().resolve(Path.of("assets", "Common", "UI", "Custom", "Hud", "FragmentRPG")), KIT = UI.resolve("Kit");
    static final Set<String> PROPERTIES = Set.of("Anchor", "Visible", "Text", "Background", "Style.TextColor", "AssetPath", "MaskTexturePath");
    /** Textures at one size: a sheet a Sprite plays. */
    static final Set<String> SHEETS = Set.of("Halo");

    private UiCommands() { }

    /** Every element id in the markup files named. */
    static Set<String> ids(String... files) throws IOException {
        Set<String> out = new HashSet<>();
        for (String f : files) {
            Matcher m = Pattern.compile("#([A-Za-z0-9_]+)\\s*\\{").matcher(Files.readString(UI.resolve(f), StandardCharsets.UTF_8).replaceAll("//[^\n]*", ""));
            while (m.find()) out.add(m.group(1));
        }
        return out;
    }

    /** Checks every command in the builder against the ids given, and the textures it names against the kit. Returns how many. */
    static int check(Kit kit, UICommandBuilder cmd, Set<String> ids, String what) {
        int n = 0;
        for (CustomUICommand c : cmd.getCommands()) {
            n++;
            switch (c.type) {
                case Append -> assertTrue(Files.exists(UI.resolve(c.text.substring(BattleHud.DIR.length()))), what + ": appends " + c.text);
                case AppendInline -> assertTrue(ids.contains(c.selector.substring(1)), what + ": appends into " + c.selector);
                case Set -> {
                    assertTrue(c.selector.startsWith("#"), what + ": " + c.selector);
                    int dot = c.selector.indexOf('.');
                    String id = c.selector.substring(1, dot), property = c.selector.substring(dot + 1);
                    assertTrue(ids.contains(id), what + " sets " + c.selector + ", and the markup has no #" + id);
                    assertTrue(PROPERTIES.contains(property), what + " sets " + c.selector + ": a property never tried from the code");
                    JsonElement v = JsonParser.parseString(c.data).getAsJsonObject().get("0");
                    switch (property) {
                        case "Background", "MaskTexturePath" -> {
                            String path = v.getAsString();
                            assertTrue(path.startsWith(Kit.DIR) && path.endsWith(".png"), what + ": " + c.selector + " = " + path);
                            piece(kit, path.substring(Kit.DIR.length(), path.length() - 4), what);
                        }
                        case "Anchor" -> {
                            JsonObject a = v.getAsJsonObject();
                            assertTrue(a.has("Width") && a.has("Height"), what + ": " + c.selector + " without a size: " + a);
                            assertTrue(a.get("Width").getAsInt() > 0 && a.get("Height").getAsInt() > 0, what + ": " + c.selector + " is " + a);
                        }
                        case "Style.TextColor" -> assertTrue(v.getAsString().matches("#[0-9a-f]{6}"), what + ": " + c.selector + " = " + v);
                        case "Visible" -> assertTrue(v.getAsJsonPrimitive().isBoolean(), what + ": " + c.selector);
                        case "Text" -> {
                            assertTrue(v.getAsString().indexOf(dev.fragment.rpg.stage.Words.MARK) < 0 && v.getAsString().indexOf('{') < 0, what + ": " + c.selector + " says " + v);
                            for (char ch : v.getAsString().toCharArray()) {
                                assertTrue(ch < 128 || ch == '·' || ch == '»', what + ": " + c.selector + " has the character " + (int) ch);
                            }
                        }
                        case "AssetPath" -> assertTrue(v.getAsString().matches("Icons/ModelsGenerated/[A-Za-z0-9_]+\\.png"), what + ": " + v);
                        default -> { }
                    }
                }
                default -> throw new AssertionError(what + ": a " + c.type + " command, which the interface never sends");
            }
        }
        return n;
    }

    /** A texture the kit has, and its files. */
    static void piece(Kit kit, String name, String where) {
        assertTrue(kit.has(name), where + " names the texture " + name + ", which rpg/kit.json does not have");
        assertTrue(Files.exists(KIT.resolve(name + ".png")) && (SHEETS.contains(name) || kit.once(name) || Files.exists(KIT.resolve(name + "@2x.png"))), name + " is not on disk at both sizes");
    }
}
