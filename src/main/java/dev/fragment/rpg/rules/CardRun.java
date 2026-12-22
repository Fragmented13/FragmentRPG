package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/**
 * A run's cards (Rules.CARDS; docs/prompts.md "The offer, exactly" and "Evolutions"), by seat as the model's state
 * holds them: each hero's cards (id to rank, in the order taken), the offers since a knot first could be taken that
 * showed none, its evolutions, and its deed counters. {@link #offer} is the model's offer_cards, draw for draw, with the
 * simulated player's pick drawn at once (the player may take another of the cards shown: {@link Run#pickCard});
 * {@link #evolve} its evolve().
 */
public final class CardRun {
    public final Map<Integer, LinkedHashMap<String, Integer>> cards = new TreeMap<>();
    public final Map<Integer, Integer> knotWait = new TreeMap<>();
    public final Map<Integer, List<String>> evos = new TreeMap<>();
    public final Map<Integer, Map<String, Integer>> deeds = new TreeMap<>();

    /** One hero's offer at an even level: the cards shown, in their slots, and the one taken (the simulated player's first). */
    public record Offer(int seat, int level, List<String> slots, String taken) { }

    public LinkedHashMap<String, Integer> held(int seat) {
        return cards.computeIfAbsent(seat, s -> new LinkedHashMap<>());
    }

    public CardRun copy() {
        CardRun c = new CardRun();
        for (Map.Entry<Integer, LinkedHashMap<String, Integer>> e : cards.entrySet()) c.cards.put(e.getKey(), new LinkedHashMap<>(e.getValue()));
        c.knotWait.putAll(knotWait);
        for (Map.Entry<Integer, List<String>> e : evos.entrySet()) c.evos.put(e.getKey(), new ArrayList<>(e.getValue()));
        for (Map.Entry<Integer, Map<String, Integer>> e : deeds.entrySet()) c.deeds.put(e.getKey(), new LinkedHashMap<>(e.getValue()));
        return c;
    }

    // ================================================================================= the offer

