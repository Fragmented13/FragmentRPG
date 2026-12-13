package dev.fragment.rpg.rules.sim;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** The model's saved output under rules/, and a way to collect the simulator's lines to hold against it. */
public final class Fixtures {
    private Fixtures() { }

    public static Path root() {
        String base = System.getProperty("basedir");
        return Path.of(base != null ? base : System.getProperty("user.dir"));
    }

    public static List<String> lines(String first, String... more) {
        try {
            return Files.readAllLines(root().resolve(Path.of(first, more)), StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Runs a command of the simulator and returns what it printed. */
    public static List<String> collect(Consumer<Consumer<String>> command) {
        List<String> out = new ArrayList<>();
        command.accept(out::add);
        return out;
    }
}
