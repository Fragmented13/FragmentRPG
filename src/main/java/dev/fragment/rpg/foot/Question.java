package dev.fragment.rpg.foot;

import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Road;

import java.util.List;
import java.util.function.UnaryOperator;

/** One question of a journey: its choices and what each does, on the bar's cells or as the rows of a page. A closed one says why. */
public final class Question implements Asks {
    /** cell: the choice on the bar; row: the same choice in a page; take: what it does. */
    public record Option(Road.Choice cell, Page.Row row, Runnable take) { }

    private final String where, ask, carried;
    private final List<Option> options;
    private final Page.Rows page;

    /** where, ask, carried: the bar's three lines. from: small over the page's title; say: what is said, in sentences; asked: what is asked under it (null: nothing); purse: what the band carries. */
    Question(String where, String ask, String carried, List<Option> options, String from, List<String> say, String asked, Page.Purse purse, String doing) {
        this.where = where;
        this.ask = ask;
        this.carried = carried;
        this.options = List.copyOf(options);
        this.page = new Page.Rows(from, where, List.copyOf(say), asked, this.options.stream().map(Option::row).toList(), purse, doing);
    }

    private Question(Question of, Page.Rows page) {
        where = of.where;
        ask = of.ask;
        carried = of.carried;
        options = of.options;
        this.page = page;
    }

    /** The same question, every text of its page read another way (the band's names in the place of their classes). */
    Question said(UnaryOperator<String> how) {
        List<Page.Row> rows = new java.util.ArrayList<>();
        for (Page.Row r : page.rows()) rows.add(new Page.Row(r.picture(), r.seat(), r.name(), how.apply(r.say()), r.price(), r.word(), r.by(), r.open(), how.apply(r.why())));
        return new Question(this, new Page.Rows(page.from(), page.title(), page.say().stream().map(how).toList(), how.apply(page.ask()), rows, page.purse(), page.doing()));
    }

    @Override
    public Page.Rows page() {
        return page;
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
