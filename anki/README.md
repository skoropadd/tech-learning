# Anki

**In:** export your deck from Anki (File → Export → "Notes in Plain Text") and save the file here.
Then run `python3 scripts/reps.py import-anki anki/<file>.txt`. The cards become theory cards in `tasks/theory_anki.json`.

**Out:** if you also review in Anki, ask during a session. The card is appended to `anki/new-cards.csv`
as a `Front;Back` line, ready to import into Anki.
