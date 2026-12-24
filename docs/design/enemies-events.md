# The enemies of three lands: what a fight tells and what can be asked (for the Java twin, the stage, the interface)

The rules are `docs/design/enemies.md`, the model `rules/foes.py`, the data `rules/content/foes.json`. This page is written by
`rules/tools/foes_events_d20.py` from that code and data: change them and run it. Everything here exists only with `FOES` 2; with 0 (the default) none of it is told and nothing changes.
Growth's events (`FightLog.grew`) are told beside these.

## 1. How it is told

The model tells through one call, `Ring.tell(what, u, v, n, k, m)`: it counts the event and writes one line of the log. In Java the same, one new method on
`FightLog` with nothing to do by default:

```java
default void tricked(Tricked e) { }          // dev.fragment.rpg.rules.foes.Tricked
record Tricked(What what, Unit on, Unit other, int n, int left, String word, String line) { }
```

- `on` is the model's u, `other` its v, `n` its n, `left` its k (health left), `word` its m; what an event does not fill is null or 0.
- `line` is the text log's line, the model's to the letter (`say` in the data). It is not for the player.
- **For the player** the data has `over`: the word that stands over the body for a moment (22 letters at the most, empty where the picture says it).
- It comes at the moment it happens: health, places and marks are already changed when you hear it.
- What today's rules tell is told as today, in the same order: `action`, `rolled`, `hit`, `miss`, `omenBroken`, `windsUp`, `skips`, `cowers`, `fell` ...

**The order inside an enemy's turn**: what its turn's start changes (SETTLED, FED, STRAIGHTENS, FADES), its Burn, then PULLS_FREE if its pick was stuck, else what
its trick makes of the move (GOES_UNDER, TOSSES, LOOKS_ROUND ...), `action`, `rolled`, body by body `hit` or `miss`, then what its trick does with how that was read
(TIES, ARMS, STICKS, BENDS ...), HEATS. **Inside a hero's**: each `hit` or `miss` on a body, at once what it did to that body's trick (CUT, DOOR, NOTCH, LEARNS,
STARES, HUSHED ...); the action being whole, FEELS; then what being low changes (FALLS_TO_HIS_KNEES, ENOUGH, DROPS_IT, FREED, HANGS_OVER), then the falls with what each
does (LOOT_BACK, THE_BAND_EATS, JOINS, SCARED); as his turn ends STEPS_BACK, OUT, JUMPS.

## 2. What happens


### Who stands on their side

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `JOINS` | A creature joins their side; it shows a move when the next round starts. on: it; other: who brought it. | it comes in (section 4) | - |
| `LEAVES` | It leaves; nobody felled it and nothing that waits for a fall happens. on. | it runs off, or dissolves | Gone |
| `HATCHES` | The Larva is gone and a Crawler of full health stands in its place. on: the Larva; other: the Crawler. | the shell splits | Hatches |
| `CALLS_BACK` | A fallen enemy stands again, with nothing on it; it shows a move when the next round starts. on: the Necromancer; other: it; n: its health. | the body rises where it lies | Called back |
| `NOBODY_TO_CALL` | She called and nobody can come (or their side is full). on. | her staff sinks | Nobody comes |
| `FREED` | The sword is out: the Guardian leaves their side and stands with the band from now on. on: it; other: the hero who drew it. | the last boss's moment: it straightens, turns round, walks over | Free |
| `RUBBLE` | The Guardian was broken before the sword was out: nobody will help. on. | it falls to pieces | Broken |
| `HELPS` | A round starts and the freed giant strikes one of their front row. on: whom; n; left. | the giant's blow, once a round, over the whole front row | -(n) |
| `LAST` | The others of the band have fallen: from here on this one hits twice as hard and is hit twice as hard (LAST). on: the member. | the hero readies himself, the word over him; his cards show the doubled numbers | Last one standing |

