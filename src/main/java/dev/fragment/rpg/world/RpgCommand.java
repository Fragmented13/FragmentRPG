package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.command.system.CommandContext;
import com.hypixel.hytale.server.core.command.system.arguments.system.RequiredArg;
import com.hypixel.hytale.server.core.command.system.arguments.types.ArgTypes;
import com.hypixel.hytale.server.core.command.system.basecommands.AbstractCommandCollection;
import com.hypixel.hytale.server.core.command.system.basecommands.AbstractPlayerCommand;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.ArrayList;
import java.util.List;

/**
 * /rpg: fight [seed], run [coop] [seed] (a whole run, step 4), stop [hit], check 1..11, 14, 16..23 and 25, stage (a formation without a fight; set, save), look (a stand-in by
 * name), speed 1|1.5|2, calm on|off, quiet. Each "[word]" is a usage
 * variant with a positional word: Hytale's optional arguments are "--name=value", which nobody types (the fishing
 * plugin's finding). What a player needs to play is open to everyone (fight, run, walk, stop, speed, calm, quiet; speed and
 * calm are the player's own). The testers' tools and what changes the server for everyone (win, skip, check, stage,
 * look) need {@link #ADMIN}, which an operator holds (the game's default group hytale:Admin, which "op" names, holds
 * "*") and which is granted to the group hytale:WorldEditor (creative), as the fishing plugin's admin commands are
 * (the review of Dec 16, F5).
 */
final class RpgCommand extends AbstractCommandCollection {
    /** The permission of the testers' tools (0.8.1: AbstractCommand.requirePermission). */
    static final String ADMIN = "fragment.rpg.admin";
    /** The group the fishing plugin gives its admin commands to, known to work in Angel's game (0.8.1). */
    static final String ADMIN_GROUP = "hytale:WorldEditor";

