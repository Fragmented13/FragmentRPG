# Refactor plan: making growth cheap and keeping it correct (lane `code`, Dec 16)

The order is fixed: each item leaves `python3 tools/check_d20.py` passing and every fixture byte-identical
(`TraceTest`, `TablesTest`, `RunTest`'s run log) unless it says otherwise. Sizes: S is one sitting, M is a day, and L is
several days. "Model" means `rules/rules_d20.py`, and "Java" means `dev.fragment.rpg.rules`.

## 0. Mend the exporter before anything else (S)

- **Why:** REPORT finding 1. The exporter as committed writes `UPGRADES`, `TRADES` and `RANKS` into `rules.json`, and
  `Rules.defaults()` then refuses to load (`code/mvn_export.log`).
- **Change:** in `export_d20.py`, add `UPGRADES=0, TRADES=0, RANKS=0` to `HELD`. Add `SEER_LOW` and `SEER_HIGH` to the
  list of what the Java reads (they are read today; keep them). Add a `--check` flag that writes to a temp folder and
  compares the result with the committed files, byte for byte. Call it from `check_d20.py` as one more check.
- **Test:** `ExportIsCurrentTest` (Java) runs `python3 rules/tools/export_d20.py --check` when Python 3.12 or later
  is present, and is skipped otherwise.
- **Risk:** none. The committed data does not change.

## 1. The model's name tables become fields (S, the first sitting)

- **Why:** REPORT §2. `ARROWS, FIRE, LIGHT, BLUNT, AREA, UNDEAD, TRICK` and Pounce's `leap` are tables that the
  exporter turns into fields (`export_d20.py:84-95, 46`). Java already reads them as fields
  (`Skill.reach/element/blunt/area/leap`, `UnitDef.trick`, `undead`).
- **Change:** give `S()` the keys `reach`, `element`, `blunt`, `area` and `leap`, and give each creature template
  `undead` and `trick`. The model reads `skl["element"] == "fire"` where it reads `skl["name"] in FIRE` today, and so on
  for the others. The exporter copies the fields and drops its tables and their asserts.
- **Check:** `check_d20.py` (all five named sets still play their traces), `export --check` unchanged, `mvn test`.
- **Risk:** low. No die is drawn differently.

## 2. Saves that survive growth (S)

- **Why:** REPORT finding 4 (`Run.java:782-783`) and §3.
- **Change, in this order:**
  1. Read the tallies with `Math.min(saved, current)`, as the styles are read (`:786`).
  2. Commit golden files `src/test/resources/saves/v1_*.json` and `v2_*.json`, written by today's code (a coop run
     and a solo run, each at a door, a learn, a rest and a style offer). Add `OldSavesTest`: each loads, plays to the
     end with `SimPlayer`, and ends as the committed run log line says.
  3. Save v3, with the shape rule below: write tallies as maps by id; give `RunSaves` the field `"content"` (a short
     hash of `skills.json` + `classes.json` + `content/*.json`), logged when it differs at load; give `Run.toJson` the
     field `"tested": true` once `/rpg skip` was used (F9).
- **The migration rule (adopt as written):**
  - A save names everything by id string, never by ordinal or array position.
  - The reader accepts every older version through a chain `vN → vN+1` of small functions (`SaveMigrations`), each
    with a golden file. A save is never refused because content was added.
  - A field the save lacks takes "none": no subclass, no upgrades, no trait.
  - Renames go through `content/renamed.json` (`{"skill": {"Old": "New"}, "style": {...}}`), which the reader
    consults before it throws. A removed id maps to a named stand-in, or the member loses that item with a line in
    the log. Only a missing class sets a save aside.
  - Anything that lasts between runs (subclasses unlocked, deeds counted) lives in `profiles/<uuid>.json`, its own
    file with its own version, written when the deed happens. The run file never holds it, because the run file is
    deleted at `OVER`.
  - A save resumes draw for draw only under the same content hash. Across a change it plays on, and the log says so.
- **Risk:** low.

## 3. State per seat, not per class (S)

- **Why:** REPORT finding 5 (`Fight.java:137-138`, `rules_d20.py:1403-1404, 1835, 1851`, `Supplies.kept`).
- **Change:** in the model first, behind `D["PER_SEAT"]=0`, and then in Java as the only path once it is taken:
  - every party member who has Step In or Vigil gets its own wiring (`u.stepper` becomes a list, in seat order);
  - `state["ups"]` and `state["ranks"]` are keyed by seat index;
  - the Seer's kept dice go on the unit (`u.portent` already does in the model).
