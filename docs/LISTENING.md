# Test Me: how the app listens, and what we learned

Copied from the duet app, where it was tuned on one piano with one piece; measures and parts named below are from that duet. In this app both hands are tested together,
or one hand when the other is switched off, and the extra keys of ornaments are ignored (`excused` in `player/check.js`).

The student plays alone on an acoustic piano; the iPad listens and marks the notes on the score as they are played.

**State:** live for everyone, under **Test Me**. At the address ending in `#listen-test` (`TRY` in `player/check.js`) the recording is also
kept after a run, with a Share recording button, so that the teacher can send takes for tuning. Students do not get that button.

## Agreed with the user
- Under **Test Me**, which took the place of the Practice tab. Its panel is a single row, so the score keeps nearly all its room. It closes
  for the run and opens again with the summary.
- On the real scrolling score. A first test screen with note names on tiles was useless to a pianist and has been removed.
- Steady tempo, one pass per check. The app plays only the count-in and the metronome tick, never the other part.
- Marks while playing: green right, green with an arrow early or late, orange ring missed, orange cross wrong key, no mark = not sure.
  The app must not call a note wrong on a guess.
- Best recognition matters more than keeping the sound on the iPad, but at present nothing leaves it unless the user shares a recording.
- Not judged: fingering, pedal, note lengths, loud and soft. Waiting for the right note ("wait mode") may come later.

## How it works
1. `openEar` (`template.html`): microphone with all voice processing off → audio thread → worker, so drawing never delays it.
2. `listenEar` (`player/listen.js`): 100 times a second, for each key, "was this key just struck?" A small neural model
   (`player/ear.json`, 53 KB, plain JavaScript) trained by us on concert pianos; see `tools/ear/README.md`. It waits about 70 ms after each sound.
3. `listenJudge` (`player/listen.js`): compares that with the printed notes. Expected notes need little proof, unexpected ones a lot.
4. `player/check.js`: the run, the marks, the summary, the shared recording.

## What we learned
**From the first evening on the user's piano and iPad (five takes, Primo and Secondo, 60 and 100 bpm)**
- The ear is good enough: a chromatic scale 20 of 20, a Bach prelude about 62 of 64, and nearly every played note of this piece.
  Marks come about 70 ms after the sound reaches the page. The iPad uses about a quarter of one processor core.
- **The iPad hears its own click 80 to 210 ms after sending it, and the figure changes from run to run.** The student hears the click late
  too, so this is where the beat really is. `roundTrip` measures it from the count-in clicks in every run. The first version did
  not, and called a pianist who was on time late or wrong. Never replace the measurement with a constant.
- The sound clock and the page clock can disagree (`offset()`); one early take seemed 1.2 s late, probably for this reason.
- **Real players drift.** Near the end of one passage the user was a third of a second behind. The judge goes along (`lag`), and the right
  key up to 0.6 s late or 0.3 s early counts as right, with an arrow; never as missed plus a wrong key.
- With a metronome the user's typical distance from the beat is 17 ms, nine notes in ten within 50 ms. Without one it was hard to play in time at all.
- **The metronome tick must be above the piano.** `highTick` (above 7 kHz) changed nothing measurable. The ordinary click doubled the
  false wrong keys, and a wood-block sound made them eight times as frequent.
- The inner note of a chord is the faintest: the G in E-G-C got "not sure" several times. A weak sign is now enough when its chord
  neighbours are clear (`FAINT`). Notes really left out scored far lower (under .04, against .13 to .25).
- That same G caused false crosses on its overtones, so overtones of a faint printed note are ignored too.
- Eight left-hand notes in Primo, measures 6 to 8, were marked missed in two takes. The user confirmed leaving them out: the app was right,
  and so is the transcription there.
- A real slip, B caught together with A in the Secondo scale of measure 8, scored .99: keep `SURE` below that.

**From tests on recordings**
- Concert recordings are harder than this piece on the user's piano. Use them to compare settings, not to predict results.
- A stricter setting for wrong keys and a kinder one for right notes always trade against each other. Try each change on three things:
  `tests/listen.js`, `bench.js`, and the user's takes with `tools/ear/replay.js`.

## Results of the present version
| | Target | This piece, app's own piano (`tests/listen.js`) | Concert pianos, poor microphone (`bench.js home`) |
|---|---|---|---|
| Right notes accepted | 95% | 98% | about 95% |
| Right notes called missed | under 2% | 1.1% | about 3% |
| Planted mistakes caught | 80% | 90% | 83 to 92% |
| Mistakes marked right | | 6% | 7% |
| Keys invented | under 1% | 0.5% | about 1% |
| Sound to mark, typical | 100 ms | 83 ms | 73 ms |

These settings were tuned with the same recordings, so expect a little less on another piano.

## Still open
- Other pianos, other iPads, students, noise in the room, tempos above 100, loops in mid-measure on a real iPad.
- About one mistake in sixteen is still marked right, mostly a note missing under another an octave away. An expert check of the whole take
  afterwards could help: Transkun (MIT licence) was the candidate. It has not been tried or installed; ask the user first.
- Weights are for non-commercial use only (training data: MAESTRO, CC BY-NC-SA 4.0). The user has been told.

## Rules
- Recordings from the user or students never go into the repository. They also contain voices.
- The microphone needs https or localhost; it does not work from a file.
- `tests/listen-ui.js` runs a whole check in the browser with a pretend microphone.
