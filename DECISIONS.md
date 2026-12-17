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

## 2026-12-17: set up in Claude Code, and the phone layout

- **History starts here.** `git init` and a first commit of the project exactly as it was handed off, before any change. Nothing has a remote and nothing is pushed.
- **Environment.** Python 3.12 on an Intel Mac with macOS 13. The requirements were installed from prebuilt packages only (`pip install --only-binary=:all: -r requirements.txt`), because the newest OpenCV, which RapidOCR pulls in, has no prebuilt package for this machine and pip started compiling it. Neither local reader was rerun.
- **Browser tests.** Playwright ships no Chromium for macOS 13, so `tests/test_page.py` now tries Playwright's own Chromium first and falls back to the installed Google Chrome. Before any change, the 10 other tests passed, and the browser test passed unmodified when it was launched through Chrome.
- **Phones.** Narrower than 520px, the review screen's comparison table hides its status chip column, because a flag below the table repeats every chip that is not a match. Hiding the column was not enough by itself: at 375px wide, 5 of the 12 letters still scrolled sideways, and at 320px all 12 did. Four smaller changes at the same widths close the gap: the cell text is 13.5px (an earlier rule meant to do this never reached the cells), "couldn't read it" may wrap, the marks on differing digits lose their side padding, and the panel and the table's outer cells give up a few pixels of padding. In Chrome on this Mac the table now fits with 11px to spare at 320px and 51px at 360px. From 520px up nothing changed. This replaces the note above that the table scrolls inside its card on narrow screens.
- **Test.** A new browser test loads the page at 320, 360, 375, 414 and 519px and fails if any of the 12 letters' tables scrolls sideways or shows a chip. At 520 and 1280px it fails if the chips are missing. 12 tests pass.
- **The page.** Rebuilt from the same two run files. The 12 review letters, their order, their images and every number are unchanged. Only the styles and three class names differ.

## 2026-12-17: the Claude readers, before they read the test letters

- **Written and committed before any Claude model read a test letter.** The commit that carries this entry also carries the prompt, the script and the bars as they stand for the test run.
- **Models.** The key can use `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2`, confirmed by listing its models, and all four are run.
- **Prices.** Checked against Anthropic's pricing page on 2026-12-17 (https://platform.claude.com/docs/en/about-claude/pricing). All four entries in `eval/prices.json` match and none changed. Haiku 5.5 has a higher rate for prompts over 100,000 tokens, which a letter of about 1,800 tokens never reaches.
- **What changed in the script, on the practice letters only.** One thing broke. With the first cap of 200 output tokens, Haiku 5.5 spent the whole cap on thinking and returned no reply on a one-letter probe. The other three replied inside the cap. The cap is now 4,000. The run file now records the cap and, for any reply that is not the expected JSON, why the model stopped. The prompt did not change.
- **Settings.** Each model runs with its own defaults: no thinking or effort setting is sent. No fallback model is named, so a reply always comes from the model the row names, and a declined reply counts as not read, which sends the letter to a person.
- **Practice result, 20 letters, 5 with a planted problem.** All four models labeled 5 of 5 planted problems a mismatch and matched 15 of 15 clean letters, with no reply that was not JSON. RapidOCR on the same letters: 4 labeled a mismatch, 1 sent to a person, and 2 clean letters sent to a person. Cost per letter on practice: Haiku $0.0003, Sonnet $0.0050, Opus $0.0111, Fable $0.0175.
- **Next.** Each model reads the 50 test letters once. Nothing in the prompt, the script or the rules changes after that.

## 2026-12-17: the Claude readers on the 50 test letters

- **One run each.** `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2` each read the 50 test letters once, on 2026-12-17 between 10:41 and 10:45 AM Eastern, from commit d7cbed9. No run died and none was rerun. The prompt, the script, the rules and the bars did not change after the practice step.
- **Counts against the four bars.** Safety, catch, false alarms and workload, as in `eval/prereg.yaml`.

| Reader | Planted: labeled a mismatch | Planted: sent to a person | Planted: passed as a match | Clean: wrongly flagged | Clean: sent to a person | Bars met |
|---|---|---|---|---|---|---|
| RapidOCR (main) | 7 | 3 | 0 | 0 | 4 | 3 of 4 |
| Tesseract, default settings | 4 | 6 | 0 | 0 | 14 | 2 of 4 |
| Claude Haiku 5.5 | 10 | 0 | 0 | 0 | 0 | 4 of 4 |
| Claude Sonnet 5.5 | 10 | 0 | 0 | 0 | 0 | 4 of 4 |
| Claude Opus 5.5 | 10 | 0 | 0 | 0 | 0 | 4 of 4 |
| Claude Fable 5.2 | 10 | 0 | 0 | 0 | 0 | 4 of 4 |

- **Tokens and cost.** Each model took 91,000 input tokens for the 50 letters, 1,820 a letter. Output tokens, which include thinking: Haiku 14,288, Sonnet 7,007, Opus 9,008, Fable 3,464. Cost per letter: Haiku $0.0003, Sonnet $0.0050, Opus $0.0109, Fable $0.0173. Seconds per letter, one letter at a time with the four models running side by side: 1.87, 1.83, 2.86 and 1.43. The recorded practice and test runs cost $2.36 in all, and the one-letter probes a few cents more.
- **Every field read as printed.** Checked against the answer key after the run: each of the four models returned all 50 ID numbers and all 50 names exactly as printed, so every mismatch label comes from a correct reading and not from a misread. Every reply was the expected JSON, and no model returned null for a field.
- **What this can't show.** The four models did not differ on any count, so this set can't rank them. Only cost and speed differ, and Haiku cost about a fiftieth of what Fable did per letter. With 10 planted problems, 10 of 10 still leaves room for a true miss rate of up to about 26% at 95% confidence, and 0 false alarms in 40 leaves room for up to about 7%. The letters are invented and cleaner than real ones.
- **No confidence floor for the Claude readers.** A model gives no confidence score, so a field is unreadable only when the model returns null, and none did here. On rougher letters the rule that a reader never guesses would rest on the model's own judgment, which this set did not test.
- **The main reader stays RapidOCR.** The bars card and its verdict on the page are unchanged: catch failed, 7 where the bar was 8. The Claude rows sit in the table under it.
- **Page and README.** The first item under "What's next" on the page was the Claude runs. It now says the next step is a harder and larger test. The "How it was built" line names the four models. The README table has the four rows, cost per letter and bars met.
- **Not done.** Roanuk's own blind review of the letters, and publishing, which waits for his "proceed".