- **Check:** with today's parties, which have one of each class, the fixtures are unchanged (one stepper, first in
  seat order). Add `TwoOfAClassTest`: two Tanks each fire Step In for their own rank.
- **Risk:** medium for balance. Two Wardens stack, so the simulator should measure a duplicate party.

## 4. One parameter lookup per unit (M)

- **Why:** REPORT finding 3. Upgrades are read by name (`UP["Thick Skin"]["inn"] * ur(tgt, "Thick Skin")`). A
  per-unit parameter lets any upgrade, subclass price or trait change any number without code.
- **Change:** `param(u, "ECHO")` in the model and `u.p("ECHO")` in Java return `D[key]` plus the unit's modifiers
  (`u.mods`: a list of `{key, add | mul | set}` from upgrades × rank, subclass, traits). Every `D["X"]` read inside a
  class, style or reaction branch becomes `param(owner, "X")`. Global numbers (`BONUS`, `GRAZE`) stay `D`.
- **Check:** `u.mods` is empty for every unit today, so the fixtures are unchanged. A new `ParamTest` gives three mods
  in order (add, then mul, then set) and checks the same results on both sides (`check_d20.py` and Java).
- **Risk:** low. The rounding order must match: Python 3.12's `sum()` against `Stats.sum`, as today.

## 5. The effect description and its two interpreters (M)

- **Why:** REPORT findings 2 and 3. About 75 model branches and 65 Java branches by name today; about 300 and 400 at
  twelve classes.
- **What:** content files `rules/content/<class>.json` and `rules/content/creatures.json`, read by the model
  directly and copied by the exporter to `src/main/resources/rpg/content/`. Java never hand-edits them. Each file
  lists hooks:

```
{ "id": "crusader.smite", "owner": "style:crusader", "on": "hit", "order": 40,
  "if": {"degree": "hit+", "once": "fight", "any": [{"degree": "crit"}, {"target": "big"}, {"makes_kill": "SMITE"}]},
  "do": [{"more": "SMITE", "as": "light"}],
  "text": "Once a fight a hit does {SMITE%} more, as light" }
```

**Triggers (`on`)**, each at a fixed place where a branch sits today:

| on | where today | context |
|---|---|---|
| `fight_start`, `round_start`, `turn_start`, `turn_end` | `fight()`, `upkeep` | unit |
| `roll` (as roller) / `rolled_at` (as target) | `rolled()` `:577` | mode, small, need |
| `read` | after the die, before the degree (`finish` frozen check) | kept, face |
| `hit` (attacker, each target) / `struck` (target) | `attack()` `:838-925` | degree, damage, kept |
| `ally_struck` | Vigil | the ally, its health |
| `would_fall` / `kill` | Zombie stands, deeds, spread | killer, blow |
| `after_attack` | Afterglow | readings |
| `power` (`quick`, `action`, `declared`) | `act()`, `daybreak()` | — |
| `camp`, `level` | `rest()`, `pick_ups` | — |
| `hp_below` | (new) boss phases | share |

**Conditions (`if`):** `face: [lo, hi]`, `kept_le`, `kept_ge`, `degree` (`graze+`, `hit+`, `crit`), `reach`
(`spell`, `blade`, `arrow`), `skill: [names]`, `element`, `cost_gt`, `side` (`enemy`, `ally`), `target` / `self` with
`undead`, `big`, `status`, `hp_below`, `same_rank`, `trick`, `flag`, `once` (`round`, `fight`), `uses`, `mana_ge`,
`stage_ge`, `any: [...]`, `not`. A string value names a parameter (`param(owner, key)`), and a number is a constant.

**Effects (`do`):** `dice` (+1: two dice, keep the higher; −1: keep the lower; `for`: `self`/`attacker`), `small`
(±1 d4), `armour` (+n against blades and arrows), `mult` (damage × n), `more` (a share more, with `as` an element),
`status` (`kind`, `turns`: n or `skill:Fireball`), `echo` (a share of what it did, again), `strike_back`, `mend`
(`stat`, share), `mana` (± share or n), `heal_self` (share of max), `extra_action`, `flip` (+n), `stack` (`name`,
`max`), `flag` / `unflag`, `spread` (status to the nearest), `cower` (turns), `stand_at` (hp), `lose_action`,
`deed` (style id), `phase` (an AI list and enrage).

**Order and dice.** Hooks run by `order`, then by seat. Only `dice`, `small` and `strike_back` draw. They resolve
into the same `Terms` that `Dice.rolled` builds today, so the draw order does not change.

