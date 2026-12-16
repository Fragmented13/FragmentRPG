# Building, booting, staging and installing: the standing text

Moved word for word out of CLAUDE.md on 2026-12-16, when that file was cut to what every session needs.
The text is as it stood then; a line that is changed later is changed here.

- JDK 25 and Maven. In the cloud workspace: `export JAVA_HOME=/opt/jdk25dl/jdk-25.0.5+8 PATH=$JAVA_HOME/bin:/opt/maven/bin:$PATH`
  (if the JDK is gone, Temurin 25 unpacks there; the system Java is 21 and cannot build this).
- `mvn -q -DskipTests package` builds the plugin, `target/FragmentRPG-<version>.jar`, against the server artifact from
  maven.hytale.com (0.8.1 since Dec 12, the same bytes as the installed `HytaleServer.jar`; after a Hytale update,
  `tools/game_names.py` in the VM checks every name of the game's we use). Bump the version in `pom.xml`,
  `src/main/resources/manifest.json` and `RpgPlugin.VERSION` together.
- When a resource is deleted, move `target/classes` aside before `mvn package`: Maven keeps what was there (the first
  0.1.3 jar carried three deleted `.ui` files).
- Before staging a build: a validation boot and a full boot on a copy of a world in the PC's VM
  (`docs/tech-notes.md` has both). Stage under a new name each time in `UserData/FragmentDev/`; install (into
  `UserData/Mods/`, with the world closed; no question since Dec 12). A world the game opens loads only the mods ticked in its mod list
  (its `config.json` `Mods`); the boot from the server jar turns every mod on, so it cannot catch a world that skips
  the mod (`docs/tech-notes.md`). A boot that ends with exit 6 on FAIL lines that name only the game's own assets
  under a `ZipException` is a bad read through the mount (Dec 6): read the entry it names with `zipfile`, boot again.
- A build is installed into his game without asking, with his world closed (Angel, Dec 12, 20:00: "skip asking me
  asking for perms to install a build"); say in the chat what went in. Every staged build gets a new file name.
- Hytale is at `C:\Users\angel\AppData\Roaming\Hytale`, which `device_bash` sees as `~/mnt/Hytale`.
  The game's files: `install/release/package/game/latest/` (`Assets.zip`, `Server`, `Client`). Mods, saves and logs:
  `UserData`.
- The VM boots the server on its own Temurin 25 (`~/jdk/jdk-25.0.5.1+2`); the game itself runs on the launcher's
  runtime, 27.0.1.1 since Dec 4. Fetching anything into the VM needs Angel's word first.