    /**
     * One hero's offer at an even level, and the simulated player's pick (the model's offer_cards). Draws, in this order:
     * if it holds an up under its cap, one unit against UP_LEAN, and if under it one pick among those; if a knot may be
     * taken, one unit against KNOT_START + KNOT_STEP x the offers since that showed none, and if under it one pick among
     * the knots; one weighted pick for each open slot; if every slot is a rank-up and a new up is left, one pick among
     * the new; then the pick, one weighted draw. Null for no slot (the caller gives a potion; nothing drawn after).
     *
     * @param p the hero as it stands before the level (its reaction, power, style and stats, as the model's p)
     * @param names the skills it carries at that level (UnitDef.carriedAt of its class, or its subclass)
     */
    public Offer offer(Rules k, Cards pool, Unit p, int seat, int lv, List<Skill> names, Rng rng) {
        LinkedHashMap<String, Integer> got = held(seat);
        List<Cards.Card> ups = new ArrayList<>(), knots = new ArrayList<>();
        for (Cards.Card c : pool.cards.values()) {
            if (!c.cls().equals(p.name)) continue;
            if (!c.knot() && got.getOrDefault(c.id(), 0) < c.cap() && fits(k, p, c, names)) ups.add(c);
            if (c.knot() && !got.containsKey(c.id())) {
                boolean all = true;
                for (String n : c.needs()) all &= got.getOrDefault(n, 0) != 0;
                if (all && fits(k, p, c, names)) knots.add(c);
            }
        }
        List<Cards.Card> slots = new ArrayList<>();
        Cards.Card knot = null;
        List<Cards.Card> held = new ArrayList<>();
        for (Cards.Card c : ups) if (got.getOrDefault(c.id(), 0) != 0) held.add(c);
        if (!held.isEmpty() && rng.unit() < k.UP_LEAN) slots.add(held.get(rng.pick(held.size())));
        if (!knots.isEmpty()) {
            int wait = knotWait.getOrDefault(seat, 0);
            if (rng.unit() < k.KNOT_START + k.KNOT_STEP * wait) knot = knots.get(rng.pick(knots.size()));
            knotWait.put(seat, knot != null ? 0 : wait + 1);
        }
        Set<String> tags = new LinkedHashSet<>();
        for (Map.Entry<String, Integer> e : got.entrySet()) if (e.getValue() != 0) tags.add(pool.card(e.getKey()).tag());
        if (p.style != null && SUB_TAG.containsKey(p.style)) tags.add(SUB_TAG.get(p.style));
        List<Cards.Card> left = new ArrayList<>();
        for (Cards.Card c : ups) if (!slots.contains(c)) left.add(c);
        while (!left.isEmpty() && slots.size() < k.UP_OFFER - (knot != null ? 1 : 0)) {
            double[] w = new double[left.size()];
            for (int i = 0; i < w.length; i++) w[i] = tags.contains(left.get(i).tag()) ? k.UP_TAG_W : 1;
            slots.add(left.remove(rng.pick(w, w.length)));
        }
        boolean allHeld = !slots.isEmpty();
        for (Cards.Card c : slots) allHeld &= got.getOrDefault(c.id(), 0) != 0;
        if (k.UP_NEW_MIN != 0 && knot == null && allHeld) {
            List<Cards.Card> fresh = new ArrayList<>();
            for (Cards.Card c : ups) if (got.getOrDefault(c.id(), 0) == 0 && !slots.contains(c)) fresh.add(c);
            if (!fresh.isEmpty()) slots.set(slots.size() - 1, fresh.get(rng.pick(fresh.size())));
        }
        if (knot != null) slots.add(knot);
        if (slots.isEmpty()) return null;
        double[] w = new double[slots.size()];
        for (int i = 0; i < w.length; i++) {
            Cards.Card c = slots.get(i);
            w[i] = (c.knot() ? k.PICK_KNOT : 1) * (got.getOrDefault(c.id(), 0) != 0 ? k.PICK_HELD : 1) * c.w();
        }
        String take = slots.get(rng.pick(w, w.length)).id();
        got.merge(take, 1, Integer::sum);
        List<String> ids = new ArrayList<>();
        for (Cards.Card c : slots) ids.add(c.id());
        return new Offer(seat, lv, List.copyOf(ids), take);
    }

    /** The model's SUB_TAG: the tag a subclass leans the offer to. */
    static final Map<UnitDef.Style, String> SUB_TAG = Map.of(UnitDef.Style.FIRE, "fire", UnitDef.Style.ICE, "ice", UnitDef.Style.BERSERKER, "fury",
            UnitDef.Style.CRUSADER, "blade", UnitDef.Style.DAWN, "light", UnitDef.Style.SEER, "fate", UnitDef.Style.WARDEN, "guard",
            UnitDef.Style.JUGGERNAUT, "guard");

    /** Is a card any use to this hero: one of its modifiers (ofUse) or one of its rows (rowUse). The model's card_fits. */
    /** The keys of a card of flips alone (the model's FLIP_KEYS). */
    static final List<String> FLIP_KEYS = List.of("flips", "ALLY_FLIPS", "ALLY_FLIP_D4", "FOE_FLIP");

    static boolean fits(Rules k, Unit p, Cards.Card c, List<Skill> names) {
        // a card of flips alone is of no use to a hero whose price sets its flips to 0 (the Seer; the model's FLIP_KEYS)
        if (!c.mods().isEmpty() && p.trades && p.style != null) {
            boolean flipsAlone = true, setsFlips = false;
            for (Cards.CardMod m : c.mods()) flipsAlone &= FLIP_KEYS.contains(m.key());
            for (Mod m : p.def.trade(p.style).mods()) setsFlips |= m.key().equals("flips") && m.op() == Mod.Op.SET;
            if (flipsAlone && setsFlips) return false;
        }
        for (Cards.CardMod m : c.mods()) if (ofUse(p, m.key(), names)) return true;
        for (Cards.Row r : c.paints()) if (rowUse(k, p, r, names)) return true;
        return false;
    }

