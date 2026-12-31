# How it is built

## Files
| | |
|---|---|
| `scores/<piece>/score.txt` | our own transcription, checked against a printed score. Format: `docs/FORMAT.md` |
| `tools/score.py` | checks a transcription (beats, slurs, ties, range) and writes MusicXML |
| `tools/engrave.py` | MusicXML, .mxl or kern to a piece for the player: Verovio's drawing plus timing. Refuses a score that is not for one player on two staves, or whose timing is unclear |
| `tools/build.py` | builds `dist/` (not in git) |
| `tools/preview.py` | one self-contained file with one piece, to try before publishing |
| `tools/make_piano.py`, `make_drums.py` | made `player/piano/` and `player/drums.json` once |
| `player/template.html` | the practice screen; `check.js` Test Me, `listen.js` and `ear.json` the listener, `rhythms.js` the grooves, `boot.js` opens a piece by `?p=<id>` |
| `tests/` | `tests/run.sh`; `lib.js` serves `dist/` and opens a piece |

## A piece (`dist/pieces/<id>.json`)
Times are quarter notes from the start. `measures`: `t` start, `l` length, `n` printed number, `m` meter, `k` key (sharps +, flats -), `o` how far into its full measure a short measure starts, `c` clef changes. `ev`: `[start, length, hand, keys, note ids in the drawing, touch flags, ornament, pedal length]`; touch: staccato 1, tenuto 2, accent 4, under a slur 8, last under a slur 16. `rest`: everything printed with its time, for the cursor. `order`: measures in playing order when there are repeats. `lines`: measures that begin a printed line. `above`: trills begin with the upper note.

## Decisions to keep
From the duet app: black lacquer around a white page, crimson only for the loop; loops are made on the score by dragging and with the Loop button; two fingers scroll; no boxes or bands around music; small measure numbers only where a printed line begins; opens at the start with the loop off; one recorded Steinway; the listener prefers "not sure" to calling a right note wrong; its metronome tick is above 7 kHz; it measures the device's delay on every run.

New here:
- The page shows several lines. While playing, the upper lines turn over as soon as the last one is reached, so the next line is always in sight. Line breaks do not move when a panel opens.
- Everything musical goes through the measure table `TM` and the list of beats `BT`. Nothing may assume a fixed meter.
- Repeats and endings are played as printed (switch under Sound). A loop or test over both endings leaves out the first.
- Hear (Both, Right, Left, Off) is what the piano plays. RH and LH beside the staves switch a hand off altogether: silent, faded, not tested.
- bpm counts the beat of the meter: a dotted quarter in 6/8, an eighth in 3/8. It opens at 100, or at the piece's own tempo if slower.
- Rhythms have sections 4/4, 3/4 and 6/8. 2/4 and 2/2 use 4/4; 3/8 uses 3/4. Only the fitting section can be chosen.
- Test Me never puts a cross on a printed key played in its own place. It never marks the extra keys of an ornament or a grace note as wrong, and does not judge fingering.

## Traps
- Verovio plays repeats out in its time map unless `expandNever` is set.
- Crescendo signs need real positions in the MusicXML; `<offset>` is ignored for them.
- The drawing's staff lines overlap measures by 13 units; compare x positions with some tolerance.
