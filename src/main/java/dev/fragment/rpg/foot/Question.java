package dev.fragment.rpg.foot;

import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Road;

import java.util.List;

/** One question of a journey on the bar: its cells and what each does. A closed cell says why in its card's last line. */
public final class Question implements Asks {
    public record Option(Road.Choice cell, Runnable take) { }

    private final String where, ask, carried;
    private final List<Option> options;

    Question(String where, String ask, String carried, List<Option> options) {
        this.where = where;
        this.ask = ask;
        this.carried = carried;
        this.options = List.copyOf(options);
    }

    @Override
    public List<Road.Choice> choices() {
        return options.stream().map(Option::cell).toList();
    }

    @Override
    public String where() {
        return where;
    }

    @Override
    public String ask() {
        return ask;
    }

    @Override
    public String carried() {
        return carried;
    }

    @Override
    public String pick(int i) {
        if (i < 0 || i >= options.size()) return "Nothing to choose there";
        Option o = options.get(i);
        if (!o.cell().open()) return o.cell().todo();
        o.take().run();
        return null;
    }
}