    /** The model's of_use: is a modifier on this key of any use to this hero, with these skills on its bar? */
    static boolean ofUse(Unit p, String key, List<Skill> names) {
        int at = key.indexOf('@');
        if (at >= 0) {
            String sel = key.substring(at + 1);
            if (sel.equals("all")) return true;
            int colon = sel.indexOf(':');
            String kind = colon < 0 ? sel : sel.substring(0, colon), val = colon < 0 ? "" : sel.substring(colon + 1);
            if (colon >= 0 && kind.equals("element")) {
                for (Skill s : names) if (s.element != null && s.element.name().toLowerCase(java.util.Locale.ROOT).equals(val)) return true;
                return false;
            }
            if (colon >= 0 && kind.equals("kind") && !val.isEmpty()) {
                for (Skill s : names) if (kindWord(s).equals(val)) return true;
                return false;
            }
            if (colon >= 0 && kind.equals("kw") && !val.isEmpty()) {
                for (Skill s : names) if (s.kw != null && s.kw.word.equals(val)) return true;
                return false;
            }
            if (colon >= 0 && kind.equals("target") && !val.isEmpty()) {
                for (Skill s : names) if (s.kind == Skill.Kind.ATTACK && targetWord(s).equals(val)) return true;
                return false;
            }
            for (Skill s : names) if (s.name.equals(sel)) return true;
            return false;
        }
        switch (key) {
            case "ECHO", "AFTERGLOW" -> {
                return p.reaction == UnitDef.Reaction.AFTERGLOW;
            }
            case "PAYBACK", "PAYBACK_HEAVY" -> {
                return p.reaction == UnitDef.Reaction.PAYBACK;
            }
            case "VIGIL", "VIGIL_AT", "VIGIL_MANA" -> {
                return p.reaction == UnitDef.Reaction.VIGIL;
            }
            case "STEP_IN", "STEP_SHIELD", "step_count" -> {
                return p.reaction == UnitDef.Reaction.STEP_IN;
            }
            case "POWER_USES" -> {
                return p.classPower != null;
            }
            case "GRIT", "GRIT_BELOW", "GRIT_FREE" -> {
                return p.classPower == UnitDef.Power.GRIT;
            }
            case "DRAW", "DRAW_BELOW" -> {
                return p.classPower == UnitDef.Power.DRAW_DEEP;
            }
            case "DAYBREAK", "DAWN_MEND" -> {
                return p.classPower == UnitDef.Power.DAYBREAK;
            }
            case "ONRUSH", "ONRUSH_SIDE" -> {
                return p.classPower == UnitDef.Power.ONRUSH;
            }
            case "FOLLOW_AT" -> {                   // (C6) the Ranger's reaction, and her rule (Chain of Kills)
                return p.reaction == UnitDef.Reaction.FOLLOW_SHOT;
            }
            case "KILL_FREE" -> {
                return Dice.shoots(p);
            }
            case "taunt" -> {
                for (Skill s : names) if (s.kind == Skill.Kind.TAUNT) return true;
                return false;
            }
            case "OVERHEAL_SHIELD", "heal" -> {
                for (Skill s : names) if (s.kind == Skill.Kind.HEAL || s.kind == Skill.Kind.REVIVE) return true;
                return false;
            }
            case "shield" -> {
                for (Skill s : names) if (s.kind == Skill.Kind.SHIELD || s.kind == Skill.Kind.BULWARK) return true;
                return false;
            }
            default -> {
                return true;                // mana, flips, less damage taken, a style's number
            }
        }
    }

    static String kindWord(Skill s) {
        return s.kind.name().toLowerCase(java.util.Locale.ROOT);
    }

    static String targetWord(Skill s) {
        return s.target.name().toLowerCase(java.util.Locale.ROOT);
    }

    /** The reach a row's "reach" names: melee counts as blade. */
    static String reachWord(Rules k, Unit u, Skill s) {
        return switch (Dice.reach(k, u, s)) {
            case SPELL -> "spell";
            case ARROW -> "arrow";
            case MELEE, THROWN -> "blade";
        };
    }

    private static boolean burns(Unit p, List<Skill> names) {
        for (Skill s : names) if (s.kw == Skill.Keyword.BURN) return true;
        return p.style == UnitDef.Style.FIRE;
    }

