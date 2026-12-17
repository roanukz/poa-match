# Decision log (append only)

## 2026-12-17: first build, done in one fast pass

- **Readers.** Built with two free readers that run locally, RapidOCR (main) and Tesseract with default settings, because the first pass had no API key. `src/reader_claude.py` reads the same letters with a Claude vision model and has not been run yet.
- **Bars.** Four bars instead of the PRD's two: safety (0 planted problems passed as a match), catch (at least 8 of 10 labeled a mismatch), false alarms (at most 4 of 40), and workload (at most 8 of 40 clean letters sent as unreadable). They were written to `eval/prereg.yaml` before the test set was generated.
- **One planted problem sits on a poor scan,** so there is a case the reader should hand to a person. The PRD had poor scans only among clean letters.
- **Practice and test sets.** The confidence floor (0.80) and the extraction rules were set on a separate practice set of 20 letters (seed 99). The 50 test letters (seed 17) were read once per reader.
- **Typo fixed in the prereg** after it was written and before the test run: the practice set has 20 letters, not 21. No bar changed.
- **Low confidence rule.** A field that equals the file is a match at any confidence, since a misread can't land on the file's value by chance. A field that differs is a mismatch only at or above the floor; below it, the field is unreadable and goes to a person.
- **The screen hides a low confidence reading.** It shows "couldn't read it" so the reviewer reads the letter instead of trusting a shaky value.
- **Result.** Main reader: 7 of 10 planted problems labeled a mismatch, 3 sent to a person as unreadable, 0 passed as a match; 0 of 40 clean letters wrongly flagged, 4 sent as unreadable. The catch bar failed by one. The other three bars passed.
- **Not done yet.** Roanuk's own blind review of the 50 letters (PRD criterion 4), the Claude reader runs, and publishing.
- **Letters were generated on Linux** with DejaVu and Liberation fonts. The generated images are in the repo, so there is no need to regenerate them on another machine.

## 2026-12-17: checks after the first build

- **Catch bar.** The PRD draft said at least 9 of 10 planted problems labeled a mismatch. The prereg says at least 8 of 10, with the rest unreadable. Between the two, one planted problem was moved onto a poor scan. The result is 7, which misses both numbers.
- **What the files can and can't show about the order.** This first pass was built outside version control, so no commit proves the bars came first. The build notes say they were written before the test letters were generated. On disk, `eval/prereg.yaml` was rewritten at 09:56 to fix the typo noted above, 12 seconds after the second reader finished and before any result was printed, so its file time is later than the run files. Its `locked_at` field held a hand-typed time (09:58) that was wrong. That field was replaced with a note after the run, and no bar changed. The page therefore claims only that the bars were set before any test result was read. From the first commit on, the bars and the Claude prompt are committed before a model reads the test letters.
- **PRD criteria not met yet.** Criterion 4 (Roanuk reviews all 50 letters without the key) is not built; the page offers 12 letters. Criterion 7 asked for tests with network sockets disabled; the browser test blocks every request that is not a local file, and the other tests make no network calls.
- **Prices.** `eval/prices.json` was filled from Anthropic's pricing and models pages on 2026-12-17: Haiku 5.5 $0.10 in and $0.50 out, Sonnet 5.5 $2 and $10, Opus 5.5 $4 and $20, Fable 5.2 $8 and $40, per million tokens.
- **Company names.** A web search on 2026-12-17 found no company named Fernhollow Settlement Group, Quillmere Debt Relief, Brackenmoor Resolution Partners or Tindlewick Financial Relief. A search can miss one, so each letter also says the company is fictional.
- **Scorecard.** Added a "Bars met" column so every reader is held to the same four bars. `score.py` prints counts only unless `--ids` is passed, so the reviewer's own check stays blind.
- **Phones.** The comparison table on the review screen scrolls inside its card on narrow screens.