**Today's content in it** (YAML for reading; stored as JSON):

```
# powers
- {id: grit,     owner: power:Tank,    on: power, kind: quick,  do: [{heal_self: GRIT}]}
- {id: draw,     owner: power:Mage,    on: power, kind: quick,  do: [{mana: DRAW}]}
- {id: onrush,   owner: power:Warrior, on: power, kind: declared, do: [{extra_action: 1}]}
- {id: daybreak, owner: power:Healer,  on: power, kind: action, skill: Daybreak,
   then: {on: read, if: {degree: hit+, target: undead}, do: [{cower: DAYBREAK}]}}
# reactions
- {id: step_in,  owner: react:Tank,  on: rolled_at, for: ally, if: {once: round, same_rank: STEP_IN}, do: [{dice: -1, for: attacker}]}
- {id: payback,  owner: react:Warrior, on: struck, if: {side: enemy, kept_le: PAYBACK, once: round}, do: [{strike_back: Strike}]}
- {id: afterglow,owner: react:Mage,  on: after_attack, if: {reach: spell, cost_gt: 0, kept_ge: AFTERGLOW}, do: [{echo: ECHO}]}
- {id: vigil,    owner: react:Healer, on: ally_struck, if: {side: enemy, target: {hp_below: VIGIL_AT}, mana_ge: VIGIL_MANA, once: round},
   do: [{mana: -VIGIL_MANA}, {mend: [magic, VIGIL]}, {flag: dawn, if_style: dawn}]}
# styles
- {id: fire.faces,  owner: style:fire, on: hit, if: {reach: spell, face: [FIRE_FROM, FIRE_TO]}, do: [{status: burn, turns: skill:Fireball}]}
- {id: fire.spread, owner: style:fire, on: kill, if: {target: {status: burn}}, do: [{spread: burn}]}
- {id: fire.deed,   owner: may:fire,   on: kill, if: {element: fire}, do: [{deed: fire}]}
- {id: ice.hold,    owner: style:ice,  on: rolled_at, scope: foes, if: {self: {status: chill}}, do: [{dice: -1, for: self}, {small: 0}]}
- {id: ice.freeze,  owner: style:ice,  on: read, scope: foes, if: {self: {status: chill}, kept_le: ICE_LOSE}, do: [{lose_action: 1}]}
- {id: ice.faces,   owner: style:ice,  on: hit, if: {reach: spell, face: [ICE_FROM, ICE_TO]}, do: [{status: chill, turns: skill:Frost Bolt}]}
- {id: berserk.roll,owner: style:berserker, on: roll, do: [{dice: +1}]}
- {id: berserk.open,owner: style:berserker, on: rolled_at, if: {self: {hp_below: BERSERK_AT}}, do: [{dice: +1, for: attacker}]}
- {id: berserk.hard,owner: style:berserker, on: hit, if: {self: {hp_below: BERSERK_AT}}, do: [{mult: BERSERK}]}
- crusader.smite (above)
- {id: crusade.cover, owner: style:crusader, on: rolled_at, for: ally, if: {same_rank: 1, reach: [blade, arrow]}, do: [{armour: CRUSADE_COVER}]}
- {id: dawn.smite,  owner: style:dawn, on: roll, if: {flag: dawn, skill: [Smite]}, do: [{dice: +1}, {unflag: dawn}]}
- {id: warden,      owner: style:warden, mods: [{key: STEP_IN, set: 2}]}
- {id: jug.harden,  owner: style:juggernaut, on: struck, if: {degree: hit+}, do: [{stack: [jugh, JUG_MAX]}]}
- {id: jug.armour,  owner: style:juggernaut, on: rolled_at, if: {reach: [blade, arrow]}, do: [{armour: [JUG_ARMOUR, per_stack: jugh]}]}
# upgrades (rank r; "iii": rank III)
- {id: Kindle,      tag: fire,   mods: [{key: dmg@fire, add: 0.10}], iii: [{key: turns@Fireball+, add: 1}]}
- {id: Afterglow,   tag: arcane, mods: [{key: ECHO, add: 0.10}], iii: [{key: AFTERGLOW, add: -1}]}
- {id: Deep Well,   tag: arcane, mods: [{key: max_mana, mul_add: 0.15}]}
- {id: Riposte,     tag: guard,  mods: [{key: PAYBACK, add: 1}]}
- {id: Second Wind, tag: fury,   cap: 2, mods: [{key: POWER_USES, add: 1}]}
- {id: Thick Skin,  tag: guard,  mods: [{key: taken, add: -0.05}]}
# tricks
- {id: wild,   owner: trick:wild,   on: [roll, rolled_at], do: [{dice: +1, for: [self, attacker]}]}
- {id: pack,   owner: trick:pack,   on: roll, if: {same_rank_mate: 1}, do: [{dice: +1}]}
- {id: stands, owner: trick:stands, on: would_fall, if: {not: {any: [{element: [fire, light]}, {degree: crit}, {kept_ge: STAND}]}}, do: [{stand_at: 1}]}
- {id: numbs,  owner: trick:numbs,  on: hit, if: {skill: [Rend], degree: hit+, face_ge: rneed}, do: [{status: numb, turns: 1}]}
```