    private static boolean statusUse(Unit p, String st, List<Skill> names) {
        if (st.equals("burn")) return burns(p, names);
        if (st.equals("chill")) {
            for (Skill s : names) if (s.kw == Skill.Keyword.CHILL) return true;
            return p.style == UnitDef.Style.ICE;
        }
        for (Skill s : names) if (s.kw != null && s.kw.word.equals(st)) return true;
        return false;
    }

    /** The model's row_use: is a paint row of any use to this hero, with these skills on its bar? */
    static boolean rowUse(Rules k, Unit p, Cards.Row row, List<Skill> names) {
        List<Skill> attacks = new ArrayList<>();
        for (Skill s : names) if (s.kind == Skill.Kind.ATTACK) attacks.add(s);
        if (row.skill() != null) {
            boolean any = false;
            for (String n : row.skill()) for (Skill s : names) any |= s.name.equals(n);
            if (!any) return false;
        }
        if (row.reach() != null) {
            boolean any = false;
            for (Skill s : attacks) any |= reachWord(k, p, s).equals(row.reach());
            if (!any) return false;
        }
        if (row.element() != null) {
            boolean any = false;
            for (Skill s : attacks) any |= s.element != null && s.element.name().toLowerCase(java.util.Locale.ROOT).equals(row.element());
            if (!any) return false;
        }
        if (row.target() != null) {
            boolean any = false;
            for (Skill s : attacks) any |= targetWord(s).equals(row.target());
            if (!any) return false;
        }
        List<String> sts = new ArrayList<>();
        if (row.tgtStatus() != null) sts.addAll(row.tgtStatus());
        if (row.attStatus() != null) sts.addAll(row.attStatus());
        for (String st : sts) if (!statusUse(p, st, names)) return false;
        if ((Boolean.TRUE.equals(row.afterglow()) || row.has("afterglow")) && p.reaction != UnitDef.Reaction.AFTERGLOW) return false;
        if (row.covered() && p.reaction != UnitDef.Reaction.STEP_IN) return false;
        if (row.follow() && p.reaction != UnitDef.Reaction.FOLLOW_SHOT) return false;     // (C6) the Ranger's: her reaction,
        if (row.tgtQuarry()) {                                                               // her Quarry, her die
            boolean mark = false;
            for (Skill s : names) mark |= s.kind == Skill.Kind.MARK;
            if (!mark) return false;
        }
        if (row.has("edge") && !Dice.shoots(p)) return false;
        if (row.has("tick") && !burns(p, names)) return false;
        return true;
    }

    // ================================================================================= evolutions

    /** An evolution taken: the hero's seat and the evolution's id. */
    public record Evolved(int seat, String evo) { }

    /**
     * After a mini-boss or a boss is won (the model's evolve()): for each hero in seat order, each evolution of its class
     * in the file's order that it may take (it carries the base skill, holds the needed cards at those ranks, its deed
     * count is reached), while it holds fewer than EVO_MAX. Every one offered is taken. No draw.
     */
    public List<Evolved> evolve(Rules k, Cards pool, List<Unit> party) {
        List<Evolved> out = new ArrayList<>();
        for (int seat = 0; seat < party.size(); seat++) {
            Unit p = party.get(seat);
            if (!p.hero) continue;
            List<String> held = evos.computeIfAbsent(seat, s -> new ArrayList<>());
            Map<String, Integer> got = cards.getOrDefault(seat, new LinkedHashMap<>()), done = deeds.getOrDefault(seat, Map.of());
            for (Cards.Evo e : pool.evos.values()) {
                if (!e.cls().equals(p.name) || held.contains(e.id()) || held.size() >= k.EVO_MAX) continue;
                boolean carries = false;
                for (Skill s : p.kit) carries |= s.name.equals(e.base());
                if (!carries) continue;
                boolean needs = true;
                for (Map.Entry<String, Integer> n : e.needs().entrySet()) needs &= got.getOrDefault(n.getKey(), 0) >= n.getValue();
                if (!needs) continue;
                if (e.deedCount() != null && done.getOrDefault(e.deedCount(), 0) < e.deedAt()) continue;
                held.add(e.id());
                out.add(new Evolved(seat, e.id()));
            }
        }
        return out;
    }