### Where bodies stand

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `ARMS` | The Sentry has thrown and stands in its front row, without its spear. on. | it runs forward; the spear sticks in the ground | Unarmed |
| `ARMED` | It has the spear again and stands in its back row. on. | it runs back | Armed again |
| `LANDS_AMONG` | The Stalker stays in the band's back row. on. | it crouches beside whoever it hit | In your back row |
| `DRIVEN_OUT` | A hit throws it back to its own place; what it showed is gone, it shows Claw. on. | it leaps back | Driven out |
| `PULLED` | The Toad's tongue has a hero of the back row; he stands in the front row till his next turn ends. on: the Toad; other: he. | he is dragged forward by the tongue | Pulled out |
| `STEPS_BACK` | He is let go and stands in his own row again. on: the hero. | he runs back | - |
| `GOES_UNDER` | The Crawler is under the ground: nobody can aim at it. on. | it digs in; the body is gone, a mound of earth stays | Digs in |
| `FEELS` | The one it will come up under is another now. on; other: that hero. | the mound moves under him | - |
| `FEELS_NOBODY` | The one it felt guards: it feels nobody. on. | the mound lies still | - |
| `FINDS_NOBODY` | It comes up beneath nobody, and stands again. on. | it breaks out in front of the band | Nobody there |

