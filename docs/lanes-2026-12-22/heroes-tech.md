# New Hytale facts from the heroes lane (Dec 21, 2026)

Read in the 0.8.3 server sources and Assets.zip, unless a line says otherwise. "Drawn" means seen in my own renderer in the VM (the game's
models, textures and clips put together by a script), not in the game.

## A person as an NPC: two ways
- **By model asset (the way taken).** `Server/Models/Instances/Forgotten_Temple/Temple_Mithril_Guard.json` is a human in plate:
  `"Parent": "Player"`, a body texture, `"GradientSet": "Skin"` with a `GradientId` (the skin tone), and `DefaultAttachments`: face, mouth, ears,
  eyes, eyebrows, trousers and the four mithril armour models. A child's `DefaultAttachments` replace its parent's whole list; its `AnimationSets`
  are added to its parent's. Attachments may come from Characters, NPC, Items, Cosmetics, Resources; clips from Characters, NPC, Equipment, VFX, Items.
- **By skin.** `CosmeticsModule.get().createModel(PlayerSkin)` for the model and `new PlayerSkinComponent(skin)` on the entity, as the game's own
  `/npc spawn <role> --randomModel` does. `PlayerSkin` has 20 text fields written `Id.Colour[.Variant]`; face, ears and mouth are plain ids; bodyCharacteristic,
  underwear, face, ears, mouth and eyes are required. The server does not check that the player owns a part. This is the way an absent
  friend's hero could wear that friend's own face.
- A player's own look comes back as `PlayerUtil.resetPlayerModel` does it: `setNetworkOutdated()` on the skin component, then
  `new ModelComponent(createModel(skin))`. `/model set` only puts a ModelComponent on the player.
- Character creator parts with `Entitlements` lacking `game.base` are locked (editions, events). None of ours is.
- `Items/Back/` holds capes and a quiver as models of their own (Cape_Long, Cape_Borean, Cape_Raven, Cape_Short, FurCape, Quiver).

## Attachments
- A root node marked `isPiece: true` with a body node's name (Head, Chest, R-Attachment) hangs from that node and takes its shape's offset.
- An item's model has `R-Attachment` or `L-Attachment` as its root (bow and shield left; sword, axe, staff right).
- Cloth moves by joint name: 543 of 1,398 third-person clips key `Cape1`, `Cape2`, `Cape3`; skirts have `Front/Back_Cloth_1/2`, `L/R_Side_Cloth_1/2`.
- Cape_Long's texture is 96 by 96; the places its faces take texels from are `CAPE_UV` in `design/render/gear3.py`.

## Hands
- Role fields: `HotbarItems`, `OffHandItems` with `OffHandSlots: 1` and `DefaultOffHandSlot: 0`, `Armor` (as `Test_Combat_Knight` has them).
  `InventorySystems.SyncEquipmentSystem` sends what is held and worn for any visible entity.
- **An NPC that holds an item stands in that item set's Idle**, not in its model's own (drawn, and compared with the Dec 21 film of the
  Skeleton_Fighter stand-in: it is `Sword:Idle`).

## Clips a person can play
- The player model has Hurt (4 variants), HurtBurn, HurtFall, Death (two: Death falls on its face, Death2 on its back), Sleep (on its back), Sit,
  SitGround, IdlePassive (19 blinks and looks). No Alerted, no heavy hurt.
- The skeleton's `Hurt_Heavy` to `Hurt_Heavy4`, the Trork's `Kneel`, `Kneel_Staff`, `KnockedOut`, `KnockedOut_Wake`, and `NPC/Human/Animations/*` read right on the
  player's body (drawn). `Characters/Animations/Default/Wake` stands a lying person up in 120 frames.
- The battleaxe set's swings read right with a longsword in the hands too (drawn).
- A set in our own model asset can retime a clip: `Speed`, `Looping`, `BlendingDuration`, `SoundEventId` per animation.
- Lengths and moments of contact of 264 clips: `CONTACT.tsv` here (measured on the clips).

## Proven on a real server (0.8.3, in the VM, a copy of RPGTEST, a throwaway plugin beside ours; no client)
- A role of ours (`Type: Generic`, no mind, `Appearance` a model asset of ours) comes in by `NPCPlugin.spawnNPC`. Each of the ten had its own model id, scale, 10 to
  13 attachments, its skin tone, 121 animation sets (the player's 106 and our 15) and the right items in both hands
  (`InventoryUtils.createEquipmentUpdate`: `rightHandItemId`, `leftHandItemId`).
- `spawnNPC` with a role that does not exist gives null and no exception.
- An item of ours with `"Parent": "Template_Weapon_Shield"` and our own model works as an off-hand item (`Rpg_Shield_Daisy`).
- A model attachment may take the game's model with a texture of ours (`Items/Back/Cape_Long.blockymodel` with `NPC/FragmentRPG/Heroes/WatchCape.png`);
  the validation boot takes it. How it looks was only drawn.

## Pieces worth knowing
- `Weapon_Shield_Scrap` is a small door with a heart cut in it, `Weapon_Shield_Praetorian` a door as tall as a person, `Weapon_Staff_Scrap_Lightbulb` a stick with a lamp.
- The game has no leather apron, no iron brimmed hat and no round shield among what a person can wear or hold.
- Hair that stays under a hat is one of `GenericShort`, `GenericMedium`, `GenericLong`, `GenericPuffy`.
- `HeadAccessory`, tints and so on: `tools/heroes_rpg.py read <Assets.zip>` names every piece or tint that is not there, with the tints there are.
