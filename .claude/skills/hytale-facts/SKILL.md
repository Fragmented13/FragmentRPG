---
name: hytale-facts
description: Use before any Hytale API name, asset key, .ui property, clip or sound name is written into FragmentRPG, and after every game update. Says where each kind of fact is read (the server jar by javap, the sources jar, Assets.zip, Hypixel's docs and UI reference) and where it is written down.
---

# A fact about Hytale

Never guess a name. Read it, then write it into `docs/tech-notes.md` with the game version it was read from.
`reference.md` beside this file has the standing rules; the tech notes' section "Hytale's own sources and docs"
has what was found on 2026-12-16.

| What | Where it is read | Proof |
| --- | --- | --- |
| A class, method or field of the server | The sources jar beside the server jar (`com.hypixel.hytale:Server:<version>:sources`, from Update 8 on) for names and comments; docs.hytale.com `/api/` | `javap -cp <the server jar we build against> -public <class>` |
| An asset type's fields and defaults | docs.hytale.com `/assets/`; a vanilla asset of that type in Assets.zip | A validation boot with no FAIL |
| A vanilla asset, clip, sound or model name | Assets.zip on the PC, in place, with Python's `zipfile` in the VM | The entry itself |
| A `.ui` element, property or event | Hypixel's Custom UI reference in the repository HytaleModding/site (`content/docs/en/official-documentation/custom-ui/type-documentation`) | Check 11 in his game: one untried construct a trial, Angel told first |
| What changed in an update | hytale.com/news patch notes ("For Plugin Developers") | `tools/game_names.py` in the VM, then both boots |

- The sources jar, the server jar and anything out of Assets.zip are Hytale's files: read them, never commit them
  or text out of them. Names read from the game are facts and may be written down.
- The docs say what exists, not what the client accepts in a HUD. A property the client will not take drops the
  player from the world, so an untried construct goes into no `.ui` file and no fight before check 11.
- A new creature needs its box in `clips.json` (`~/bounds.py` in the VM reads a `.blockymodel`'s rest pose) and its
  head square in `look.json` `kit.heads`.
- After a game update: set the new Server version in the pom, run `tools/game_names.py` in the VM, read the patch
  notes for what broke, then the boots (the `ship-build` skill). Update 9 runs the server on Java 27.
