package dev.fragment.rpg.rules;

/** One stage of a run: where it sits in its act, what is fought there and at which level. */
public final class Stage {
    public enum Kind {
        NORMAL, MINI, BOSS;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    /** 1 to the run's last stage. */
    public final int stage;
    public final int act;
    /** The place within the act, from 1. */
    public final int pos;
    public final Kind kind;
    /** The party's level here, and the enemies'. */
    public final int level;

    Stage(int stage, int act, int pos, Kind kind, int level) {
        this.stage = stage;
        this.act = act;
        this.pos = pos;
        this.kind = kind;
        this.level = level;
    }
}
