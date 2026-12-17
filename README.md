# Does This Power of Attorney Match?

A small working demo. Software reads a power of attorney letter and compares the name and ID number to the account on file. A person still approves every letter, on a screen that makes each flag demand an answer. **Every letter, name, company and ID number here is made up.**

Open `docs/index.html` in a browser. It makes no network requests.

## Why

On my tax agent (https://roanukz.github.io/tax-agent-ask) I tested a review screen where one click cleared every flag. I approved 24 drafts at a median of 10.5 seconds each and caught 0 of 17 problems. A lender that requires a human yes gets a signature that way, not a review. This screen is the fix I wrote down then: each flag needs an answer before Approve or Reject unlocks, and the page measures what the reviewer catches.

## What happened on 50 test letters

Ten letters carry a planted problem. Forty are clean. The four bars in `eval/prereg.yaml` were written before any test result was read.

| Reader | Planted: labeled a mismatch | Planted: sent to a person | Planted: passed as a match | Clean: wrongly flagged | Clean: sent to a person |
|---|---|---|---|---|---|
| RapidOCR (main) | 7 | 3 | 0 | 0 | 4 |
| Tesseract, default settings | 4 | 6 | 0 | 0 | 14 |

The main reader missed its catch bar (at least 8 labeled a mismatch) by one and passed the other three. Neither reader passed a planted problem as a match.

## Run it

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && python -m playwright install chromium
python src/score.py data/test rapidocr       # counts for a recorded run
python src/build_page.py                     # rebuilds docs/index.html from the recorded runs
pytest                                       # data checks, comparison rules, and a browser test with the network blocked
```

The two local readers have already read the test letters once, and their run files are the record. `python src/reader.py data/practice rapidocr` reruns a reader on the practice letters (Tesseract needs to be installed for the second reader).

To add Claude vision models, follow `HANDOFF.md`. Prices in `eval/prices.json` were read from Anthropic's pricing page on 2026-12-17.

## What it doesn't show

These letters are invented and cleaner than real ones. One person built and tested it. The review numbers on the page belong to whoever is clicking, and they are not a study.

*Not legal advice. ID numbers start with 000, which the Social Security Administration never assigns (https://www.ssa.gov/employer/randomizationfaqs.html).*