**What stays code:** the turn loop, the order roll and Speed; the die's reading (graze, crit face, a natural 20,
`CRIT_TOP`); flips and sidesteps (they are core rules); damage and traits; the AI's move pick; the Onrush's ask
(`Fight.Ask.ONRUSH`) and the flip ask; the Seer's placement, because it is a choice (`place()`: the hook gives
`camp: keep 2 dice`, and the choice stays a function); the simulated player's value of each option (it keeps
`attack_value`, but reads `expect()` through the hooks, so a new style needs no new valuation); `affixes`;
`the_fallen` (splitting). Anything with a loop over the whole field or a choice between options stays a named
function that a hook calls by id (`do: [{call: "seer.place"}]`), written in both languages. That should stay under
ten functions.

- **The first port (inside this item):** the interpreter on both sides with an empty registry, and one verb test per
  effect on loaded dice (`HooksTest` in Java, the same cases in `check_d20.py`, from one shared file
  `rules/content/cases.json`). Then the Juggernaut alone, which draws no die. The branches of its taken rule go
  (`Fight.java:787-788`, `Dice.java:218`, `rules_d20.py:589-590, 860-862`). Its two drafts that were left out (d4s,
  `JUG_DMG`: `rules_d20.py:688, 787`) stay as model code behind `HELD`; a draft that was left out is never put into
  content. The fixtures must stay identical.
- **Risk:** hook order against today's order inside `finish()`. Keep the `order` numbers equal to today's line order,
  and port one rule per commit.

## 6. Port the families one rule per commit (M, a little at a time)

Port in this order, by risk (no dice, then dice, then asks): brittle, juggernaut, crusader cover, warden, berserker,
fire faces and spread, ice, dawn, crusader smite, numbs, stands, wild, pack, step in, payback (it draws its own
roll), vigil, afterglow, grit, draw deep, daybreak, onrush. After each: `check_d20.py`, `export --check`,
`mvn -q test`. Delete the enum constants as their branches go (`UnitDef.Power/Reaction/Trick/Style` become id
strings validated against the content files at load). `Road.java:490-535`'s card lines come from each hook's `text`.
`Deck.POWER_PIECE` comes from a `picture` field.

- **Done when:** `command grep -c 'style ==' rules/rules_d20.py` is 0, and so is `Style\.[A-Z]` under `rules`.
- **Risk:** the log lines. `TextLog` must say what the model prints, so each verb owns its line template, defined
  once in `content/lines.json` and used by both.

## 7. Upgrades in data, then in Java (M)

- **Why:** Angel's call of Dec 13 (the d20 draft, "Spell upgrades"). Today they exist only in the model, as named
  reads.
- **Change:** rewrite `UPS` as `mods` and `iii` (above). `heal_mult`, `shield_mult`, `flow_mult` and the named
  `ur()` reads go. `fits()` reads which parameters a hook of this hero uses. Add the named set `SET=ups1` to the
  model with `UPGRADES=1`, and its tables. Then port the offer, `pick_ups` and the rank in `u.mods` to Java, take
  `UPGRADES` off `HELD`, and add fixtures under `rules/traces/ups1`.
- **Simulator:** `runs 1000` for coop and solo against the draft's measured 67.2 and 67.0. The same numbers must
  come back, roll for roll, before anything is retuned.
- **Risk:** medium. This is the first content Java gains through the system rather than by hand.

## 8. Subclasses as content (M)

- **Change:** each style gets a `trade` block (`lose`, `early`, `armour`, `react: null`, `flips`, `power: null`,
  `cover`) as `TRADE` has it. A subclass is chosen at the run's start from `profiles/<uuid>.json`; deeds are written
  to the profile at once (item 2). Take `TRADES` off `HELD`. Add `SET=subs1` fixtures.
