# Handoff for Claude Code: add the Claude readers, then get ready to publish

Read CLAUDE.md, README.md, DECISIONS.md and eval/prereg.yaml before you change anything. Then do these steps in order, and stop where a step says stop.

## What exists

- 50 made-up test letters and 20 practice letters, with answer keys.
- Two free local readers, already run once on the test letters. Their run files are the record. Do not rerun them on data/test.
- A scorecard page with a review screen at docs/index.html, and passing tests.
- The main reader missed one of its four bars (catch: 7 of 10 labeled a mismatch, and the bar was 8). That stays on the page as it is.

## Steps

1. **Set up.** Run `git init` and commit everything as it is, locally. Add no remote and push nothing. Create a virtual environment, `pip install -r requirements.txt`, `python -m playwright install chromium`, and run `pytest`. All tests should pass before you change anything.
2. **Check the key.** Confirm ANTHROPIC_API_KEY is set in the environment or in `.env`. If it is missing, stop and ask Roanuk to add it himself. Never print it.
3. **Confirm the model IDs** by listing the models the key can use. Expected: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2`. Run all four.
4. **Confirm prices.** `eval/prices.json` holds prices read on 2026-12-17. Check them against the current pricing page and fix any that changed. If you can't confirm one, delete that entry and the page will show "not recorded".
5. **Practice run.** For each model: `python src/reader_claude.py data/practice MODEL_ID`, then `python src/score.py data/practice MODEL_ID`. The API call in this script has never been run, so fix whatever breaks. If a model declines to read the letters, or replies with something other than JSON (the run file lists these under `replies_not_json`), fix the prompt here. This is the only place the prompt or the script may change.
6. **Commit locally before the test run,** so the history shows the prompt and the bars were fixed before a model read the test letters.
7. **Test run, once per model:** `python src/reader_claude.py data/test MODEL_ID`. Do not rerun a model on the test letters after you see its score, and change neither the prompt nor the rules after this step. If a run dies partway for a technical reason, rerun it and say so in DECISIONS.md.
8. **Rebuild and test:** `python src/build_page.py`, then `pytest`. The page adds a row for every `data/test/run_*.json` and shows how many of the four bars each reader met. The Claude runs are then no longer future work, so update the first item under "What's next" and the "How it was built" line in `src/page_template.html`, and rebuild.
9. **Write it down.** Append to DECISIONS.md: the model IDs, anything you changed in the script or prompt and why, each model's counts against the four bars, total tokens and cost per letter. Update the results table in README.md. Commit locally.
10. **Show Roanuk** the counts for every reader (counts only, no letter IDs), and open `docs/index.html` in his browser so he can do the 12 letter review himself.
11. **Stop before publishing.** Show him the files that would become public and the exact commands to create a public GitHub repo named `poa-match` under `roanukz`, with GitHub Pages serving `/docs` from `main`. Wait for him to type "proceed". Run nothing that adds a remote, pushes or publishes before that.

## Rules that matter most

- Report every result as it comes out, including a failed bar or a model that does worse than the free reader.
- Do not change which reader is the main reader. The bars card stays on RapidOCR.
- Nothing in the repo or on the page names an employer, a client or any real company, other than sources cited by URL.
- American spelling. No em or en dashes in any file.
