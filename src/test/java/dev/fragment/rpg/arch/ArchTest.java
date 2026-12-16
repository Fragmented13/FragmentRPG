package dev.fragment.rpg.arch;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.lang.ArchRule;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Which package may lean on which, read off the compiled classes (so a name written out in full with no import
 * is caught too). The rules and the stage are plain classes: nothing of Hytale, nothing of the world side. The
 * rules lean on nothing else of the plugin at all, so they can be played and tested with no game.
 */
class ArchTest {
    private static final String RULES = "dev.fragment.rpg.rules..";
    private static final String STAGE = "dev.fragment.rpg.stage..";
    private static final String WORLD = "dev.fragment.rpg.world..";
    private static JavaClasses main;

    @BeforeAll
    static void read() {
        main = new ClassFileImporter().withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS)
                .importPackages("dev.fragment.rpg");
    }

    @Test
    void theClassesWereRead() {
        assertTrue(main.stream().anyMatch(c -> c.getPackageName().startsWith("dev.fragment.rpg.rules")), "rules");
        assertTrue(main.stream().anyMatch(c -> c.getPackageName().startsWith("dev.fragment.rpg.stage")), "stage");
        assertTrue(main.stream().anyMatch(c -> c.getPackageName().startsWith("dev.fragment.rpg.world")), "world");
    }

    /** The control: if the reader could not see a lean on Hytale at all, the rules below would pass for nothing. */
    @Test
    void theWorldIsSeenToLeanOnHytale() {
        assertTrue(main.stream().filter(c -> c.getPackageName().startsWith("dev.fragment.rpg.world"))
                .anyMatch(c -> c.getDirectDependenciesFromSelf().stream()
                        .anyMatch(d -> d.getTargetClass().getPackageName().startsWith("com.hypixel"))),
                "no class of the world side is seen to use com.hypixel: the reader is blind to it");
    }

    @Test
    void theRulesTouchNoHytale() {
        check(noClasses().that().resideInAPackage(RULES).should().dependOnClassesThat().resideInAPackage("com.hypixel.."));
    }

    @Test
    void theStageTouchesNoHytale() {
        check(noClasses().that().resideInAPackage(STAGE).should().dependOnClassesThat().resideInAPackage("com.hypixel.."));
    }

    @Test
    void theRulesLeanOnNothingElseOfThePlugin() {
        check(noClasses().that().resideInAPackage(RULES).should().dependOnClassesThat()
                .resideInAnyPackage(STAGE, WORLD));
    }

    @Test
    void theStageDoesNotLeanOnTheWorld() {
        check(noClasses().that().resideInAPackage(STAGE).should().dependOnClassesThat().resideInAPackage(WORLD));
    }

    private static void check(ArchRule rule) {
        rule.check(main);
    }
}