- **Screen:** a pick before the first door (a Road step `START`), the card from `text`.
- **Risk:** the deed for an unlock must be logged and replayable. Keep deeds as `deed` effects, so the log has them.

## 9. Bosses with phases (L)

- **Change:** an `hp_below` trigger with a `phase` effect (a new AI list, enrage on or off, a status on its side, and
  a line). The Trork Chieftain's enrage at 0.5 becomes its first phase (the fixtures must stay identical). A boss
  that acts between turns is a `round_start` hook with `do: [{act: <move>}]`.
- **Stage:** a phase line is a banner cue in `StagePlayer`, one case written once for every boss.

## 10. The ten tests to add first

| # | Test | Holds |
|---|---|---|
| 1 | `ExportIsCurrentTest` + `check_d20` export check | committed data = the exporter's output (F1) |
| 2 | `OldSavesTest` with golden v1/v2 files | old saves load and play to the end |
| 3 | `SaveGrowthTest` | a save read with one more power, door or style in the enums; renamed skill through `renamed.json` |
| 4 | `TwoOfAClassTest` | two Tanks: each Step In fires (F3); two Mages keep their own upgrades |
| 5 | `BattleLifecycleTest` (a seam: `Battle` state machine without the store) | key, click and tick after `stop` do nothing (F6); one queued tick at most (F7) |
| 6 | `CommandPermissionTest` | `skip`, `look`, `stage set`, `check` need a permission (F5) |
| 7 | `HooksTest` from `content/cases.json`, the same cases run by `check_d20.py` | each verb, on loaded dice, the same on both sides |
| 8 | `ContentTest` | every id in content exists: skills, statuses, params in `D`, pictures in `kit.json`, a line template for each verb |
| 9 | `ArchTest` (ArchUnit; it appeared uncommitted tonight) | rules and stage import nothing of Hytale or world, read from compiled classes, so a fully qualified name in the code is caught too |
| 10 | `FxIdsTest` (extend `FxAssetsTest`) | every EntityEffect, ModelVFX and ParticleSpawner we write has an Id (Update 9) |

**Property tests (Hypothesis, model side; not jqwik):** random seeds, random parties of 1 to 4 classes with repeats,
random `KEY=value` within each key's range. The model and the Java simulator play `runlog 1` on each, and the two
outputs must be equal (`Sim runlog` and `run_log_d20.py` exist). Cap it at 50 cases a night: the model is slow. This
is the test that finds a rule written wrong in one language only when parties are unusual. Today's fixtures play
only `coop` and `solo`.

**Mutation testing (PIT):** once, on `dev.fragment.rpg.rules` with only the fast tests (`RulesTest`, `RunTest`,
`StylesTest`, `HooksTest`), to list the branches of `Fight.finish` and `Dice.rolled` that no hand test kills. The 50
traces kill most mutants but take minutes each, so exclude `TraceTest` and `TablesTest` from the PIT run. Run it again
after item 6. Fewer, generic verbs should leave fewer survivors. That it runs on Java 25 classes is not verified (the
tools tab says the same).

## 11. Hardening for four players (S each)

- F5: `requirePermission("fragment.rpg.admin")` on skip, look, stage set, stage save and check. Speed and calm move
  into a per-player map.
- F6: `Input.key` returns unless the state is `CHOOSING`. Every `world.execute` lambda in `RpgPlugin` begins with
  `if (b.state == DONE) return;`.
- F7: an `AtomicBoolean ticking` per battle.
- F8: an arena registry. A new fight's box must not cross a running one's, or the fight is refused with a line.
- F11: click logging behind `-Dfragment.verbose`.

## 12. Update 9 (S, before the update lands)

- Put a JDK 27 in the cloud workspace beside 25. Run `mvn -o test` on 27 now, against 0.8.1, to see that Maven,
  surefire and Gson behave.
- When the server jar moves: `javap -v` its class major version. If it is 71, build on JDK 27 with `release` 25,
  rerun `UiMarkupTest`, `javap -public` the classes `Compat` reflects on, and add `FxIdsTest`.
- Cache the server jar's version in `~/.m2` and note in `tech-notes.md` that a fresh clone needs a version the
  repository still lists.

## Order at a glance

0 → 1 → 2 → 3 → 11 (all S, in two or three sittings) → 4 → 5 → 6 (rule by rule) → 7 → 8 → 9. Items 12 and 10's
tests 1 to 6 go in as soon as their item is touched. Nothing new (a class, a subclass, an upgrade) should be added
before item 5's first port has kept the fixtures identical.
