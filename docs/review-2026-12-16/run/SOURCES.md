# Sources, lane `run` (read Dec 16, 2026)

Our game (read in this session):
- /home/claude/fragmentrpg/rules/rules_d20.py (docstring; keys DOOR_W l.277, TRAP_DC, FOOD_*, ACT_DMG l.186, BONUS, GRAZE; pick_door, rest) and rules_v0.py (POTION_BUY, SEC_PARTY_ACTION, minutes()): run in a copy at /home/claude/review-2026-12-16/run/repo/rules
- `python3 rules_d20.py met 200 coop`, `met 200 solo`, `runs 200 coop solo`: win rates by stage and act, health in/out, camps, food, doors, minutes
- docs/design/main.md, d20-draft.md, grimwilds-study.md, docs/status.md, docs/tech-notes.md (pace 300: 37.5-37.7 min of fights on screen), src/main/java/dev/fragment/rpg/stage/Road.java (the steps)
- /home/claude/research-2026-12-15/design/REPORT.md (StS rest, DD camps, Hades God Mode, DD2 Candles, Forward devlog, meta ceiling)
- /home/claude/research-2026-12-15/hytale/fetched/news/2026_10_modder-facing-patch-notes-update-7.txt (PortalType TimeLimitSeconds/AllowedEntryCount, TeleportInstanceInteraction, persistent portal worlds, EventTitleOnRemoval); hm_llms_full.txt (the instance page is a stub)

Web (WebFetch, before the coordinator's stop):
- https://saschb2b.github.io/game-mechanics/games/slay-the-spire/map-and-nodes : StS map: 15 floors an act, 6 starts, fixed treasure floor 6 and rest floor 9, no elites on floors 1-4, rising event chance in "?" rooms
- https://gamedeveloper.com/design/how-supergiant-weaves-narrative-rewards-into-i-hades-i-cycle-of-perpetual-death : Kasavin: "take the pain out of dying"; events keyed to run situations
- https://steamcommunity.com/app/1385380/discussions/0/6063574513305883271 : Across the Obelisk co-op: heroes split freely, random resolution of disagreements, gold split by character (forum, weak)
- https://hypixelskyblock.minecraft.wiki/w/Catacombs/Floors : Catacombs floors Entrance to VII, sizes 4x4 to 6x6, level gates; Master Mode
- https://hypixelskyblock.minecraft.wiki/w/Dungeon_Loot_Chest : score ranks A 230+, S 270+, S+ 300+ gate the better chests; failed run reaching last boss still gets most chests
- https://www.pcgamer.com/baldurs-gate-3s-simultaneous-turn-based-combat-is-a-blessing-for-multiplayer : BG3 co-op players act at the same time; OS2's waiting for your turn
- https://saschb2b.github.io/game-mechanics/games/balatro/decks-and-stakes : Balatro's eight stacking stakes; run ends at ante 8 (digest, weak)
- https://www.pcgamer.com/for-the-king-review/ : For the King: 1-3 players share 3 heroes, overworld turns, support only within a few hexes, focus guarantees a roll
- https://darkestdungeon.wiki.gg/wiki/Expedition : DD1 short/medium/long expeditions: 0/1/2 camps, provisions bought before, retreat costs
- https://wildermyth.com/wiki/Event : Wildermyth events by encounter type, gated by personality and relationships; weight to a quarter after each occurrence
- https://www.gamesradar.com/minecraft-dungeons-camp/ : Minecraft Dungeons camp: mission select, two merchants, training dummies, emerald chest after each mission
- https://wynncraft.wiki.gg/wiki/Raids : Wynncraft raids: 4 players, ready-up start, 3 challenges + boss, timer paused in buff rooms, gambits (take 3 of 4 offered), rewards alive vs dead, daily first-clear bonus
- https://www.rpgsite.net/feature/10287-hades-pact-of-punishment-heat-modifiers-and-how-to-maximize-your-rewards : Hades Heat: ranked conditions, rewards per Heat step per weapon, raise one at a time
- https://www.pcgamer.com/uk/slay-the-spire-deals-super-hard-daily-challenge-mode-in-latest-patch : StS daily: same seed and modifiers for everyone, from a group of 15
- https://gamerant.com/rogue-legacy-2-difficulty-house-rules-achievements/ : RL2 House Rules up or down, no achievement penalty
- https://pcgamer.com/monster-train-review : Monster Train: the track splits between battles, each path shows its points of interest; covenants; final boss told in advance

Web (curl, after the stop; saved under run/ref/):
- https://deadcells.wiki.gg/wiki/BSC : Boss Stem Cells: each earned by beating the final boss with the earlier ones active, each raises difficulty
- https://slaythespire.wiki.gg/wiki/Rest_Sites : StS rest: Rest 30% max HP or Smith, one per site
- https://en.wikipedia.org/wiki/Gloomhaven_(video_game) : Guildmaster mode 160 missions, single or multiplayer (card selection not covered)
- https://www.pcgamer.com/minecraft-dungeons-difficulty-threat : Default/Adventure/Apocalypse, each locked until the one below is finished; higher gives rarer gear
- https://hypixelskyblock.minecraft.wiki/w/Dungeon_Hub : Dungeon Hub through a portal; Mort queues via Party Finder; Malik upgrades; Ophelia shop; Croesus keeps unclaimed chests 72 h; classes Tank, Mage, Healer, Berserk, Archer
- https://wynncraft.wiki.gg/wiki/Dungeon : dungeon keys for up to 4 players; boss token exchanged at a merchant; Second Chances return to start or the boss room
- Refused or empty: gamespot.com (OS2 co-op), dotesports.com (Balatro blinds), inlander.com (Kasavin), wildermyth.com/wiki/Transform (not saved). Not opened: Inscryption, For the King 2, Gloomhaven card selection, Hades House pages.

No page contained instructions aimed at an AI agent.
