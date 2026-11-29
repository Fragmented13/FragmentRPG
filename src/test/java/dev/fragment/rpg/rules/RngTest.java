package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

/** SplitMix64 against its published first numbers, and the model's draws from it. */
class RngTest {
    @Test
    void firstNumbersOfTheReferenceGenerator() {
        Rng r = new Rng(1234567);
        String[] want = {"6457827717110365317", "3203168211198807973", "9817491932198370423", "4593380528125082431", "16408922859458223821"};
        for (String w : want) assertEquals(w, Long.toUnsignedString(r.next()));
    }

    @Test
    void unitIsTheTop53Bits() {
        Rng r = new Rng(1);
        assertEquals(0.5665615751722809, r.unit());         // the model: Rng(1).unit(), three times
        assertEquals(0.7457817572627011, r.unit());
        assertEquals(0.9710027535867962, r.unit());
    }

    @Test
    void picksAsTheModelDoes() {
        Rng r = new Rng(42);
        int[] even = new int[12], weighted = new int[12];
        for (int i = 0; i < 12; i++) even[i] = r.pick(6);
        for (int i = 0; i < 12; i++) weighted[i] = r.pick(new double[]{3.0, 1.5, 1.0, 2.0}, 4);
        assertArrayEquals(new int[]{4, 0, 1, 2, 0, 5, 1, 4, 2, 3, 1, 2}, even);
        assertArrayEquals(new int[]{1, 1, 2, 0, 0, 1, 0, 2, 3, 0, 1, 2}, weighted);
    }

    @Test
    void sumCarriesItsRoundingErrorLikeTheModelsPython() {
        double[] tenths = new double[10];
        java.util.Arrays.fill(tenths, 0.1);
        assertEquals(1.0, Stats.sum(tenths, 10));           // a plain running total gives 0.9999999999999999
        assertEquals(0.0, Stats.sum(tenths, 0));
        assertEquals(6.0, Stats.sum(new double[]{1, 2, 3}, 3));
    }
}
