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

## The catalogue (finding music)
`player/find.js` is the search page, piece page, previews and requests. It reads three lists that `tools/build.py` renews through `tools/catalog/index.py`:
- `find.json`: pieces with playable versions, and famous pieces. `titles.json`: all other titles in IMSLP's keyboard categories. `about.json`: saved history.
- `composers.txt` (who, spellings, dates), `famous.txt` (well-known pieces, other names, also the order of importance), `wiki.txt` (piece to article), `imslp.txt` (scans filed under another name), `videos.txt`, `notes.txt`: written by hand; edit these to correct the page.
- `works.py` turns a title into composer and key (`op27/2`, `bwva132`), so all versions of a piece meet on one page.
- `gather.py` chooses playable scores for `scores/library/` from PDMX, the KernScores collections and MuseTrainer. Only needed to widen the catalogue; each file is engraved in a helper process because a damaged one can crash Verovio.
- `sets.json`: what is inside every set, suite and sonata, so that a student picks one piece. `pages.py` (IMSLP's page notes, fifty titles a call) → `parts.py` → `catalog/setlist.json`; `index.py` adds which numbers are ready. `fix.txt` corrects scores an uploader filed under the wrong piece. `hands.py` lists scans that are not for solo piano.
- `player/hunt.js` searches the Internet Archive while the student waits: titles in several languages, then the page-by-page words inside collected volumes (`_hocr_pageindex`, `_hocr_searchtext`), and opens the book at the piece. The same hunt runs from the command line for a request: `tools/catalog/hunt.js`. Only books at least 95 years old. A leaf's picture is one less than its place in the index when the scan has a colour card.
- `lists.py` fetches the IMSLP titles (api.php, allowed by its robots.txt) and the names in the Internet Archive's IMSLP collection. `about.py` and `videos.py` do the history and check the videos.

Decisions: many versions with a preview drawn from the same notes that open in practice, and the student's choice is final. Scans are shown from the Internet Archive's page pictures, never copied. History for pieces without a saved article is looked up live in the student's browser; a match must name the composer and must not carry another number. Licences: PDMX's no-licence-conflict set (CC0 or public domain), KernScores collections as CC BY-NC-SA 4.0 with credit on each card. Not used: craigsapp/chopin-preludes ("Copyright 2008", no licence). Bartók is left out (Mikrokosmos is protected); composers marked `<1931` need a look at each piece's date.

`dist/pieces/made.json` says what each finished piece was made from. A fresh copy of the project takes the finished pieces from the `gh-pages` branch, so a build engraves only what is new.
