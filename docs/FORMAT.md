# score.txt: writing out a printed score

One block per measure, one line per staff, so each line can be compared with the page. See `scores/bach-anh-132/score.txt`.

**Header:** `title`, `composer`, `source` (edition, place, year), `licence` are required. Also `catalogue`, `collection`, `source-url`, `fingering` (whose), `trills: from above`, `meter: 3/4`, `key: -1` (sharps +, flats -), `tempo` (quarter notes per minute), `systems: 1 9` (measures that begin a printed line), `staff R: Right hand, treble`, `staff L: Left hand, bass`.

**Measure:** `=9 |:` with any of `|:` `:|` `||` `[1` `[2` (ending), `meter:2/4`, `key:2`, `tempo:80`, `len:1` (a pickup of one quarter). Two endings of measure 8 are written `=8 [1 :|` and `=8 [2`. `dacapo` on the last measure goes back to the beginning, without repeats, up to the measure marked `fine`.

**Notes:** length letter `w h q e s t x` (whole to 64th), dots, then notes with their sounding name: `qC#4`, `q.Bb3`. Always write the accidental that sounds, also when it is in the key signature. Chord: `qC4E4G4`. Rest: `qr`; whole measure `R`. A rest that is not printed (a second voice that enters late): `qz`. Force a printed natural: `qBn4`.
- Beam: `e[F5 E5 D5]`; a different length inside: `e[C5 sD5 sE5]`. Triplet: `3:2e[C4 D4 E4]`. Repeat: `e[C4 G4]*3`. Grace note: `&eG5`.
- After a note: `(` slur starts, `)` ends, `~` tie, `'` staccato, `_` tenuto, `>` accent, `^` strong accent, `!` staccatissimo, `{tr}` `{prall}` (short trill) `{mord}` `{turn}` `{fermata}`.
- Fingering: a number after the note, `qC4:1`, chords `qC4:1E4:3G4:5`, changing finger `qC4:1-3`.
- Second voice: `R hD5 qC5 // qF4 qG4 qA4`. Clef change: `clef:treble`.

**Dynamics:** `D p@1 <@2:4 f@4 "dolce"@1 cresc@3`; positions are beats, `<@3:2@10` runs to beat 2 of measure 10.

**Then:** `python3 tools/score.py scores/<piece>` must say OK. Afterwards compare the engraved page with the scan, line by line; do fingerings in a pass of their own.
