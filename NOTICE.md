# Notices

**pixelfx.** Four flipbook textures in `assets/Common/Particles/FragmentRPG/` (`Trial_FrostBurst.png`,
`Trial_IceSpikes.png`, `Trial_Claw.png`, `Trial_Slash.png`) are frames rendered with pixelfx
(https://github.com/patch-gg/pixelfx, MIT License) from its effects `impacts/crit-hit`, `ice/ice-spikes`,
`melee/claw-swipe` and `melee/sword-slash`, in palettes of ours, and cut to Hytale's flipbook layout by
`tools/fx_rpg.py`. Those four effects say at the top of their files that they adapt Sprite Fusion's open-source
pixel art VFX (https://www.spritefusion.com/pixel-art-vfx), Copyright (c) 2026 Hugo Duprez, MIT License. No pixelfx
code is in this repository.

The same frames are also in three model textures under `assets/Common/Items/FragmentRPG/Props/`, put there by
`design/render/prop3.py`: `Ice_Impact_Texture.png` (`Trial_FrostBurst`'s first eight; a fight plays it since
0.1.17), `Claw_Swipe_Texture.png` (`Trial_Claw`'s sixteen; a fight plays it since 0.1.17) and
`Blade_Slash_Texture.png` (`Trial_Slash`'s sixteen; a trial in 0.1.26 as `Trial_Blade_Slash_Texture.png`, the same
bytes; a fight plays it since 0.1.27). The same licences and credits apply.

The other flipbooks there (`Trial_Bite.png`, `Trial_FireBurst.png`, `Trial_ArrowHit.png`, `Trial_ArcaneHit.png`) and
their model textures are drawn by `tools/fx_rpg.py` itself, pixel by pixel, and are this project's own.
