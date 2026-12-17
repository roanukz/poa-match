# Does This Power of Attorney Match?

A small working demo. Software reads a power of attorney letter and compares the name and ID number to the account on file. A person still approves every letter, on a screen that makes each flag demand an answer. **Every letter, name, company and ID number here is made up.**

Open `docs/index.html` in a browser. It makes no network requests.

## Why

On my tax agent (https://roanukz.github.io/tax-agent-ask) I tested a review screen where one click cleared every flag. I approved 24 drafts at a median of 10.5 seconds each and caught 0 of 17 problems. A lender that requires a human yes gets a signature that way, not a review. This screen is the fix I wrote down then: each flag needs an answer before Approve or Reject unlocks, and the page measures what the reviewer catches.

## What happened on 50 test letters

Ten letters carry a planted problem. Forty are clean. The four bars in `eval/prereg.yaml` were written before any test result was read.

| Reader | Planted: labeled a mismatch | Planted: sent to a person | Planted: passed as a match | Clean: wrongly flagged | Clean: sent to a person | Cost per letter | Bars met |
|---|---|---|---|---|---|---|---|
| RapidOCR (main) | 7 | 3 | 0 | 0 | 4 | $0 | 3 of 4 |
| Tesseract, default settings | 4 | 6 | 0 | 0 | 14 | $0 | 2 of 4 |
| Claude Haiku 5.5 | 10 | 0 | 0 | 0 | 0 | $0.0003 | 4 of 4 |
| Claude Sonnet 5.5 | 10 | 0 | 0 | 0 | 0 | $0.0050 | 4 of 4 |
| Claude Opus 5.5 | 10 | 0 | 0 | 0 | 0 | $0.0109 | 4 of 4 |
| Claude Fable 5.2 | 10 | 0 | 0 | 0 | 0 | $0.0173 | 4 of 4 |

The main reader missed its catch bar (at least 8 labeled a mismatch) by one and passed the other three. No reader passed a planted problem as a match.

The four Claude vision models each read the 50 letters once, after the prompt and the bars were committed. All four met all four bars and read every name and ID number exactly as printed, so this set can't tell them apart on anything but cost: the cheapest cost about a fiftieth of the most expensive per letter. With only 10 planted problems, 10 of 10 still leaves room for a real miss rate of up to about one in four.

## Run it

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && python -m playwright install chromium
python src/score.py data/test rapidocr       # counts for a recorded run
python src/build_page.py                     # rebuilds docs/index.html from the recorded runs
pytest                                       # data checks, comparison rules, and a browser test with the network blocked
```

The two local readers have already read the test letters once, and their run files are the record. `python src/reader.py data/practice rapidocr` reruns a reader on the practice letters (Tesseract needs to be installed for the second reader).

`python src/reader_claude.py data/practice MODEL_ID` reads the practice letters with a Claude vision model and needs an API key in `.env`. Each of the four models has already read the test letters once, and those run files are the record too. Prices in `eval/prices.json` were read from Anthropic's pricing page on 2026-12-17.

On macOS 13, where Playwright has no Chromium of its own, the browser tests use the installed Google Chrome.

## What it doesn't show

These letters are invented and cleaner than real ones. One person built and tested it. The review numbers on the page belong to whoever is clicking, and they are not a study.

*Not legal advice. ID numbers start with 000, which the Social Security Administration never assigns (https://www.ssa.gov/employer/randomizationfaqs.html).*
