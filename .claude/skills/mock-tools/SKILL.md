---
name: mock-tools
description: Use when a mock, board, render or kit picture is made for FragmentRPG with the scripts under design/ (motion.py, stage3.py, hud3.py, brush3.py, paint3.py, vfx3.py, prop3.py, bust3.py, dice3.py, screen3.py, kit3.py, real3.py). Says what each script draws, where it writes, and what may leave the workspace.
---

# The mockup and render tools

`reference.md` beside this file lists every script, what it draws and its arguments, word for word as CLAUDE.md
had it.

- The scripts use absolute paths. Link them once: `ln -sfn "$PWD/design/render" /home/claude/render && ln -sfn
  "$PWD/design/mockups" /home/claude/rpg-mockups` (only where those two do not exist yet).
- Drawings and mocks use original stand-in creatures, never Hytale's own art. A proof laid over frames of Angel's
  game (`real3.py`) lives in a folder outside the repository and never goes on the canvas.
- Any model or texture starts from the craft copied from the fishing project (`sculpt.py`, `mat3.py`, `paint.py`:
  light baked from 3D into hue-shifted ramps; never flat fills, never grain).
- A mock or a doc that names a number takes it from the model (`rules_d20.py`), never from memory. A layout's sizes
  are read off the script's own output before they are said.
- Angel reads on a phone: a board for him is tall, with large type, and goes to him as a picture in the chat.
