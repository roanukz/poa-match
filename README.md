# Does This Power of Attorney Match?

**Live page: [roanukz.github.io/poa-match](https://roanukz.github.io/poa-match/)**. It reads in two minutes, and then you can review 12 letters yourself.

Today, a human looks at every power of attorney letter to make sure the name and SSN match the data file. The hypothesis: OCR or AI can do those checks, and a human still says yes, on a screen that makes each flag demand an answer. This is a small working demo that tests it. **Every letter, name, company and ID number here is made up.**

The page is one file, `docs/index.html`, and it makes no network requests.

## What I recommend

1. **Start with the cheapest Claude model.** It made the same calls as the most expensive, for $0.32 per 1,000 letters instead of $17.33.
2. **Keep the human yes, but lock it until each flag is answered.** With one-click approval on an earlier project, I caught 0 of 17 problems.
3. **Test it on real letters before relying on it.** This test is small: 10 of 10 still allows a miss rate near one in four.

## What the reviewer sees

These are screenshots of the review screen itself, on three letters from the practice set.

![The review screen on a letter whose ID number differs from the file by one digit. The digit is marked, a flag asks whether it is the same person, and Approve and Reject are locked.](docs/screens/mismatch.webp)

**A wrong digit is caught.** The digit is marked, and Approve and Reject stay locked until the reviewer answers.

![The review screen on a blurred, tilted scan. The reader could not read the name, a flag asks the reviewer to read it on the letter, and Approve and Reject are locked.](docs/screens/unreadable.webp)

**A poor scan is not guessed at.** The reviewer is asked to read the name.

![The review screen on a letter with the name in capitals. Both fields match the file, there is no flag, and Approve and Reject are unlocked.](docs/screens/match.webp)

**A harmless difference raises no flag.** Capitals on the letter, same name on file.

## Cost and accuracy, reader by reader

Six readers each read the same 50 test letters once. Ten letters carry a planted problem and forty are clean. The four bars in `eval/prereg.yaml` were written before any test result was read.

| Reader | Problems flagged, of 10 | Problems passed, of 10 | Clean letters matched, of 40 | Couldn't read, sent to a person, of 50 | Cost per 1,000 letters | Bars met, of 4 |
|---|---|---|---|---|---|---|
| RapidOCR, free (main reader) | 7 | 0 | 36 | 7 | $0 | 3 |
| Tesseract, free, default settings | 4 | 0 | 26 | 20 | $0 | 2 |
| Claude Haiku 5.5 | 10 | 0 | 40 | 0 | $0.32 | 4 |
| Claude Sonnet 5.5 | 10 | 0 | 40 | 0 | $5.04 | 4 |
| Claude Opus 5.5 | 10 | 0 | 40 | 0 | $10.88 | 4 |
| Claude Fable 5.2 | 10 | 0 | 40 | 0 | $17.33 | 4 |

- **No reader passed a planted problem as a match,** and none wrongly flagged a clean letter.
- **The main reader missed one bar.** It had to label at least 8 of the 10 planted problems a mismatch and labeled 7. It sent the other 3 to a person as unreadable.
- **The four Claude models made the same calls,** and each read every name and ID number exactly as printed. On this set only price separates them: the cheapest cost about a fiftieth of the most expensive.
- **The test is small.** With 10 planted problems, 10 of 10 still leaves room for a real miss rate of up to about one in four.

Cost per 1,000 letters is the API price of the tokens each run recorded, at the prices in `eval/prices.json`, read from Anthropic's pricing page on 2026-12-17. The free readers run locally and make no API call. The page's folded scorecard has every count, seconds per letter, and the results by kind of letter.

## Why the buttons lock

On my tax agent (https://roanukz.github.io/tax-agent-ask) I tested a review screen where one click cleared every flag. I approved 24 drafts at a median of 10.5 seconds each and caught 0 of 17 problems. A lender that requires a human yes gets a signature that way, not a review. This screen is the fix I wrote down then: each flag needs an answer before Approve or Reject unlocks, and the page measures what the reviewer catches.

## Run it

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && python -m playwright install chromium
python src/score.py data/test rapidocr       # counts for a recorded run
python src/shots.py                          # retakes the three screenshots and the share card
python src/build_page.py                     # rebuilds docs/index.html from the recorded runs and the screenshots
pytest                                       # data checks, comparison rules, and browser tests with the network blocked
```

The two local readers have already read the test letters once, and their run files are the record. `python src/reader.py data/practice rapidocr` reruns a reader on the practice letters (Tesseract needs to be installed for the second reader).

`python src/reader_claude.py data/practice MODEL_ID` reads the practice letters with a Claude vision model and needs an API key in `.env`. Each of the four models has already read the test letters once, and those run files are the record too.

The tests hold the page to its promises: it reads in two minutes (at most 476 words on screen before the optional review), the screenshots in it are the files in `docs/screens`, every reader has a row with its cost, the recommendation sits above the first screenshot with the table's prices in it, and the page asks the network for nothing.

On macOS 13, where Playwright has no Chromium of its own, the browser tests and `src/shots.py` use the installed Google Chrome.

## What it doesn't show

These letters are invented and cleaner than real ones. One person built and tested it. The review numbers on the page belong to whoever is clicking, and they are not a study.

*MIT license. Not legal advice. ID numbers start with 000, which the Social Security Administration never assigns (https://www.ssa.gov/employer/randomizationfaqs.html).*
