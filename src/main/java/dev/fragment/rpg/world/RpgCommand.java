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
 * /rpg: the P2 commands. fight [seed], stop, check 1..8, speed 1|1.5|2, calm on|off, quiet. Each "[word]" is a usage
 * variant with a positional word: Hytale's optional arguments are "--name=value", which nobody types (the fishing
 * plugin's finding). Everyone may use them: this is a test build for one world.
 */
final class RpgCommand extends AbstractCommandCollection {
    RpgCommand(RpgPlugin plugin) {
        super("rpg", "FragmentRPG: a turn-based fight, and the engine checks");
        addSubCommand(new Simple("fight", "Start a fight in front of you: a mage (you) and a bear against three", (ctx, store, ref, player, world, w) -> {
            long seed = System.nanoTime() & 0xffffffffL;
            if (w.length > 0) {
                try {
                    seed = Long.parseLong(w[0]);
                } catch (NumberFormatException e) {
                    ctx.sendMessage(Message.raw("A seed is a whole number.").color("#ff8a7a"));
                    return;
                }
            }
            if (Checks.running(player.getUuid())) {
                ctx.sendMessage(Message.raw("A check is running: /rpg stop ends it first.").color("#ff8a7a"));
                return;
            }
            String why = Battle.start(plugin, store, ref, player, world, seed);
            ctx.sendMessage(why != null ? Message.raw(why).color("#ff8a7a")
                    : Message.raw("Fight! Keys 1-9 choose, left-click a unit to confirm, right-click repeats. /rpg stop ends it. (seed " + seed + ")").color("#9fe39a"));
        }, "seed"));
        addSubCommand(new Simple("stop", "End the fight or the check you are in, and put everything back", (ctx, store, ref, player, world, w) -> {
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.stop(store, "The fight is stopped.");
            boolean check = Checks.running(player.getUuid());
            Checks.stop(player.getUuid());
            if (b == null && !check) ctx.sendMessage(Message.raw("You are not in a fight or a check.").color("#9fc4ff"));
        }));
        addSubCommand(new Simple("check", "Run engine check 1 to 8 or 11 (each logs lines starting [FragmentRPG check N])", (ctx, store, ref, player, world, w) -> {
            if (w.length == 0) {
                ctx.sendMessage(Message.raw("/rpg check <1-8 or 11>: " + Checks.list()).color("#9fc4ff"));
                return;
            }
            int n;
            try {
                n = Integer.parseInt(w[0]);
            } catch (NumberFormatException e) {
                ctx.sendMessage(Message.raw("The checks are numbered 1 to 8, and 11.").color("#ff8a7a"));
                return;
            }
            String why = Checks.start(n, store, ref, player, world, w.length > 1 ? w[1] : null);
            ctx.sendMessage(why != null ? Message.raw(why).color("#ff8a7a")
                    : Message.raw("Check " + n + " is running; its lines go to the server log. /rpg stop ends it.").color("#9fe39a"));
        }, "n", "clip"));
        addSubCommand(new Simple("speed", "How fast fights play: 1, 1.5 or 2 (hits never get shorter)", (ctx, store, ref, player, world, w) -> {
            double s = w.length == 0 ? 1 : parse(w[0]);
            if (s != 1 && s != 1.5 && s != 2) {
                ctx.sendMessage(Message.raw("Speed is 1, 1.5 or 2.").color("#ff8a7a"));
                return;
            }
            plugin.speed = s;
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.options.speed = s;
            ctx.sendMessage(Message.raw("Fights play at speed " + s + ".").color("#9fc4ff"));
        }, "speed"));
        addSubCommand(new Simple("calm", "Reduced motion: no camera jolts and no tints (on or off)", (ctx, store, ref, player, world, w) -> {
            boolean on = w.length == 0 || !w[0].equalsIgnoreCase("off");
            plugin.calm = on;
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.options.reduced = on;
            ctx.sendMessage(Message.raw("Reduced motion " + (on ? "on" : "off") + ".").color("#9fc4ff"));
        }, "on"));
        addSubCommand(new Simple("quiet", "List what has failed quietly (a clip or a sound that is not in the game)", (ctx, store, ref, player, world, w) ->
                ctx.sendMessage(Message.raw(Quiet.report()).color("#9fc4ff"))));
    }

    static double parse(String s) {
        try {
            return Double.parseDouble(s);
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    interface Run {
        void run(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] words);
    }

    /** A subcommand that takes no word, with a variant for each further word count (so "check 6 Staff:CastSummon" works). */
    static final class Simple extends AbstractPlayerCommand {
        private final Run run;

        Simple(String name, String description, Run run, String... words) {
            super(name, description);
            this.run = run;
            requireNoPermission();
            for (int n = 1; n <= words.length; n++) addUsageVariant(new Words(description, run, java.util.Arrays.copyOf(words, n)));
        }

        @Override
        protected void execute(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world) {
            run.run(ctx, store, ref, player, world, new String[0]);
        }
    }

    /** One usage variant: the subcommand followed by these words. */
    static final class Words extends AbstractPlayerCommand {
        private final Run run;
        private final List<RequiredArg<String>> args = new ArrayList<>();

        Words(String description, Run run, String... names) {
            super(description);
            this.run = run;
            requireNoPermission();
            for (String n : names) args.add(withRequiredArg(n, n, ArgTypes.STRING));
        }

        @Override
        protected void execute(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world) {
            String[] w = new String[args.size()];
            for (int i = 0; i < w.length; i++) w[i] = ctx.get(args.get(i));
            run.run(ctx, store, ref, player, world, w);
        }
    }
}
