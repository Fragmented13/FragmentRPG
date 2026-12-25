package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;

import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

/**
 * What a screen of ours shows, kept so that only what changes goes out: whoever draws says every tick how it is to be, and nothing is sent twice. Only the
 * properties the client has been seen to take from the code (tech notes, check 11). One of the doors where units of ours become the client's ({@link Zoom}).
 */
final class Sent {
    private final double zoom;

    Sent() {
        this(Zoom.ALL);
    }

    /** zoom: of what this one draws. */
    Sent(double zoom) {
        this.zoom = zoom;
    }

    private UICommandBuilder cmd = new UICommandBuilder();
    private final Map<String, Object> was = new HashMap<>();

    /** As the markup has it from the start: an element that is not shown. */
    void hidden(String... ids) {
        for (String id : ids) was.put(id + ".Visible", false);
    }

    private boolean fresh(String selector, Object v) {
        return !v.equals(was.put(selector, v));
    }

    void show(String id, boolean on) {
        if (fresh(id + ".Visible", on)) cmd.set(id + ".Visible", on);
    }

    boolean shown(String id) {
        return !Boolean.FALSE.equals(was.get(id + ".Visible"));
    }

    void text(String id, String s) {
        if (fresh(id + ".Text", s)) cmd.set(id + ".Text", s);
    }

    /** path: from Common/UI/Custom. */
    void tex(String id, String path) {
        if (fresh(id + ".Background", path)) cmd.set(id + ".Background", path);
    }

    void colour(String id, String c) {
        if (fresh(id + ".Style.TextColor", c)) cmd.set(id + ".Style.TextColor", c);
    }

    /** left, top: null where the markup names none (it stands in the middle). */
    void place(String id, Integer left, Integer top, double w, double h) {
        at(id, left == null ? null : out(left), top == null ? null : out(top), out(w), out(h));
    }

    /** The same where no unit of ours is whole (a hair line's room). */
    void place(String id, double left, double top, double w, double h) {
        at(id, out(left), out(top), out(w), out(h));
    }

    private int out(double v) {
        return Zoom.out(v, zoom);
    }

    private void at(String id, Integer left, Integer top, int w, int h) {
        if (!fresh(id + ".Anchor", Arrays.asList(left, top, w, h))) return;
        Anchor a = size(w, h);
        if (left != null) a.setLeft(Value.of(left));
        if (top != null) a.setTop(Value.of(top));
        cmd.setObject(id + ".Anchor", a);
    }

    private static Anchor size(int w, int h) {
        Anchor a = new Anchor();
        a.setWidth(Value.of(w));
        a.setHeight(Value.of(h));
        return a;
    }

    /** What has changed since the last time, or null for nothing. */
    UICommandBuilder taken() {
        if (cmd.getCommands().length == 0) return null;
        UICommandBuilder b = cmd;
        cmd = new UICommandBuilder();
        return b;
    }
}
