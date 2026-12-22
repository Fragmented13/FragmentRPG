package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.List;

/**
 * A saved run of any older shape brought up to today's, one small step at a time ({@code v1 → v2 → v3 → v4 → v5 → v6 → v7}), before
 * {@link Run#fromJson} reads it. Each step has a golden file of its version under src/test/resources/saves
 * (OldSavesTest). Older versions are read forever: a step is never removed.
 *
 * <p>The rule (the review of Dec 16, SPEC item 2): from v3 a save names everything by its id, never by an enum's
 * position; a field the save lacks takes "none"; an id the game no longer knows is dropped with a note; only a class
 * the game no longer has sets a save aside.
 */
public final class SaveMigrations {
    private SaveMigrations() { }

    /**
     * The orders in which v1 and v2 wrote their tallies by position, frozen as they were then (0.1.48 to 0.1.50).
     * Never read from today's enums: an enum that grows or is reordered would misread every old save.
     */
    static final List<String> V2_COUNTS = List.of("camps", "breathers", "wentOn", "food", "diceGained", "diceSpent", "ambushes", "affixes");
    static final List<String> V2_DOORS = List.of("plain", "elite", "treasure", "trap", "shrine");
    static final List<String> V2_POWERS = List.of("Grit", "Onrush", "Draw Deep", "Daybreak");
    static final List<String> V2_STYLES = List.of("fire", "ice", "berserker", "crusader", "dawn", "seer", "warden", "juggernaut");

    /**
     * A copy of a saved run (Run.toJson's object) in today's shape. A shape newer than this game's is refused: it may
     * hold what this game cannot read.
     */
    public static JsonObject toCurrent(JsonObject run) {
        int v = Json.whole(run, "v", 0);
        if (v < 1 || v > Run.SAVE_VERSION) {
            throw new IllegalArgumentException("a saved run of shape " + v + " (this game reads 1 to " + Run.SAVE_VERSION + ")");
        }
        JsonObject o = run.deepCopy();
        if (v == 1) o = v1to2(o);
        if (Json.whole(o, "v", 0) == 2) o = v2to3(o);
        if (Json.whole(o, "v", 0) == 3) o = v3to4(o);
        if (Json.whole(o, "v", 0) == 4) o = v4to5(o);
        if (Json.whole(o, "v", 0) == 5) o = v5to6(o);
        if (Json.whole(o, "v", 0) == 6) o = v6to7(o);
        return o;
    }

    /** v1 (0.1.48, before styles): no style taken or offered, no camp counted for the Seer's deed, no kept dice. */
    static JsonObject v1to2(JsonObject o) {
        o.addProperty("v", 2);
        if (!Json.has(o, "camps")) o.addProperty("camps", 0);
        if (!Json.has(o, "camped")) o.addProperty("camped", false);
        if (!Json.has(o, "offers")) o.add("offers", new JsonArray());
        JsonObject sup = o.getAsJsonObject("supplies");
        if (sup != null && !Json.has(sup, "kept")) sup.add("kept", new JsonArray());
        JsonObject t = o.getAsJsonObject("tally");
        if (t != null && !Json.has(t, "styles")) t.add("styles", new JsonArray());
        JsonObject cp = o.getAsJsonObject("checkpoint");
        if (cp != null) {
            if (!Json.has(cp, "camps")) cp.addProperty("camps", 0);
            if (!Json.has(cp, "kept")) cp.add("kept", new JsonArray());
        }
        return o;
    }

    /**
     * v2 (0.1.50) to v3: the tallies, lists by the enums' positions, become maps by id (counts by name, doors by word,
     * powers by label, styles by word), and each member names its class.
     */
    static JsonObject v2to3(JsonObject o) {
        o.addProperty("v", 3);
        JsonObject t = o.getAsJsonObject("tally");
        if (t != null) {
            JsonObject n = new JsonObject();
            n.add("counts", byId(t.get("counts"), V2_COUNTS));
            n.add("doors", byId(t.get("doors"), V2_DOORS));
            n.add("powers", byId(t.get("powers"), V2_POWERS));
            n.add("styles", byId(t.get("styles"), V2_STYLES));
            o.add("tally", n);
        }
        JsonArray heroes = o.getAsJsonArray("heroes"), allies = o.getAsJsonArray("allies");
        JsonArray members = o.getAsJsonArray("party");
        if (heroes != null && allies != null && members != null) {
            for (int i = 0; i < members.size(); i++) {
                JsonElement name = i < heroes.size() ? heroes.get(i) : i - heroes.size() < allies.size() ? allies.get(i - heroes.size()) : null;
                if (name != null) members.get(i).getAsJsonObject().add("class", name.deepCopy());
            }
        }
        return o;
    }