### What one has on another

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `TIES` | A thread ties a hero to the Spider: he can aim at nobody else. on: the Spider; other: he. | a thread from its body to his | Tied |
| `CUT` | The thread is gone (a hit on the Spider, fire, its fall, his fall, another Spider's thread). on: the Spider. | the thread snaps | Thread cut |
| `STEALS` | The Thief has a potion, or all the mana of the hero it hit. on; other: he; word: what. | the flask on its back | Takes (word) |
| `LOOT_BACK` | It fell with it: the band has it back, and more. on; word: what. | the flasks roll out | (word) back |
| `TURNS_TO` | An enemy's shown blow goes for the hero who was pulled forward. on; other: he. | its mark moves | - |
| `STARES` | The Eye looks at another hero now. on: the Eye; other: he. | a beam on him | Stared at |
| `HANGS_OVER` | The Headsman's mark is over another hero now. on: the Fiend; other: he. | the mark jumps | Under the sword |

### On the ground, and fire

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `SPORES` | A cloud lies on one of the band's rows for two of the Spirit's turns: no mana comes in there. on; word: front or back. | a green cloud over that row | Spores |
| `CLEARED` | Fire or lightning blew it off. on: the Spirit. | it burns away | Blown away |
| `SETTLED` | Its time is over, or the Spirit fell. on. | it sinks | - |
| `JUMPS` | The Burner's fire goes from one hero to the one beside him. on: from whom; other: to whom. | a flame leaps across | Fire jumps |
| `OUT` | A burning hero guarded: the fire is out. on: he. | smoke | Fire out |

### Health without a roll

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `FED` | A Root Spirit gives Hedera health as her turn starts. on: she; other: the Spirit; n; left: her health now. | a green root from it to her | +(n) |
| `DRY` | Its root has fed Hedera as often as it can: nothing more comes from this one. on: the Spirit. | the root turns brown and falls | Dry |
| `OWN_HURT` | Its own side hurt it: the bomb, the mace, a throw. on; n; left. | a number like any other | -(n) |
| `SERVES` | The dinner arrives; the bearer leaves after it. on: the bearer; other: the Feastmaster; n; left. | he eats | +(n) |
| `THE_BAND_EATS` | The bearer fell first: every hero who stands heals. on: the bearer. | the dish rolls to the band | You eat it |

### A creature's own state

| Kind | When, and its fields | Seen | Over the body |
|---|---|---|---|
| `KNEELS` | The Witch kneels: the others roll up to 4 higher until she is hit. on. | a ring round her, a light on each of the others | Chants |
| `CHANTS` | She chants on. on. | the ring beats once | Chants on |
| `HUSHED` | A hit has stopped her; she shows Gets Up and loses that turn. on. | the ring breaks | Silenced |
| `RESTS` | A turn in which it does nothing. on; word: the move. | it breathes, cools, gets up | (word) |
| `CRASHES` | The Mosshorn ran into a guard: it loses its next turn. on; other: who stood there. | it staggers back, stars | Crashes |
| `SPROUT_LOST` | Hedera was staggered: nothing grows, and the Stagger is used up. on. | the shoot withers | Stopped |
| `FALLS_TO_HIS_KNEES` | The Chieftain is at half health: what he showed is gone, every hit on him is critical. He shows Stays Down till each of the band who stands has had a turn (a Guard is one), then Rises. on. | the first boss's moment: everything goes quiet | On his knees |
| `RISES` | He stands up: Bloodrage from now on. on. | a roar | Raging |
| `SCARED` | A Scrapper lost its nerve: it cowers on its next turn unless it is hurt. on. | it shakes | Scared |
| `PACKS` | The Thief packs up; it is gone on its next turn. on. | it ties its sack | Packs up |
| `DROPS_IT` | The Lobber was hit: the bomb goes off at its feet; an `own hurt` follows for each of its row. on. | a blast in its own row | Drops the bomb |
| `STICKS` | The Miner's pick is stuck: it loses its next turn, and attacks on it keep the better of two dice. on. | it tugs at the handle | Stuck |
| `PULLS_FREE` | It lost the turn and has its pick again; the move it showed waits. on. | the pick comes out | Free again |
| `DOOR` | A hit on the door. on; n: how many it still takes. | a plank flies off | Door: (n) left |
| `DOOR_BREAKS` | The door is gone; the Guardian loses its next turn. on. | the door falls in two | Door broken |
| `HEATS` | The Golem is one step hotter. on; n: 1 to 3. | black, red, orange, white | Hotter |
| `COOLS` | It has spun, or its spin was broken: it is cold. on. | steam, black iron | Cold |
| `CRACKS` | Ice on hot iron: cold, easier to hit, its next turn lost. on. | a crack over the whole body | Cracked |
| `RINGS` | The Feastmaster rings; a `joins` follows. on. | the bell | Dinner! |
| `LOOKS_ROUND` | There is nobody left to throw: the turn is lost and he is easier to hit. on. | he looks left, he looks right | Nobody left to throw |
| `TOSSES` | He picks up the goblin beside him; the roll follows, then `own hurt` on the goblin. on; other: the goblin. | it flies in an arc at the band | - |
| `ENOUGH` | He is at half health: from now on he throws his goblins. on. | the second boss's moment: he looks down at the goblin beside him | Enough! |
| `FADES` | The Spectre is mist again as its turn starts. on. | it turns see-through | Mist |
| `SOLID` | It has struck and is solid till its next turn starts. on. | it has a body | Solid |
| `LEARNS` | The Bear's hide knows another kind now. on; word: fire, ice, earth, storm, light, blade, arrow, spell. | its fur takes the colour | Learns (word) |
| `BENDS` | The Guardian stays bent over after its slam: all blows land in full, hits draw the sword. on. | the sword glows | Bent over |
| `STRAIGHTENS` | Its turn starts and it is stone again. on. | it stands up | Upright |
| `NOTCH` | The sword came a bit further out. on; n: hits still to go. | the sword slides, a spark | (n) to go |

## 3. Lines of the log

| Kind | The model's line (u: on, v: other, k: left, m: word) |
|---|---|
| `JOINS` | `  {v} brings {u}` |
| `LEAVES` | `  {u} is gone` |
| `ARMS` | `    {u} runs to the front for its spear` |
| `ARMED` | `    {u} has its spear again and steps back` |
| `KNEELS` | `  {u} kneels and chants` |
| `CHANTS` | `  {u} chants on` |
| `HUSHED` | `    {u}'s chant is broken` |
| `RESTS` | `  {u}: {m}` |
| `TIES` | `    {u}'s thread ties {v} to it` |
| `CUT` | `    {u}'s thread is cut` |
| `LANDS_AMONG` | `    {u} stands among the back rank` |
| `DRIVEN_OUT` | `    {u} is driven out` |
| `CRASHES` | `    {u} crashes into {v}'s guard` |
| `SPORES` | `  {u} lays spores on the {m} rank` |
| `CLEARED` | `    {u}'s spores are blown off` |
| `SETTLED` | `    {u}'s spores settle` |
| `FED` | `  {v} feeds {u}: {n} ({k})` |
| `DRY` | `    {u}'s root is dry` |
| `SPROUT_LOST` | `  {u}'s Sprout is stopped` |
| `FALLS_TO_HIS_KNEES` | `    {u} drops to his knees` |
| `RISES` | `  {u} rises` |
| `SCARED` | `    {u} loses its nerve` |
| `STEALS` | `    {u} takes {m} from {v}` |
| `PACKS` | `  {u} packs up` |
| `LOOT_BACK` | `    {u} drops it: {m} back` |
| `DROPS_IT` | `    {u} drops its bomb` |
| `OWN_HURT` | `    {u} loses {n} ({k} left)` |
| `STICKS` | `    {u}'s pick is stuck` |
| `PULLS_FREE` | `  {u} tugs its pick free` |
| `DOOR` | `    {u}'s door: {n} left` |
| `DOOR_BREAKS` | `    {u}'s door breaks` |
| `JUMPS` | `    the fire jumps from {u} to {v}` |
| `OUT` | `    {u} puts the fire out` |
| `PULLED` | `    {u} pulls {v} to the front` |
| `TURNS_TO` | `    {u} goes for {v} now` |
| `STEPS_BACK` | `    {u} steps back` |
| `HEATS` | `    {u} grows hotter ({n})` |
| `COOLS` | `    {u} is cold again` |
| `CRACKS` | `    {u} cracks` |
| `RINGS` | `  {u} rings for his dinner` |
| `SERVES` | `  {u} serves {v}: {n} ({k})` |
| `THE_BAND_EATS` | `    the band eats what {u} carried` |
| `LOOKS_ROUND` | `  {u} looks for a goblin to throw` |
| `TOSSES` | `  {u} picks up {v}` |
| `ENOUGH` | `    {u} has had enough` |
| `HATCHES` | `  {u} hatches: {v}` |
| `GOES_UNDER` | `  {u} goes under the ground` |
| `FEELS` | `    {u} feels {v} above it` |
| `FEELS_NOBODY` | `    {u} feels nobody above it` |
| `FINDS_NOBODY` | `  {u} comes up beneath nobody` |
| `FADES` | `  {u} fades into mist` |
| `SOLID` | `    {u} is solid` |
| `STARES` | `    {u} stares at {v}` |
| `HANGS_OVER` | `    {u}'s sword hangs over {v}` |
| `CALLS_BACK` | `  {u} calls {v} back ({n})` |
| `NOBODY_TO_CALL` | `  {u} calls and nobody comes` |
| `LEARNS` | `    {u}'s hide knows {m}` |
| `BENDS` | `    {u} stays bent: the blade is in reach` |
| `STRAIGHTENS` | `  {u} straightens up` |
| `NOTCH` | `    the blade in {u}'s chest comes loose ({n} left)` |
| `FREED` | `    {v} draws the blade: {u} is free` |
| `RUBBLE` | `    {u} breaks to rubble` |
| `HELPS` | `  the giant tears at {u}: {n} ({k} left)` |
| `LAST` | `    {u} is the last one standing` |

## 4. Bodies that come, go and change places

- **Five stand at the most.** What would join a full side does not come (no event but `NOBODY_TO_CALL`). A new body gets the next free number (`slot`), never a used
  one; the plate is any plate whose body has fallen or left.
- A body that joins or is called back acts from the next round on; until then it shows no move.
- Its row is its creature's (`rank`), but for the Sentry, which changes its own row for good each time (`rank` itself changes; growth's `at` stays free for being thrown).
- `at` has two new values beside growth's front, back and away: **among** (a Stalker in the band's back row: every hero can aim at it, swords too) and **under** (a
  Crawler: nobody can, unless nothing else of theirs is left). Neither walks back as a thrown body does.
