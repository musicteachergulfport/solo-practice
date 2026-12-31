# The ear: a small model that hears which keys were just struck

`player/ear.json` holds the model (about 20,000 numbers); `player/listen.js` runs it. These scripts rebuild it (numpy only).
Work in a folder **outside** the repository, with `train/` and `data/` in it, and run the scripts from there:

1. `fetch_train.py`, `fetch_test.py`: 70 training and 8 test pieces (75 seconds each) from MAESTRO v3: concert pianos with the exact key presses.
   The test pieces come from its test and validation sets and are never trained on.
2. `mk.py 1` and `mk.py 2`: examples, made worse on purpose (room echo, noise, thin microphone, piano slightly out of tune).
3. `train.py 1 200 - m1.npz`, then `mine.py m1.npz 11` and `mine.py m1.npz 12` (sounds that fooled it), then `train.py 1,2,11,12 260 m1.npz m2.npz`.
4. `ev.py m2.npz` scores it; `export.py m2.npz player/ear.json` writes it.
5. `degwav.py`, then `node bench.js clean` and `node bench.js home`: the finished engine on the test pieces with planted mistakes.
   Delete its `rolls/` folder after changing the model.

`replay.js <folder>` judges recordings shared from the app again with the present engine, to compare settings on real playing.

`feat.py` and `listenEar` in `player/listen.js` must compute the same thing: change both together.

Training data: Hawthorne et al., "Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset", 2019,
CC BY-NC-SA 4.0. That licence is for **non-commercial** use, so the model is too. Replace it before ever selling the app.