    /**
     * v3 (0.1.51) to v4: the Seer's kept dice, one list for the party, become dice by seat: the list goes to the first
     * member who is a Seer (the party's own, or at the checkpoint the checkpoint's), as there could be only one then.
     * A list with no Seer to keep it is dropped: no rule could read it.
     */
    static JsonObject v3to4(JsonObject o) {
        o.addProperty("v", 4);
        int seer = -1, cpSeer = -1;
        JsonArray members = o.getAsJsonArray("party");
        if (members != null) for (int i = 0; i < members.size() && seer < 0; i++) {
            if ("seer".equals(Json.str(members.get(i).getAsJsonObject(), "style", ""))) seer = i;
        }
        JsonObject cp = Json.has(o, "checkpoint") ? o.getAsJsonObject("checkpoint") : null;
        if (cp != null && Json.has(cp, "styles")) {
            JsonArray st = cp.getAsJsonArray("styles");
            for (int i = 0; i < st.size() && cpSeer < 0; i++) if ("seer".equals(st.get(i).getAsString())) cpSeer = i;
        }
        JsonObject sup = Json.has(o, "supplies") ? o.getAsJsonObject("supplies") : null;
        if (sup != null) sup.add("kept", bySeat(sup.get("kept"), seer));
        if (cp != null) cp.add("kept", bySeat(cp.get("kept"), cpSeer));
        return o;
    }

    /**
     * v4 (0.1.51, and the Dec 16 builds after it that wrote "started" only when a hero had one) to v5: the style each hero
     * started the run in, by seat ("" for none). A v4 save that has none started none.
     */
    static JsonObject v4to5(JsonObject o) {
        o.addProperty("v", 5);
        if (!Json.has(o, "started")) {
            JsonArray st = new JsonArray();
            JsonArray heroes = o.getAsJsonArray("heroes");
            for (int i = 0; heroes != null && i < heroes.size(); i++) st.add("");
            o.add("started", st);
        }
        return o;
    }

    /**
     * v5 to v6 (C2, Dec 16): the cards. A v5 run holds none: no card by seat, no knot waiting, no evolution, no deed
     * counted, nothing offered; its checkpoint the same.
     */
    static JsonObject v5to6(JsonObject o) {
        o.addProperty("v", 6);
        if (!Json.has(o, "cards")) o.add("cards", new CardRun().toJson());
        if (!Json.has(o, "cardOffers")) o.add("cardOffers", new JsonArray());
        if (!Json.has(o, "evolving")) o.add("evolving", new JsonArray());
        JsonObject cp = Json.has(o, "checkpoint") ? o.getAsJsonObject("checkpoint") : null;
        if (cp != null && !Json.has(cp, "cards")) cp.add("cards", new CardRun().toJson());
        return o;
    }

    /**
     * v6 to v7 (growth's second version, Dec 22): what the heroes took is written beside the cards when Rules.GROWTH is on. A
     * v6 run has none, and what a save lacks is none: only its number changes.
     */
    static JsonObject v6to7(JsonObject o) {
        o.addProperty("v", 7);
        return o;
    }

    private static JsonObject bySeat(JsonElement list, int seat) {
        JsonObject out = new JsonObject();
        if (list != null && list.isJsonArray() && list.getAsJsonArray().size() > 0 && seat >= 0) out.add(Integer.toString(seat), list.deepCopy());
        return out;
    }

    /** A list of counts by position, read in the frozen order: a count past the order's end has no id and is dropped. */
    private static JsonObject byId(JsonElement list, List<String> ids) {
        JsonObject out = new JsonObject();
        if (list == null || list.isJsonNull()) return out;
        int[] xs = Json.wholes(list, "tally");
        for (int i = 0; i < xs.length && i < ids.size(); i++) if (xs[i] != 0) out.addProperty(ids.get(i), xs[i]);
        return out;
    }
}
