# Notices

**pixelfx.** The three trial flipbook textures in `assets/Common/Particles/FragmentRPG/` (`Trial_FrostBurst.png`,
`Trial_IceSpikes.png`, `Trial_Claw.png`) are frames rendered with pixelfx (https://github.com/patch-gg/pixelfx, MIT
License) from its effects `impacts/crit-hit`, `ice/ice-spikes` and `melee/claw-swipe`, and cut to Hytale's flipbook
layout by `tools/fx_rpg.py`. Those three effects say at the top of their files that they adapt Sprite Fusion's
open-source pixel art VFX (https://www.spritefusion.com/pixel-art-vfx), Copyright (c) 2026 Hugo Duprez, MIT License.
They are trials: `/rpg check 9 Rpg_Trial_FrostBurst` shows one, and no fight plays them. No pixelfx code is in this
repository. The same frames of two of them are also in two model textures,
`assets/Common/Items/FragmentRPG/Props/Impact_Texture.png` (`Trial_FrostBurst`'s first eight) and `Slash_Texture.png`
(`Trial_Claw`'s sixteen), put there by `design/render/prop3.py`; the same licences and credits apply.