- A hero the Toad pulled has `at` front and `pulled`.
- The freed giant is no unit: the band's side has nobody more to aim at or to heal. `HELPS` says when it strikes.

| Who joins | How it comes |
|---|---|
| Root Spirit (Sprout) | grows out of the ground beside Hedera |
| Goblin Food Bearer | walks in from behind their back row with the dish |
| Void Larva (from a Voidtaken Goblin) | crawls out of the body that fell |
| Void Crawler (from a Larva) | in the Larva's place |
| Great Void Eye | climbs out of the hole in the giant's chest, or out of the rubble |
| Void Tentacle | breaks through the ground in their front row |

## 5. The moves

| Move | Whose | At | What | Told a turn ahead: what breaks it |
|---|---|---|---|---|
| Spear Throw | Trork Sentry | one hero, the back row first | thrown, x1.5 |  |
| Boot | Trork Sentry | one hero of the front row | a blow, x0.5 |  |
| Kneeling Chant | Trork Doctor Witch | - | kneels and chants |  |
| Chants On | Trork Doctor Witch | - | chants on |  |
| Gets Up | Trork Doctor Witch | - | does nothing |  |
| Fangs | Spider | one hero of the front row | a blow, x1.0 |  |
| Silk Thread | Spider | the hero who hits hardest | thrown, x0.3 |  |
| Claw | Fen Stalker, Void Crawler | one hero of the front row | a blow, x1.0 |  |
| Long Leap | Fen Stalker | one hero of the back row | a blow, x1.0 |  |
| Rake | Fen Stalker | one hero, the back row first | thrown, x0.8 |  |
| Horn Toss | Mosshorn | one hero of the front row | a blow, x1.1 |  |
| Stampede | Mosshorn | one hero of the front row and the one behind | a blow, x2.0, earth | a Stagger |
| Root Lash | Root Spirit | one hero, the back row first | a spell, x0.9 |  |
| Spore Cloud | Root Spirit | - | lays spores |  |
| Thorn Rake | Hedera | one hero of the front row | a blow, x1.4 |  |
| Shriek | Hedera | everybody | a blow, x1.75, chill | 3 hits, or a Stagger |
| Sprout | Hedera | - | a small Root Spirit joins |  |
| Stays Down | Trork Chieftain | - | does nothing |  |
| Rises | Trork Chieftain | - | rises |  |
| Club | Goblin Scrapper, Voidtaken Goblin | one hero of the front row | a blow, x0.9 |  |
| Light Fingers | Goblin Thief | one hero, the back row first | thrown, x0.1 |  |
| Packs Up | Goblin Thief | - | packs up |  |
| Slips Away | Goblin Thief | - | is gone |  |
| Lit Bomb | Goblin Lobber | the back row | a blow, x1.6, fire | 2 hits, or a Stagger |
| Stone Toss | Goblin Lobber | one hero, the back row first | thrown, x0.85 |  |
| Pick Swing | Goblin Miner | one hero of the front row | a blow, x1.0 |  |
| Downstrike | Goblin Miner | one hero, the back row first | a blow, x1.5 | 3 hits, or a Stagger |
| Door Shove | Goblin Guardian | one hero of the front row | a blow, x0.9 |  |
| Door Slam | Goblin Guardian | one hero of the front row | a blow, x1.3, stagger |  |
| Fire Spray | Goblin Burner | the front row | a spell, x0.5, fire, burn |  |
| Cooling Off | Goblin Burner | - | does nothing |  |
| Great Mace | Goblin Mace | the front row | a blow, x1.2, earth | 5 hits, or a Stagger |
| Out of Breath | Goblin Mace | - | does nothing |  |
| Headbutt | Magma Toad | one hero of the front row | a blow, x1.1 |  |
| Long Tongue | Magma Toad | one hero, the back row first | thrown, x0.95 |  |
| Iron Fist | Firesteel Golem | one hero of the front row | a blow, x1.3 |  |
| Furnace Spin | Firesteel Golem | everybody | a blow, x1.5, fire | a Stagger |
| Big Fist | Feastmaster | one hero of the front row | a blow, x1.35 |  |
| Belly Quake | Feastmaster | everybody | a blow, x1.55, earth | 6 hits, or a Stagger |
| Dinner Bell | Feastmaster | - | a Food Bearer joins |  |
| Goblin Toss | Feastmaster | one hero, the back row first | thrown, x1.15 |  |
| Serves | Goblin Food Bearer | - | feeds the Feastmaster and leaves |  |
| Nip | Void Larva | one hero of the front row | a blow, x0.7 |  |
| Hatches | Void Larva | - | becomes a Crawler |  |
| Burrow | Void Crawler | - | goes under the ground |  |
| From Below | Void Crawler | the hero it feels | a blow, x1.25 | nothing breaks it |
| Cold Hand | Void Spectre | one hero, the back row first | a spell, x1.15, chill |  |
| Drift | Void Spectre | - | does nothing |  |
| Void Ray | Void Eye, Great Void Eye | the hero it stares at | a spell, x1.1 |  |
| Grave Bolt | Void Necromancer | one hero, the back row first | a spell, x1.1 |  |
| Call Back | Void Necromancer | - | calls back the last that fell | 2 hits, or a Stagger |
| Lash | Void Tentacle | one hero of the front row | a blow, x0.9 |  |
| Green Blade | Void Fiend | the front row | a blow, x0.8 |  |
| Headsman | Void Fiend | whoever has the least health when it lands | a blow, x1.5 | 5 hits, or a Stagger |
| Swipe | Voidtaken Bear | one hero of the front row | a blow, x1.4 |  |
| Stomp | Voidtaken Bear | the front row | a blow, x0.9 |  |
| Rift Roar | Voidtaken Bear | everybody | a blow, x1.55 | 6 hits, or a Stagger |
| Stone Fist | Void Guardian | one hero of the front row | a blow, x1.4 |  |
| Mountain Slam | Void Guardian | everybody | a blow, x1.7, earth | nothing breaks it |
| Great Stare | Void Eye, Great Void Eye | everybody | a spell, x1.75 | 6 hits, or a Stagger |
| Reaches Out | Great Void Eye | - | a Tentacle joins |  |

