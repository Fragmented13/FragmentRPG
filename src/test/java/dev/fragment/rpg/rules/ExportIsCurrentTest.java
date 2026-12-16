package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

import dev.fragment.rpg.rules.sim.Fixtures;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;

/**
 * The committed data files are what the model writes (the review of Dec 16, finding 1: the exporter once wrote three
 * keys the Java refuses, and nothing noticed). Runs {@code python3 rules/tools/export_d20.py --check} from the
 * repository's root, which writes nothing and exits 1 when rules.json, skills.json, classes.json or creatures.json are
 * not what it would write. Skipped where no python3 of 3.12 or later is on the path (the model needs 3.12).
 */
class ExportIsCurrentTest {
    /** Runs a command from the repository's root; its exit and what it printed, or null if it could not start. */
    private static Object[] run(List<String> cmd) {
        try {
            Process p = new ProcessBuilder(cmd).directory(Fixtures.root().toFile()).redirectErrorStream(true).start();
            p.getOutputStream().close();
            String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            if (!p.waitFor(120, TimeUnit.SECONDS)) {
                p.destroyForcibly();
                return new Object[]{-1, "timed out"};
            }
            return new Object[]{p.exitValue(), out};
        } catch (IOException e) {
            return null;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return null;
        }
    }

    @Test
    void theCommittedDataIsWhatTheModelWrites() {
        Object[] version = run(List.of("python3", "-c", "import sys; print(int(sys.version_info >= (3, 12)))"));
        assumeTrue(version != null && (int) version[0] == 0 && ((String) version[1]).strip().equals("1"),
                "no python3 of 3.12 or later on the path");
        Object[] check = run(List.of("python3", Path.of("rules", "tools", "export_d20.py").toString(), "--check"));
        assumeTrue(check != null, "python3 could not be started");
        assertEquals(0, (int) check[0], "export_d20.py --check: the committed data files are not what the model writes. "
                + "Run python3 rules/tools/export_d20.py and commit what it writes.\n" + check[1]);
    }
}
