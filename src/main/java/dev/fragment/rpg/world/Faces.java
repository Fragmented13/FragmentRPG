package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.UnitDef;

/**
 * Whose face stands for a unit: one of the band's people by their own portrait (Face_Quince), a hero with no person (the
 * player's own, a class with nobody) by the class's mark, a creature by our painting of its head (Face_Zombie;
 * design/render/creatures5.py), else by the game's own picture of it, which every client has (look.json kit.portraits),
 * else by a plain mark. The kit has each painting at two sizes and round in a ring; BattleHud.face takes the small one
 * where the place is small. Everything that shows a creature asks here.
 */
final class Faces {
    private Faces() { }

    static BattleHud.Face of(Look look, Kit kit, BattleUnit u) {
        String p = painted(look, kit, u);
        return p != null ? BattleHud.Face.piece(p) : creature(look, kit, u.unit.name, u.look == null ? null : u.look.role());
    }

    /** A creature's face by the rules' name for it and the role of its body: ours, the game's own picture of it, a plain mark. */
    static BattleHud.Face creature(Look look, Kit kit, String name, String role) {
        String p = painted(kit, name);
        if (p != null) return BattleHud.Face.piece(p);
        if (look.portraits() && role != null) return BattleHud.Face.asset("Icons/ModelsGenerated/" + role + ".png", look.head(role));
        return BattleHud.Face.piece(plain(look, kit, name));
    }

    /** A unit as one of the kit's own textures, where a small picture of it is wanted and the game's own cannot stand. */
    static String mark(Look look, Kit kit, BattleUnit u) {
        String p = painted(look, kit, u);
        return p != null ? p : plain(look, kit, u.unit.name);
    }

    /** The plain mark of a creature's kind. */
    private static String plain(Look look, Kit kit, String name) {
        String m = look.mark(name);
        return kit.has(m) ? m : "Mark_Skull";
    }

    /** One of us small and round, in a ring: whom a shown move is meant for. */
    static String round(Look look, Kit kit, BattleUnit u) {
        String m = mark(look, kit, u), r = m.startsWith("Face_") ? "FaceR_" + m.substring(5) : m;
        return kit.has(r) ? r : BattleHud.small(kit, m);
    }

    /** Whoever has the turn, cut round for the ring at the bar; a friend with no such picture by the small round one. */
    static String medal(Look look, Kit kit, BattleUnit u) {
        String m = mark(look, kit, u), r = m.startsWith("Face_") ? "FaceM_" + m.substring(5) : m;
        return kit.has(r) ? r : round(look, kit, u);
    }

    /** Our own painting of a unit, or null. */
    private static String painted(Look look, Kit kit, BattleUnit u) {
        if (u.unit.def.seat == UnitDef.Seat.HERO) {
            String own = u.person == null ? null : "Face_" + Kit.key(u.person.name());
            return own != null && kit.has(own) ? own : cls(look, kit, u.unit.def.name);
        }
        return painted(kit, u.unit.name);
    }

    /** Our own painting of a creature's head by the rules' name for it, or null. */
    private static String painted(Kit kit, String name) {
        String f = "Face_" + Kit.key(name);
        return kit.has(f) ? f : null;
    }

    /** A class's mark. */
    static String cls(Look look, Kit kit, String name) {
        String f = look.classFace(name);
        return f != null && kit.has(f) ? f : "Face_Mage";
    }
}
