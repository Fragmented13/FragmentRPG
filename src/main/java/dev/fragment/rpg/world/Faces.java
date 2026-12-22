package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.UnitDef;

/**
 * Whose face stands for a unit: one of the band's people by their own portrait (Face_Quince), a hero with no person (the
 * player's own, a class with nobody) by the class's mark, a creature by our painting of its head (Face_Zombie), else by the
 * game's own picture of it, which every client has (look.json kit.portraits), else by a plain mark. The kit has each painting
 * at two sizes and round in a ring; BattleHud.face takes the small one where the place is small.
 */
final class Faces {
    private Faces() { }

    static BattleHud.Face of(Look look, Kit kit, BattleUnit u) {
        String p = painted(look, kit, u);
        if (p != null) return BattleHud.Face.piece(p);
        String role = u.look == null ? null : u.look.role();
        if (look.portraits() && role != null) return BattleHud.Face.asset("Icons/ModelsGenerated/" + role + ".png", look.head(role));
        return BattleHud.Face.piece(mark(look, kit, u));
    }

    /** A unit as one of the kit's own textures, where a small picture of it is wanted and the game's own cannot stand. */
    static String mark(Look look, Kit kit, BattleUnit u) {
        String p = painted(look, kit, u);
        if (p != null) return p;
        String m = look.mark(u.unit.name);
        return kit.has(m) ? m : "Mark_Skull";
    }

    /** One of us small and round, in a ring: whom a shown move is meant for. */
    static String round(Look look, Kit kit, BattleUnit u) {
        String m = mark(look, kit, u), r = m.startsWith("Face_") ? "FaceR_" + m.substring(5) : m;
        return kit.has(r) ? r : BattleHud.small(kit, m);
    }

    /** Our own painting of a unit, or null. */
    private static String painted(Look look, Kit kit, BattleUnit u) {
        if (u.unit.def.seat == UnitDef.Seat.HERO) {
            String own = u.person == null ? null : "Face_" + Kit.key(u.person.name());
            return own != null && kit.has(own) ? own : cls(look, kit, u.unit.def.name);
        }
        String f = "Face_" + Kit.key(u.unit.name);
        return kit.has(f) ? f : null;
    }

    /** A class's mark. */
    static String cls(Look look, Kit kit, String name) {
        String f = look.classFace(name);
        return f != null && kit.has(f) ? f : "Face_Mage";
    }
}