"x" is times the maker's Power (a spell: Magic). A told blow reads as today's Omen does: a hit takes one pip, a critical hit two; a hero who guards is only grazed.
`Mountain Slam` is told and nothing breaks it (`firm`). `Fire Spray` and `Cold Hand` are spells struck from the front row without the worse die (`close`).
`Stampede` runs down a line: the front hero and the one behind him, one roll for both.

## 6. What can be asked at any time

| Ask | The model | For |
|---|---|---|
| The word on its plate | `foes.word(e)` | the plate, 22 letters at the most; null: none |
| Its sentences | `foes.says(e)`, `foes.says(e, "more")` | the plate's second look and the scout's page; real numbers filled in, 150 letters at the most; the small print apart |
| Whom may this move be aimed at | `cands(u, skill, team)`, `areas(u, skill, team)` as today | greying out who cannot be reached: a thread, a Tentacle, a door, the ground are already in it |
| Who holds this hero | `foes.tied(p)` | the thread |
| Does an enemy crowd his row | `foes.crowded(p)` | "worse of two dice" on his shots and spells |
| Is he in spores | `foes.in_spores(p)` | "no mana" on his plate |
| Is he stared at | `foes.stared(e, p)` | "better of two dice" against him |
| Will this blow only graze it | `foes.grazed(u, e, skill)` | the odds line says so already |
| The state itself | `u.tk`: n, on, who, left, what; `u.trk`: the trick | a reload, a second player joining: no history is needed |