    RpgCommand(RpgPlugin plugin) {
        super("rpg", "FragmentRPG: a turn-based fight, and the engine checks");
        addSubCommand(new Simple("fight", "Start a fight in front of you: a mage (you) and a bear against three; coop: four heroes against four; an elite's word (armoured, swift, regenerating, vengeful, splitting) makes one enemy an elite; brute or chieftain: a run's boss whose wound-up blow shows from the first round", (ctx, store, ref, player, world, w) -> {
            long seed = System.nanoTime() & 0xffffffffL;
            boolean coop = false;
            dev.fragment.rpg.rules.Unit.Affix elite = null;
            String against = null;
            for (String word : w) {
                if (word.equalsIgnoreCase("brute") || word.equalsIgnoreCase("chieftain")) {       // a boss whose blow is wound up from the first round
                    against = word.equalsIgnoreCase("brute") ? dev.fragment.rpg.rules.Unit.BRUTE : dev.fragment.rpg.rules.Unit.CHIEFTAIN;
                    continue;
                }
                if (word.equalsIgnoreCase("coop")) {
                    coop = true;
                    continue;
                }
                dev.fragment.rpg.rules.Unit.Affix a = Battle.affix(word);
                if (a != null) {
                    elite = a;
                    continue;
                }
                try {
                    seed = Long.parseLong(word);
                } catch (NumberFormatException e) {
                    ctx.sendMessage(Message.raw("/rpg fight [coop | brute | chieftain] [armoured | swift | regenerating | vengeful | splitting] [seed]: a seed is a whole number.").color("#ff8a7a"));
                    return;
                }
            }
            if (Checks.running(player.getUuid())) {
                ctx.sendMessage(Message.raw("A check is running: /rpg stop ends it first.").color("#ff8a7a"));
                return;
            }
            // no line in the chat when it starts (fault 6): the card tells the keys, and the seed is in the log
            String why = against != null ? Battle.start(plugin, store, ref, player, world, seed, against) : Battle.start(plugin, store, ref, player, world, seed, coop, elite);
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "coop", "elite", "seed"));
        addSubCommand(new Simple("run", "A whole run in front of you: doors, fights, rests and potions to the last boss; you the Mage with a bear, a wolf and an owl, or coop: four heroes. A run is saved at every question: /rpg run goes on with it, /rpg run new starts another", (ctx, store, ref, player, world, w) -> {
            long seed = System.nanoTime() & 0xffffffffL;
            boolean coop = false, fresh = false, more = false, again = w.length == 0;
            for (String word : w) {
                if (word.equalsIgnoreCase("coop")) {
                    coop = true;
                    more = true;
                } else if (word.equalsIgnoreCase("new")) {
                    fresh = true;
                } else if (word.equalsIgnoreCase("continue")) {
                    again = true;
                } else {
                    try {
                        seed = Long.parseLong(word);
                        more = true;
                    } catch (NumberFormatException e) {
                        ctx.sendMessage(Message.raw("/rpg run [continue | new] [coop] [seed]: a seed is a whole number.").color("#ff8a7a"));
                        return;
                    }
                }
            }
            if (Checks.running(player.getUuid())) {
                ctx.sendMessage(Message.raw("A check is running: /rpg stop ends it first.").color("#ff8a7a"));
                return;
            }
            int saved = RunSaves.stage(player.getUuid());
            if (again && !fresh && saved > 0) {
                RunSaves.Saved s = RunSaves.read(plugin, player.getUuid());
                if (s == null) {
                    ctx.sendMessage(Message.raw("The saved run could not be read (the server's log says why): /rpg run new starts another.").color("#ff8a7a"));
                    return;
                }
                String why = Battle.continueRun(plugin, store, ref, player, world, s);
                if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
                else ctx.sendMessage(Message.raw("The run goes on at stage " + saved + ". /rpg run new starts another.").color("#ffcf7a"));
                return;
            }
            if (again && !fresh && !more && w.length > 0) {
                ctx.sendMessage(Message.raw("No run is saved: /rpg run starts one.").color("#ff8a7a"));
                return;
            }
            if (saved > 0 && !fresh) {
                ctx.sendMessage(Message.raw("A run is saved at stage " + saved + ": /rpg run goes on with it, /rpg run new " + String.join(" ", w) + " starts another in its place.").color("#ff8a7a"));
                return;
            }
            String why = Battle.startRun(plugin, store, ref, player, world, seed, coop);
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "how", "coop", "seed"));
        addSubCommand(new Simple("voice", "What the band and the road's keeper say: /rpg voice all, bosses or off; again: you are new to the road, and at the next gate they are strangers", (ctx, store, ref, player, world, w) ->
                ctx.sendMessage(Message.raw(Voices.command(player, w)).color("#ffcf7a")), "what"));
        addSubCommand(Simple.admin("win", "A tester's tool: the fight you are in is won at once (in a run, the road goes on)", (ctx, store, ref, player, world, w) -> {
            Battle b = Battles.get(player.getUuid());
            if (b == null) {
                ctx.sendMessage(Message.raw("You are not in a fight.").color("#ff8a7a"));
                return;
            }
            String why = b.winNow();
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }));
        addSubCommand(Simple.admin("skip", "A tester's tool: on a run's road, every stage before this one is won at once by the rules (no creature stands), stopping where a hero has a skill to let go", (ctx, store, ref, player, world, w) -> {
            Battle b = Battles.get(player.getUuid());
            if (b == null) {
                ctx.sendMessage(Message.raw("You are not in a run.").color("#ff8a7a"));
                return;
            }
            int to;
            try {
                to = w.length > 0 ? Integer.parseInt(w[0]) : 0;
            } catch (NumberFormatException e) {
                to = 0;
            }
            if (to < 1) {
                ctx.sendMessage(Message.raw("/rpg skip <stage>: the stage to stop at, 2 to 27.").color("#ff8a7a"));
                return;
            }
            String why = b.skipTo(to, System.currentTimeMillis());
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "stage"));
        addSubCommand(new Simple("stop", "End the fight or the check you are in, and put everything back (stop hit: a quarter second after the fight's next hit)", (ctx, store, ref, player, world, w) -> {
            OnFoot walks = Journeys.get(player.getUuid());
            if (walks != null && w.length == 0) {
                walks.stop(store, "The journey is saved: /rpg journey goes on with it.");
                return;
            }
            Battle b = Battles.get(player.getUuid());
            if (w.length > 0 && w[0].equalsIgnoreCase("hit")) {
                // a stop in the middle of a hit, for sure: the fight stops itself once its next hit's picture stands
                if (b == null) {
                    ctx.sendMessage(Message.raw("You are not in a fight: /rpg stop hit waits for a fight's next hit.").color("#ff8a7a"));
                    return;
                }
                b.stopOnHit = true;
                ctx.sendMessage(Message.raw("The fight will stop a quarter of a second after its next hit lands.").color("#9fc4ff"));
                return;
            }
            if (b != null) {
                int saved = b.road != null ? RunSaves.stage(player.getUuid()) : 0;
                b.stop(store, b.road == null ? "The fight is stopped."
                        : saved > 0 ? "The run is stopped. It is saved at stage " + saved + ": /rpg run goes on with it." : "The run is stopped.");
            }
            if (b == null && w.length == 0 && Journeys.stays(player.getUuid())) {
                ctx.sendMessage(Message.raw("All right, you stay here.").color("#9fe39a"));
                return;
            }
            boolean check = Checks.running(player.getUuid());
            Checks.stop(player.getUuid());
            if (b == null && !check) ctx.sendMessage(Message.raw("You are not in a fight or a check.").color("#9fc4ff"));
        }, "when"));
        addSubCommand(Simple.admin("check", "Run engine check 1 to 11, 14, 16 to 27 (each logs lines starting [FragmentRPG check N])", (ctx, store, ref, player, world, w) -> {
            if (w.length == 0) {
                ctx.sendMessage(Message.raw("/rpg check <1-11, 14, 16-27>: " + Checks.list()).color("#9fc4ff"));
                return;
            }
            if (w[0].equalsIgnoreCase("forms")) {       // every evolution through a whole fight, with nobody looking (off the world's thread)
                String of = String.join(" ", java.util.Arrays.copyOfRange(w, 1, w.length));
                plugin.getTaskRegistry().schedule(() -> {
                    int bad = FormsCheck.run(s -> plugin.info("%s", s), of);
                    player.sendMessage(Message.raw(bad == 0 ? "Every evolution played through a whole fight. A line each is in the server log." : bad + " evolutions failed: the server log says which and why.").color(bad == 0 ? "#9fe39a" : "#ff8a7a"));
                }, 0, java.util.concurrent.TimeUnit.MILLISECONDS);
                ctx.sendMessage(Message.raw("The evolutions are being played, a line each in the server log.").color("#9fc4ff"));
                return;
            }
            int n;
            try {
                n = Integer.parseInt(w[0]);
            } catch (NumberFormatException e) {
                ctx.sendMessage(Message.raw("The checks are numbered 1 to 11, 14, 16 to 27; /rpg check forms plays every evolution.").color("#ff8a7a"));
                return;
            }
            if (n == 25) {                  // the moments round a fight, on a fight's own stage (moments.json)
                List<String> words = new java.util.ArrayList<>(List.of(w).subList(1, w.length));
                dev.fragment.rpg.stage.Moments all = dev.fragment.rpg.stage.Moments.defaults();
                String named = all.boss(words), boss = named != null ? named : dev.fragment.rpg.rules.Unit.BRUTE;
                List<String> own = List.of(boss.toLowerCase(java.util.Locale.ROOT).split(" "));
                words.removeIf(x -> own.contains(x.toLowerCase(java.util.Locale.ROOT)));
                String said = Battle.moments(plugin, store, ref, player, world, boss, words.isEmpty() ? all.momentsOf(boss) : words);
                if (said != null) ctx.sendMessage(Message.raw(said).color("#ff8a7a"));
                return;
            }
            if (n == 26) {                  // the evolutions on film, each in a short take on bodies that stand there for it (takes.json)
                List<dev.fragment.rpg.stage.Takes.Take> which = dev.fragment.rpg.stage.Takes.load().find(String.join(" ", java.util.Arrays.copyOfRange(w, 1, w.length)));
                String said = which.isEmpty() ? "Say what to show: an evolution (/rpg check 26 Fire Hawk), a spell (Fireball), a class (Mage) or all." : Battle.film(plugin, store, ref, player, world, which);
                ctx.sendMessage(Message.raw(said != null ? said : which.size() + (which.size() == 1 ? " evolution, " : " evolutions, ") + Math.max(1, which.stream().mapToInt(t -> t.ms() + 2700).sum() / 1000)
                        + " seconds. /rpg stop ends it.").color(said != null ? "#ff8a7a" : "#9fe39a"));
                return;
            }
            if (n == 21 && w.length > 1 && w[1].equalsIgnoreCase("foes")) {      // the tricks of the lands' creatures on film, a land's, one creature's, or all (foe_takes.json)
                String of = String.join(" ", java.util.Arrays.copyOfRange(w, 2, w.length));
                List<dev.fragment.rpg.stage.Takes.Take> which = dev.fragment.rpg.stage.Takes.load(dev.fragment.rpg.stage.Takes.FOES).find(of.isBlank() ? "all" : of);
                String said = which.isEmpty() ? "Say which: a land (/rpg check 21 foes 1), a creature (/rpg check 21 foes Spider), or nothing for all of them." : Battle.film(plugin, store, ref, player, world, which);
                ctx.sendMessage(Message.raw(said != null ? said : which.size() + (which.size() == 1 ? " trick, " : " tricks, ") + Math.max(1, which.stream().mapToInt(t -> t.ms() + 4200).sum() / 1000)
                        + " seconds. /rpg stop ends it.").color(said != null ? "#ff8a7a" : "#9fe39a"));
                return;
            }
            // a check's own words: the first, and whatever follows it as one string (check 17 takes up to three)
            String why = Checks.start(n, store, ref, player, world, w.length > 1 ? w[1] : null,
                    w.length > 2 ? String.join(" ", java.util.Arrays.copyOfRange(w, 2, w.length)) : null);
            ctx.sendMessage(why != null ? Message.raw(why).color("#ff8a7a")
                    : Message.raw("Check " + n + " is running; its lines go to the server log. /rpg stop ends it.").color("#9fe39a"));
        }, "n", "what", "more", "last", "w5", "w6", "w7", "w8", "w9", "w10", "w11"));     // check 21: a role and up to nine clips
        addSubCommand(Simple.admin("stage", "Stand a formation without a fight: /rpg stage [test|solo|coop|boss|wolves|duel], or a party and enemies; echelon, line or columns [formation]; set <key> <number>; save", (ctx, store, ref, player, world, w) -> {
            Look look = plugin.look();
            if (w.length > 0 && w[0].equalsIgnoreCase("save")) {
                plugin.info("stage.json as it stands:%n%s", look.stageJson());
                ctx.sendMessage(Message.raw("stage.json as it stands is in the server log.").color("#9fc4ff"));
                return;
            }
            String[] show = w;
            // a trial (Dec 11): the two ranks as today's echelon, as one line in two groups, or as two columns
            int way = w.length == 0 ? -1 : w[0].equalsIgnoreCase("echelon") ? 0 : w[0].equalsIgnoreCase("line") ? 1 : w[0].equalsIgnoreCase("columns") ? 2 : -1;
            if (way >= 0) {
                String why = look.set("seats.ranks", way);
                if (why != null) {
                    ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
                    return;
                }
                ctx.sendMessage(Message.raw("The two ranks stand as " + (way == 2 ? "two columns" : way == 1 ? "one line in two groups" : "the echelon")
                        + " on the stage until the server stops. A fight still stands in the echelon.").color("#9fe39a"));
                show = w.length > 1 ? java.util.Arrays.copyOfRange(w, 1, w.length) : Checks.lastStage(player.getUuid());
                if (show == null) show = new String[]{"solo"};
            }
            if (w.length > 0 && w[0].equalsIgnoreCase("set")) {
                if (w.length < 3 || Double.isNaN(number(w[2]))) {
                    ctx.sendMessage(Message.raw("/rpg stage set <key> <number>, as: /rpg stage set camera.fov 50, or light.hour 17.5 (0: the world's own).").color("#ff8a7a"));
                    return;
                }
                String why = look.set(w[1], number(w[2]));
                if (why != null) {
                    ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
                    return;
                }
                ctx.sendMessage(Message.raw("stage.json " + w[1] + " is " + w[2] + " until the server stops (/rpg stage save prints the file).").color("#9fe39a"));
                show = Checks.lastStage(player.getUuid());
                if (show == null || !Checks.running(player.getUuid())) return;       // no stage is standing: nothing to stand again
            }
            if (Battles.get(player.getUuid()) != null) {
                ctx.sendMessage(Message.raw("Stop the fight first (/rpg stop).").color("#ff8a7a"));
                return;
            }
            Checks.stopNow(player.getUuid());
            String why = Checks.start(Checks.STAGE, store, ref, player, world, show.length > 0 ? show[0] : null, show.length > 1 ? show[1] : null);
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "what", "key", "value"));
        addSubCommand(Simple.admin("look", "Try another of the game's effects or models for a stand-in: /rpg look <key> <name>, as flight.ice Ice_Ball", (ctx, store, ref, player, world, w) -> {
            if (w.length < 2) {
                ctx.sendMessage(Message.raw("/rpg look <key> <name>: a key of look.json, as flight.ice, effects.land.ice or effects.gather.fire. It holds until the server stops.").color("#9fc4ff"));
                return;
            }
            String why = plugin.look().name(w[0], w[1]);
            plugin.info("look.json %s set to %s by %s%s", w[0], w[1], player.getUsername(), why == null ? "" : " (refused: " + why + ")");
            ctx.sendMessage(why != null ? Message.raw(why).color("#ff8a7a") : Message.raw("look.json " + w[0] + " is " + w[1] + " until the server stops.").color("#9fe39a"));
        }, "key", "value"));
        addSubCommand(new Simple("walk", "Walk a land: /rpg walk [woods | steppe | stones | oaks] [seed] makes it and takes you to its gate, /rpg walk back brings you home", (ctx, store, ref, player, world, w) -> {
            String why = Walk.go(store, ref, player, world, w);
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "land", "seed"));
        addSubCommand(new Simple("home", "Go home, to the island between two journeys: /rpg home takes you there, /rpg home back brings you where you were", (ctx, store, ref, player, world, w) -> {
            String why = Homes.go(plugin, store, ref, player, world, w, player.hasPermission(ADMIN));
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "what", "which", "how"));
        addSubCommand(new Simple("journey", "A whole run on foot with your band: /rpg journey goes on with the saved one or begins, new begins another, back goes home; for testers jump <land> <day> <stop>, night <land> <day> and here (a few steps before what waits)", (ctx, store, ref, player, world, w) -> {
            String why = Journeys.go(plugin, store, ref, player, world, w);
            if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
        }, "what", "land", "day", "stop", "seed"));
        addSubCommand(new Simple("map", "The map of the journey you are on: what lies behind, where you are, how far the land goes (key 2 on the road does the same)", (ctx, store, ref, player, world, w) -> {
            OnFoot o = Journeys.get(player.getUuid());
            if (o == null) ctx.sendMessage(Message.raw("The map is of a journey: /rpg journey begins one."));
            else o.world.execute(() -> o.hands(o::map));
        }));
        addSubCommand(new Simple("speed", "How fast fights play: 1, 1.5 or 2 (hits never get shorter)", (ctx, store, ref, player, world, w) -> {
            double s = w.length == 0 ? 1 : parse(w[0]);
            if (s != 1 && s != 1.5 && s != 2) {
                ctx.sendMessage(Message.raw("Speed is 1, 1.5 or 2.").color("#ff8a7a"));
                return;
            }
            plugin.speed(player.getUuid(), s);
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.options.speed = s;
            ctx.sendMessage(Message.raw("Fights play at speed " + s + ".").color("#9fc4ff"));
        }, "speed"));
        addSubCommand(new Simple("calm", "Reduced motion: no camera jolts and no tints (on or off)", (ctx, store, ref, player, world, w) -> {
            boolean on = w.length == 0 || !w[0].equalsIgnoreCase("off");
            plugin.calm(player.getUuid(), on);
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.options.reduced = on;
            ctx.sendMessage(Message.raw("Reduced motion " + (on ? "on" : "off") + ".").color("#9fc4ff"));
        }, "on"));
        addSubCommand(Simple.admin("rules", "Which parts of the game play: /rpg rules lists them, /rpg rules hard on (or off) turns one on for the fights and journeys begun after it",
                (ctx, store, ref, player, world, w) -> {
            if (w.length > 0) {
                boolean on = w.length < 2 || !w[1].equalsIgnoreCase("off");
                String why = Switches.set(w[0].toLowerCase(java.util.Locale.ROOT), on);
                if (why != null) ctx.sendMessage(Message.raw(why).color("#ff8a7a"));
                else ctx.sendMessage(Message.raw(Switches.holds(w[0].toLowerCase(java.util.Locale.ROOT), on)).color("#9fc4ff"));
            }
            for (String s : Switches.told()) {
                ctx.sendMessage(Message.raw(s).color("#9fc4ff"));
                plugin.info("rules: %s", s);
            }
        }, "part", "on"));
        addSubCommand(new Simple("quiet", "List what has failed quietly (a clip or a sound that is not in the game)", (ctx, store, ref, player, world, w) ->
                ctx.sendMessage(Message.raw(Quiet.report()).color("#9fc4ff"))));
    }

    /** A number, negative ones too; NaN if it is none. */
    static double number(String s) {
        try {
            return Double.parseDouble(s);
        } catch (NumberFormatException e) {
            return Double.NaN;
        }
    }

    static double parse(String s) {
        try {
            return Double.parseDouble(s);
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /** Open to everyone, or only for {@link #ADMIN} (and the group {@link #ADMIN_GROUP}). */
    private static void guard(Guarded c, boolean admin) {
        if (admin) {
            c.admin();
        } else {
            c.open();
        }
    }

    /** What guard() needs of a command: the protected setters of AbstractCommand. */
    private interface Guarded {
        void admin();

        void open();
    }

    interface Run {
        void run(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] words);
    }

    /** A subcommand that takes no word, with a variant for each further word count (so "check 6 Staff:CastSummon" works). */
    static final class Simple extends AbstractPlayerCommand implements Guarded {
        private final Run run;

        Simple(String name, String description, Run run, String... words) {
            this(false, name, description, run, words);
        }

        /** A tester's tool: only for a player with {@link #ADMIN}, the form with words too. */
        static Simple admin(String name, String description, Run run, String... words) {
            return new Simple(true, name, description, run, words);
        }

        private Simple(boolean admin, String name, String description, Run run, String... words) {
            super(name, description);
            this.run = run;
            guard(this, admin);
            for (int n = 1; n <= words.length; n++) addUsageVariant(new Words(admin, description, run, java.util.Arrays.copyOf(words, n)));
        }

        @Override
        public void admin() {
            requirePermission(ADMIN);
            setPermissionGroups(ADMIN_GROUP);
        }

        @Override
        public void open() {
            requireNoPermission();
        }

        @Override
        protected void execute(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world) {
            run.run(ctx, store, ref, player, world, new String[0]);
        }
    }

    /** One usage variant: the subcommand followed by these words. */
    static final class Words extends AbstractPlayerCommand implements Guarded {
        private final Run run;
        private final List<RequiredArg<String>> args = new ArrayList<>();

        Words(boolean admin, String description, Run run, String... names) {
            super(description);
            this.run = run;
            guard(this, admin);
            for (String n : names) args.add(withRequiredArg(n, n, ArgTypes.STRING));
        }

        @Override
        public void admin() {
            requirePermission(ADMIN);
            setPermissionGroups(ADMIN_GROUP);
        }

        @Override
        public void open() {
            requireNoPermission();
        }

        @Override
        protected void execute(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world) {
            String[] w = new String[args.size()];
            for (int i = 0; i < w.length; i++) w[i] = ctx.get(args.get(i));
            run.run(ctx, store, ref, player, world, w);
        }
    }
}
