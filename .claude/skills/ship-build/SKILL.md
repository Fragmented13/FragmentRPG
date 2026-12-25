---
name: ship-build
description: Use when a FragmentRPG build is ready to leave the workspace for Angel's PC. Covers the version bump in three files, tests, packaging, the validation boot and the full boot in the PC's VM, staging under a new file name, the hash check, and the install with every world closed.
---

# Ship a build

A build goes to Angel's PC only after it passed here and booted there. Do the steps in order. Stop at the first
that fails and mend its cause, never the check. `reference.md` beside this file has the standing text behind each step.

1. **Version.** Bump it in `pom.xml`, `src/main/resources/manifest.json` and `RpgPlugin.VERSION` together.
2. **Tests.** `mvn -q test` (all of them, about a minute). If a rule or a number changed: `python3 tools/check_d20.py`
   from `rules/`. Both read green from their own output in this session.
   `python3 tools/new_to_client.py` lists what in the pack his client has never read from us (beside the build he has seen, named in `docs/status.md`,
   and beside the fishing game). In the `.ui` files that must be nothing, or a construct tried in his game first; the rest goes into the first-boot page.
3. **Package.** Move `target/classes` aside first, always (Maven keeps what was there: on Dec 22, 190 files of older builds
   would have gone out with 0.8.0).
   `mvn -q -DskipTests package` writes `target/FragmentRPG-<version>.jar`. Note its sha256.
   Then boot it here: `python3 tools/boot/boot_here.py pack --jar target/FragmentRPG-<version>.jar` must say 0 faults and
   exit 0, `forms` 92 of 92, `film` (the enemies' takes) and `journey --until 3.1.1 --limit 2400` must end with 0 lines that speak of a fault;
   when the road, the saves or what is given back to a player changed, `trial` as well (all of them take about two hours; `trial crash+quit` the first). These boots stand
   ours on stand-ins: a wrong name of the game's passes them, so steps 7 and 8 stay.
4. **Is the PC there?** `get_device_info`. No answer: stop, say the build is not staged, and write that into
   `docs/status.md`.
5. **The VM's tools.** The VM's home can be new for a session. It needs a JDK 25 under `~/jdk/`, a copy of the
   server jar at `~/game/HytaleServer.jar`, `~/game/Assets.zip` (a link to the install's:
   `~/mnt/Hytale/install/release/package/game/latest/Assets.zip`) and `~/val/ext`. Make what is missing. Fetching
   anything into the VM needs Angel's word, unless he gave it for the session.
6. **Stage.** Copy the jar to `/mnt/user-data/outputs/FragmentRPG-<version>-<letter>.jar` and `device_commit_files`
   it to `UserData/FragmentDev/` under a name never used before (a reused name sends the old bytes). A jar over
   about 16 MB goes as what differs from the last one that lies there: `python3 tools/jardelta.py make <the last jar> <the new jar> x.delta` here, `apply` on the
   device (a copy of the script lies in `FragmentDev/`); the jar comes out byte for byte the same (1.5 MB for 41 on Dec 24). Without an earlier jar there: `split -b 6m`, one part a
   call, `cat` on the device. Check the sha256 on the device.
7. **Validation boot**, in the VM:
   `cd ~/val && mkdir -p ext ext_old && mv ext/*.jar ext_old/ 2>/dev/null; cp ~/mnt/Hytale/UserData/FragmentDev/<jar> ext/ && timeout 170 ~/jdk/<jdk>/bin/java -jar ~/game/HytaleServer.jar --bare --disable-sentry --disable-file-watcher --assets ~/game/Assets.zip --mods ./ext --validate-assets --shutdown-after-validate > val.log 2>&1; echo "exit $?"`
   Exit 0 or 124 with no `FAIL` line and no error naming Fragment is a pass. Exit 6 on FAIL lines that name only
   the game's own assets under a `ZipException` is a bad read through the mount: read that entry with `zipfile`,
   boot again.
8. **Full boot on a copy of a world.** Copy `Saves/RPGTEST/{config.json,permissions.json,bans.json,universe,mods}`
   to `~/val/bootcopy` and, from there:
   `timeout 160 ~/jdk/<jdk>/bin/java -Xms768M -jar ~/game/HytaleServer.jar --assets ~/game/Assets.zip --mods ~/val/ext --auth-mode offline --bind localhost:5599 --disable-sentry --disable-file-watcher --boot-command stop > boot.log 2>&1; echo "exit $?"`
   Exit 0, with `Loaded pack: Fragment:RPG`, the plugin's own start line, `Enabled plugin Fragment:RPG` and
   `Shutdown completed!` in the log. Never with `--singleplayer`. Remove the copy's `universe` afterwards, and the
   `zipfstmp*.tmp` files each boot leaves in `~/game`.
9. **Install** (no question needed since Dec 12). Only with every world closed: the newest
   `UserData/Saves/<world>/logs/*_server.log` ends with "Shutdown completed!" or "Removing world". Move the old jar
   from `UserData/Mods/` to `UserData/FragmentDev/old_versions/`, copy the new one in as `FragmentRPG-<version>.jar`.
10. **Say what went in.** In the chat, the build log and `docs/status.md`: the version, the hash, what booted,
    what was seen in his game and what was not.

A build that changes what the client parses (a `.ui` file, a HUD property not yet proven, a new kind of asset) and
has not been seen in his game is staged and not installed, unless he said otherwise for the session. The boots turn
every mod on, so they cannot show that a world skips the mod: a world loads only the mods ticked in its own list.