`odds(...)` counts every trick, so the hit chance on the card is true: on his knees every hit is critical, mist and a hide that knows the blow turn hits to grazes.

## 7. Rooms

`encounter(stage, rng, scale, met)` gives a room; `met` is the run's list of room ids, which it reads and adds to: no room comes twice in a run while another of its
land and day is left. A room is `{id, land, day, foes, q}`; `q` is the question it asks, for us and not for the player. The journey keeps the list as `rooms` beside its
state (a loss does not give a room back) and tells its day (`stage()["day"]`); without one the stage's place decides: 1 to 3, 4 to 6, 7 and 8. 42 rooms: 15 in land 1, 14 in land 2, 13 in land 3.

One weighted pick a room. A trick that follows a rhythm draws nothing for its move; one by weight draws one pick; an aim of its own (Silk Thread, Headsman, From Below, Void
Ray) draws nothing, any other aim one pick, as today. Joining, leaving, hatching, calling back and what a side does to itself draw nothing.

## 8. What each creature shows while its trick holds

| Creature | Plate | Seen |
|---|---|---|
| Trork Doctor Witch | Chants | chanting: she kneels, a ring round her, a light on each of the others |
| Trork Chieftain | On his knees | on his knees while he shows Stays Down or Rises; after it red eyes, as Bloodrage has them today |
| Trork Sentry | Unarmed | unarmed: it stands in front, the spear sticks in the ground at its place behind |
| Spider | Holds: Warrior | a thread from the Spider to the hero it holds |
| Fen Stalker | In your back row | it crouches in the band's back row |
| Mosshorn | Paws the ground | paws the ground; a line on the ground under both it will run down |
| Root Spirit | Spores: 2 turns | a green cloud over one of the band's rows |
| Hedera | - | a green root from each Spirit to her; none while she burns, brown when it is dry |
| Goblin Scrapper | Scared | scared: it shakes, head down |
| Goblin Thief | Gone in 2 turns | what it took hangs on its back |
| Goblin Lobber | - | the lit fuse in its hand, the band's back row marked |
| Goblin Miner | Pick stuck | the pick stands in the ground, both hands on it |
| Goblin Guardian | Door: 3 hits | the door before it, with as many planks as hits are left |
| Goblin Burner | - | flames on every hero its fire has |
| Goblin Mace | - | the mace held up; both front rows marked, its own too |
| Magma Toad | Pulled: Mage | the hero stands in the front row |
| Firesteel Golem | Heat 2 of 3 | the iron's colour: black, red, orange, white |
| Feastmaster | Throws goblins | the bell in his hand; from half health on a goblin over his head when he shows Goblin Toss |
| Goblin Food Bearer | Brings dinner | the dish over its head |
| Void Larva | Hatches in 2 turns | it swells with each turn |
| Void Crawler | Under: Tank | a mound of earth under the hero it feels |
| Voidtaken Goblin | Carries a Larva | something moves in its back |
| Void Spectre | Mist / Solid | see-through; solid after it has struck |
| Void Eye | Stares: Mage | a thin beam on the hero |
| Void Necromancer | - | a rune over the body she calls |
| Void Tentacle | In the way | it thrashes before the others |
| Void Fiend | - | the sword held up, the mark over the hero it would fall on |
| Voidtaken Bear | Knows: fire | its fur has the colour of the last kind; a word |
| Void Guardian | Stone / Sword: 5 hits left | grey stone; bent over: the sword in its chest glows |
| Great Void Eye | Stares: Mage | the beam, and its Tentacles |

