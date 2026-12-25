# r3-sounds: what another programmer needs

| A new thing | Where its sound goes |
|---|---|
| a boss's fall, or any beat of a boss's scene | `moments.json`: a word under `sounds`, a beat `{"at", "do": "sound", "as": word}`. A word that `look.json` sounds.mix.scenes does not have, and that names one of ours, is as loud as its event was made (`SoundBook.moment`) |
| a boss's last cry | the word `dies` in his `sounds`, and a beat in his own fall. In a fall that begins with `clean` the cry of his body (clips.json `down`) is not heard (`SoundSheet.ownFall`), nor the thud of a body (`StagePlayer.down`) |
| what flies from one to another, small (MOTE) | `look.json` sounds.motes, by the mote's word |
| what the ground becomes (GROUND lay) | sounds.lays, by the look's word: said only where no blow, no scene and no word of the form's own says it |
| what an evolution shoots that is no body of `casts` | sounds.shots, by its word in forms.json |
| what a won fight gives | sounds.spoils, by the piece (`Loot_...`) |
| a new person of the band | sounds.tones (how far their cry is from the shared one, semitones) and sounds.speaks (their small note before a line, on D F G A C). SoundTest names who is missing |

- Recipes: `tools/sfx_recipes7.py`, tables `FALLS` and `REST` at its end; `sfx_rpg.py` reads both. **`mix()` brings each part to one loudness first: in a loop `y = mix(d, (y, 0, 0), (part, ...))` every turn takes the earlier parts down again.** Lay many parts with `put(buffer, peak(x), at, db(level))` and mix the buffer once.
- A film's data (`reel.sh`) now has `sounds`: at (the clock its frames have as `ms`), event, volume, pitch, why. `work/film.py` lays them under a film without drawing it again; `work/heard.py` says of each sound whether it stands over the others; `work/beats.py` when each block of a picture comes down;
  `work/Silent.java` what whole journeys show without a sound; `work/page.py` the page.
- A piece's frame f in a scene whose first 500 ms run at 0.4: f x 41.67 ms up to 12, then f x 16.67 + 300.
