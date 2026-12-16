# Hytale's names, files and formats: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- Never guess a Hytale API name. Check it with `javap` on the server jar and note it in `docs/tech-notes.md` with the
  version it was read from.
- Never commit Hytale's own files (anything out of Assets.zip, the server jar), downloaded reference pictures, jars or
  generated output. Clip and file names read from the game are facts and may be written down.
- Drawings and mocks use original stand-in creatures, never Hytale's own art.
- Read vanilla assets in place with Python's `zipfile`. Never copy them into this repository.
- A new creature needs its box in `clips.json` (`~/bounds.py` in the VM reads a `.blockymodel`'s rest pose) and, for
  its head in the turn order, its square in `look.json` `kit.heads`.
