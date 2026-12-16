# Sources (presentation lane, Dec 16, 2026)

## Hytale (read in place; names only quoted)
- https://maven.hytale.com/release/com/hypixel/hytale/Server/0.8.1/Server-0.8.1-sources.jar : fetched with curl into `ref/` (not committed anywhere). Gave the camera sequences (`server.core.modules.camera.CameraSequenceBuilder`, `CameraKeyframeBuilder`, `protocol.CameraSequenceFlags`, `EasingType`, packet `PlayCameraSequence`), the boss bar, titles, nameplate colours, ModelVFX and EntityEffect fields, camera shake assets, `UpdateBlockDamage`, `CancelParticleSystems`, weather, sun, post FX and audio packets, `ParticleUtil`, `Trail`, `EntityVisibilityFilter`, `NotificationUtil`.
- `~/.m2/repository/com/hypixel/hytale/Server/0.8.1/Server-0.8.1.jar` with `javap -public`: confirmed `CameraSequenceBuilder`, `CameraKeyframeBuilder`, `AnimationUtils` and `ParticleUtil` signatures in 0.8.1.
- `/home/claude/research-2026-12-15/_verify/HytaleModding__site/content/docs/en/official-documentation/custom-ui/type-documentation/elements/{sprite,progressbar,circularprogressbar}.md` (Hypixel's text): the properties of Sprite, ProgressBar and CircularProgressBar.

## Our own files (read only)
- `/home/claude/fragmentrpg/docs/design/motion-vfx-gui.md`: the bar, the timings, the weights and stops, what was tried and not built.
- `/home/claude/fragmentrpg/docs/tech-notes.md`: Update 8 levers, engine levers for P3, clips, light and time, the Update 8 and 9 notes, "Not verified yet".
- `/home/claude/fragmentrpg/docs/build-log.md` (lines 1815-1830, 2375-2400): Angel's Nov 29 answer on the die, and the dice boards.
- `/home/claude/fragmentrpg/docs/design/d20-draft.md` (line 94): "a quick roll" row.
- `/home/claude/fragmentrpg/.claude/skills/{new-hit-effect,stage-and-camera,fight-interface}/SKILL.md`.
- `/home/claude/fragmentrpg/src/main/resources/rpg/{actions,look,clips,classes,skills,creatures}.json`: every number of ours quoted.
- `/home/claude/fragmentrpg/src/main/java/dev/fragment/rpg/{stage/Cue.java,world/*}`: cue kinds; grep showed no EventTitle, BossBar, setColor, CameraShake or Hytale Trail in use.
- `/home/claude/research-2026-12-15/{ui-feel,hytale,art}/REPORT.md`: built on, not repeated.

## Web (read with WebFetch before the coordinator's note to stop using it; none fetched after)
- https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3 : 340 ms signal plus attack, 2-4 active frames, 240 ms bait, 170 ms end pose, ~100 ms perception.
- https://www.gamedeveloper.com/design/what-works-and-doesn-t-work-about-baldur-s-gate-3-s-use-of-d-d-systems : dialogue rolls on a big screen; combat rolls "near-invisible"; dice sound can distract.
- https://mobilesyrup.com/2025/11/27/clair-obscur-expedition-33-devs-combat-hard-juicy/ : Expedition 33 uses time dilation, focal length, shakes, camera moves; victory freeze frame; readability fixed after playtests.
- https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games : anticipation, follow-through, plusing, held poses; no frame numbers.
- https://gamedeveloper.com/design/learn-how-to-make-turn-based-battles-from-persona-5 : One More, All-Out Attack, baton pass; no timings.
- https://gamesradar.com/honkai-star-rails-best-dps-does-so-much-damage-that-shes-damaging-players-eyeballs-so-her-animations-getting-nerfed : Seele's ultimate flashes "hurts my eyes"; a setting promised; no durations.
- https://www.nintendolife.com/news/2022/07/sea-of-stars-shares-in-depth-look-at-chrono-trigger-inspired-combat : timed hits and enemy "locks" broken by weakness types.

## Tried and refused
- https://amara.org/subtitles/wIZbgZ3Jyy5D/en/1/download/The%20Overwhelming%20Style%20of%20Persona%205s%20All-Out%20Attacks.en.txt : 403 (curl). Not verified.

## Found in searches, not opened (not verified)
- Octopath Traveler 2, Chained Echoes, Darkest Dungeon 2, Battle Chasers, Slay the Spire 2: no page opened tonight; claims about them come only from last night's `ui-feel` report.
- https://www.unrealengine.com/en-US/developer-interviews/inside-the-development-journey-of-clair-obscur-expedition-33 , https://news.xbox.com/en-us/2024/08/28/clair-obscur-expedition-33-combat-breakdown-preview/ , https://www.godisageek.com/2023/10/interview-with-sea-of-stars-creative-director-thierry-boulanger/ , https://critpoints.net/2023/02/20/frame-data-patterns-that-game-designers-should-know

## Red flags
- None found: no page or file told an agent to do anything.