    /** A won fight's deed counters added by seat. */
    public void count(Map<Integer, Map<String, Integer>> got) {
        for (Map.Entry<Integer, Map<String, Integer>> e : got.entrySet()) {
            Map<String, Integer> mine = deeds.computeIfAbsent(e.getKey(), s -> new LinkedHashMap<>());
            for (Map.Entry<String, Integer> d : e.getValue().entrySet()) mine.merge(d.getKey(), d.getValue(), Integer::sum);
        }
    }

    // ================================================================================= a saved run

    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        JsonObject c = new JsonObject();
        for (Map.Entry<Integer, LinkedHashMap<String, Integer>> e : cards.entrySet()) {
            if (e.getValue().isEmpty()) continue;      // a seat looked at and holding none is written as none
            JsonArray a = new JsonArray();             // a list, so the order taken holds
            for (Map.Entry<String, Integer> x : e.getValue().entrySet()) {
                JsonObject one = new JsonObject();
                one.addProperty("id", x.getKey());
                one.addProperty("rank", x.getValue());
                a.add(one);
            }
            c.add(Integer.toString(e.getKey()), a);
        }
        o.add("cards", c);
        JsonObject w = new JsonObject();
        for (Map.Entry<Integer, Integer> e : knotWait.entrySet()) w.addProperty(Integer.toString(e.getKey()), e.getValue());
        o.add("knotWait", w);
        JsonObject v = new JsonObject();
        for (Map.Entry<Integer, List<String>> e : evos.entrySet()) {
            JsonArray a = new JsonArray();
            for (String x : e.getValue()) a.add(x);
            v.add(Integer.toString(e.getKey()), a);
        }
        o.add("evos", v);
        JsonObject d = new JsonObject();
        for (Map.Entry<Integer, Map<String, Integer>> e : deeds.entrySet()) {
            JsonObject x = new JsonObject();
            for (Map.Entry<String, Integer> y : e.getValue().entrySet()) x.addProperty(y.getKey(), y.getValue());
            d.add(Integer.toString(e.getKey()), x);
        }
        o.add("deeds", d);
        return o;
    }

    /** A saved run's cards; a card or an evolution the game no longer has is dropped with a note. */
    public static CardRun fromJson(JsonObject o, Cards pool, List<String> notes) {
        CardRun r = new CardRun();
        if (o == null) return r;
        if (Json.has(o, "cards")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("cards").entrySet()) {
            LinkedHashMap<String, Integer> got = r.held(Integer.parseInt(e.getKey()));
            for (JsonElement x : e.getValue().getAsJsonArray()) {
                String id = Json.str(x.getAsJsonObject(), "id", null);
                if (!pool.cards.containsKey(id)) {
                    notes.add("the card \"" + id + "\" is no longer in the game: dropped");
                    continue;
                }
                got.put(id, Math.min(pool.card(id).cap(), Json.whole(x.getAsJsonObject(), "rank", 1)));
            }
        }
        if (Json.has(o, "knotWait")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("knotWait").entrySet()) {
            r.knotWait.put(Integer.parseInt(e.getKey()), e.getValue().getAsInt());
        }
        if (Json.has(o, "evos")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("evos").entrySet()) {
            List<String> l = r.evos.computeIfAbsent(Integer.parseInt(e.getKey()), s -> new ArrayList<>());
            for (JsonElement x : e.getValue().getAsJsonArray()) {
                if (pool.evos.containsKey(x.getAsString())) l.add(x.getAsString());
                else notes.add("the evolution \"" + x.getAsString() + "\" is no longer in the game: dropped");
            }
        }
        if (Json.has(o, "deeds")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("deeds").entrySet()) {
            Map<String, Integer> m = r.deeds.computeIfAbsent(Integer.parseInt(e.getKey()), s -> new LinkedHashMap<>());
            for (Map.Entry<String, JsonElement> y : e.getValue().getAsJsonObject().entrySet()) m.put(y.getKey(), y.getValue().getAsInt());
        }
        return r;
    }
}
