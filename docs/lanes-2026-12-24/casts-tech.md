# Facts for the tech notes (lane y1-casts, Dec 24, 2026; Hytale 0.8.3; nothing here was seen in the game yet)

- **A model asset can carry its own particles and its own lamp**, the client keeps both on the entity: `"Particles": [{"SystemId", "TargetNodeName"}]` and `"Light": {"Color", "Radius"}` in `Server/Models/*.json` (as the Fire Hawk has since Dec 23). A trail costs no
  runner and no packet: the bolt is one entity, whatever it leaves behind it.
- **A trail that is only there in flight**: the node the particles hang on (`Wake`) waits 420 texels under the floor and only the clip `Fly` lifts it. The same for what must not be seen before its clip starts (`Lift`).
- **The same entity from the hand to the mark**: a wind-up spawns it, `Fly` is a clip change on it and it is moved each tick (`FormCue.show`), so no second model pops in where the bolt sets out.
- **`HeroKneel`** (one knee on the ground, a loop of 1.0 s) is a clip of the game's player; our item set has it as `Rpg_Band:HeroKneel`, so it plays on the band and on the player's own hero alike (`clips.json`, `player.clips.kneel`).
- **The fight's eye sees the band from its RIGHT side** and the enemies from their left (the page of this lane said the band's left). A flat drawing that has a front and a back therefore comes twice, mirrored (`Model.pair` in casts6.py: `name`, `name_o`); what is in
  blocks comes once.
- Light that is painted on a block turns with it: what tumbles (a stone, a bomb) has less of it painted in (`form` 0.20 for 0.34) or its lit side flies underneath.
- A near-white texel of a fullbright shape blooms: ice, light and silk must stay in the middle of their ramp and keep white for edges, or they are a white spot at fight size.