## 9. The creatures' numbers

Health and blows are beside a plain enemy's of that stage (1.0 is today's); Armour, Ward and Speed as today's have them. Today's eight keep theirs but for what is written.

| Creature | Row | Health | Blows | Armour | Ward | Speed | Weak to | Resists |
|---|---|---|---|---|---|---|---|---|
| Wolf | front | 1.0 | 1.0 | 13 | 11 | 9 | fire | - |
| Trork Warrior | front | 1.0 | 1.0 | 14 | 14 | 5 | storm | earth |
| Aberrant Brute | front | 0.95 | 1.05 | 13 | 14 | 4 | light | earth |
| Zombie | front | 1.0 | 1.0 | 9 | 10 | 4 | fire, light | ice |
| Ghoul | front | 1.0 | 1.0 | 14 | 12 | 8 | light | ice |
| Skeleton Archer | back | 1.0 | 0.85 | 13 | 13 | 6 | earth, light | fire |
| Trork Doctor Witch | back | 1.0 | 0.87 | 11 | 16 | 5 | earth | - |
| Trork Chieftain | front | 1.0 | 1.1 | 15 | 15 | 5 | ice | fire |
| Trork Sentry | back | 0.95 | 0.8 | 12 | 13 | 6 | ice | - |
| Spider | front | 1.0 | 1.0 | 12 | 10 | 7 | fire | - |
| Fen Stalker | front | 1.1 | 0.95 | 12 | 11 | 9 | ice | - |
| Mosshorn | front | 1.1 | 0.9 | 12 | 11 | 3 | storm | ice |
| Root Spirit | back | 1.0 | 1.0 | 10 | 14 | 5 | fire | earth |
| Hedera | front | 0.88 | 1.0 | 13 | 14 | 4 | fire | earth |
| Goblin Scrapper | front | 1.0 | 1.1 | 12 | 10 | 8 | - | - |
| Goblin Thief | front | 1.1 | 0.8 | 13 | 11 | 9 | light | - |
| Goblin Lobber | back | 0.95 | 1.0 | 11 | 12 | 6 | fire | - |
| Goblin Miner | front | 1.2 | 0.95 | 13 | 11 | 6 | storm | earth |
| Goblin Guardian | front | 1.1 | 1.05 | 13 | 13 | 3 | fire | - |
| Goblin Burner | front | 1.0 | 1.0 | 13 | 12 | 5 | ice | fire |
| Goblin Mace | front | 1.4 | 1.2 | 12 | 12 | 2 | ice | earth |
| Magma Toad | front | 1.2 | 0.95 | 12 | 12 | 5 | ice | fire |
| Firesteel Golem | front | 1.06 | 1.0 | 14 | 13 | 3 | ice | - |
| Feastmaster | front | 0.8 | 1.0 | 13 | 14 | 4 | storm | - |
| Goblin Food Bearer | back | 0.7 | 0.5 | 10 | 10 | 6 | - | - |
| Void Larva | front | 0.95 | 1.15 | 10 | 10 | 6 | fire | - |
| Void Crawler | front | 1.4 | 1.3 | 13 | 12 | 7 | storm | - |
| Voidtaken Goblin | front | 1.0 | 1.0 | 12 | 11 | 7 | light | - |
| Void Spectre | front | 1.1 | 1.1 | 11 | 12 | 7 | light | ice |
| Void Eye | back | 1.0 | 0.95 | 11 | 13 | 6 | storm | - |
| Void Necromancer | back | 0.95 | 0.95 | 11 | 14 | 5 | earth | - |
| Void Tentacle | front | 1.1 | 1.0 | 11 | 12 | 2 | fire | - |
| Void Fiend | front | 1.0 | 1.0 | 14 | 13 | 4 | light | earth |
| Voidtaken Bear | front | 0.9 | 1.0 | 13 | 13 | 5 | - | - |
| Void Guardian | front | 0.72 | 0.95 | 13 | 13 | 3 | - | - |
| Great Void Eye | back | 0.6 | 1.0 | 12 | 14 | 6 | light | - |

## 10. What the twin keeps to

- Hooks in `Fight` and `Dice` where the model has them: `grep -n FOES rules/rules_d20.py` (34 places) and `rules/growth.py` (2).
- Saved in the middle of a fight: `State` of each enemy, `rank`, `at`, `called`, `left_us`; of each hero `tied`, `pulled`, `lit`, `flow_was`; of the fight `fallen` (in order),
  `mover`, `giant`. Saved in a run: `rooms`.
- Fixtures: `python3 rules/tools/foes_d20.py trace ROOM SEED PARTY` prints a fight's log line for line; whole runs with `FOES=2` on any of the run tools.
