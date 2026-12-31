---
name: add-piece
description: Add a piano piece to Solo Practice from photos or a PDF the teacher attaches, for a request such as "Add this piece to Solo Practice from the attached pages: ...". Writes the piece out, checks it against the pages, publishes it and answers with the link.
---
# Add a piece from its pages

The teacher attaches pages, sends the request and expects a link back. Work through it without asking anything unless you are truly stuck.
Do not ask about notes that differ between editions: follow the pages as printed.

**Only what was asked for:** "only No. 13" or "only measures 1 to 16" means just that, never everything on the pages.

1. **Look first.** Is it already in `scores/`? Then answer with its link and stop.
2. **Look at the pages.** Keep them outside the repository (scratchpad) and never commit them.
   - No pages attached, or a page missing, cut off or too blurry to read? Say which page and what is wrong with it, in one sentence, and ask for it again. For a few unreadable spots carry on and mention them at the end.
   - The pages must be for one player on two staves. If not (a duet, a song), say so.
   - A student's name, address or handwriting on the page: do not repeat it anywhere.
3. **May it be published?** Read the copyright line and the publisher. The page is public, so the edition must be public domain: published at least 95 years ago, or labelled "Public Domain" on its IMSLP page (the teacher's decision: that label is enough). An old composer is not enough.
   - No date to be seen: look the edition up by publisher and plate number (IMSLP's page text, the Internet Archive).
   - **A modern edition is not published, and its notes are not committed.** Is there an old edition of the same piece in the Internet Archive (archive.org/details/imslp, or inside volumes called "Klavierwerke", "Pianoforte-Werke", "Oeuvres")? Offer it: "This book is still under copyright. I can add the piece from an old edition instead." Otherwise make a private copy for the teacher: work in a copy of the project in the scratchpad, build, `python3 tools/preview.py <id> <title>.html`, and send that file.
   - IMSLP: do not download PDFs from it, and never answer a "prove you are human" test.
4. **Write it out.** `scores/<id>/score.txt`, format in `docs/FORMAT.md`. Id: composer and number, like `schubert-d779-1` (an example with a pickup, two repeated halves, two voices and fingerings). Header `licence: Public domain`. A piece from a set is named so: `title: Waltz No. 1 in C major, from Valses sentimentales`. Enlarge the pages line by line to read them. Copy printed fingerings, not pencil marks; leave out a finger number you cannot read.
5. **Check it.** `python3 tools/score.py scores/<id>` checks the beats. Then build, make a picture, and compare every line with the page: first the notes, then the fingerings on their own.
6. **Story and videos.** `scores/<id>/about.txt`, then `python3 -I tools/about.py <id>` (the file explains itself). State only what a source says. Two performances: people playing on camera, live where possible, no falling-note videos.
7. **Build and test.** `python3 tools/build.py`, then `tests/run.sh`.
8. **Publish.** `tools/deploy.sh "Add <title>"` and check that it reports `live:`.
9. **Answer** with the link `https://musicteachergulfport.github.io/solo-practice/?p=<id>` and one sentence to text back to the student. Mention at most the one or two measures you were unsure of.
