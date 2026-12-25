package dev.fragment.rpg.stage;
import java.util.*;
public final class CrowdProbe {
  /** where the fit holds everybody, by how far back: a word of 0 and 1 from nearest in steps of 0.02 */
  public static String holds(List<Stage.Seat> seats, Stage.Lens lens, Crowd.Numbers n, Stage.Corner c, double from, double to) { StringBuilder b=new StringBuilder(); for (double x=from; x<=to+1e-9; x+=0.02) b.append(Crowd.probe(seats,lens,x,n,c)?'1':'0'); return b.toString(); }
}
