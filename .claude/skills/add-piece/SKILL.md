---
name: add-piece
description: Add a requested piano piece to Solo Practice, from a request message such as "Add this piece to Solo Practice: ... Score to use: ...". Finds or reads the score, checks it, adds history and videos, publishes it, and answers with the link.
---
# Add a requested piece

The teacher sends the request and expects a link back. Work through it without asking anything unless you are truly stuck.
Do not ask about notes that differ between editions: follow the chosen score as printed.

**Only what was asked for.** A request for one waltz, one study or one movement means that one, never the rest of its set. If a request names a whole set without a number, ask which one.

1. **Look first.** `python3 -I tools/catalog/lookup.py "<title> <composer>"` shows the piece, its id and any versions we already have. If a version exists and the request names no other score, answer with its link and stop.
2. **Get the score.** The request names an IMSLP page or an Internet Archive item.
   - Use the Internet Archive copy: `https://archive.org/details/imslp` holds much of IMSLP; `lookup.py` prints the item. Pages: `https://archive.org/download/<item>/page/n0_w2000.jpg`, `n1`, ...
   - The request may already point at a page inside a book (`.../details/<item>/page/n44`): start there and page on to the number asked for.
   - Nothing given or found? Hunt. `NODE_USE_ENV_PROXY=1 node tools/catalog/hunt.js Schubert Franz "Valses sentimentales" "d 779; op 50"` looks at titles and inside collected volumes. Much piano music is only in volumes called "Klavierwerke", "Pianoforte-Werke", "Oeuvres pour piano", "Album": give it the names in German, French and English (Waldszenen, Forest Scenes) and both numbers (D. 779 is Op. 50). If it misses, open the contents pages of the composer's volumes yourself.
   - Look at the page before you use it: right piece, right number, and for **solo piano**. Many old sets are for four hands (pages marked Primo and Secondo, or "zu 4 Händen").
   - IMSLP's robots.txt does not allow automatic PDF downloads. If there is no copy in the Archive, look for the same edition at the Library of Congress, Sibley Library or Wikimedia Commons. If there is none, ask the teacher to download the PDF from the IMSLP page and attach it.
   - Never answer a "prove you are human" test and never copy a library in bulk.
   - The **edition** must be public domain: published at least 95 years ago, or labelled "Public Domain" on its IMSLP page (the teacher's decision: that label is enough). The composer being long dead is not enough. Otherwise choose another edition of the same piece.
   - Keep pages outside the repository (scratchpad). Never commit them.
3. **Write it out.** `scores/<id>/score.txt`, format in `docs/FORMAT.md`; `scores/bach-anh-132/` is an example. For a piece from a set, name it so: `title: Waltz No. 1 in C major, from Valses sentimentales`, `catalogue: D. 779 No. 1`; the set's list then shows it as ready by itself (`scores/schubert-d779-1/` is an example, with a pickup and two repeated halves). Include `catalogue:`. Copy printed fingerings, not pencil marks. Leave out a finger number you cannot read.
4. **Check it.** `python3 tools/score.py scores/<id>` checks the beats. Then engrave it, make a picture, and compare every line with the page, first the notes, then the fingerings on their own.
5. **History and videos.** Add the Wikipedia article to `tools/catalog/wiki.txt` if there is one, and two performances to `videos.txt`: people playing on camera, live where possible, no falling-note videos. Run `about.py` and `videos.py`. State only what a source says.
6. **Build and test.** `python3 tools/build.py` (it also renews the catalogue), then `tests/run.sh`.
7. **Publish.** `tools/deploy.sh "Add <title>"` and check that it reports `live:`.
8. **Answer** with the link `https://musicteachergulfport.github.io/solo-practice/#<id>` and one sentence to text back to the student. Mention at most the one or two measures you were unsure of.
