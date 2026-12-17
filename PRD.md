# Does This Power of Attorney Match?

A small working demo: software reads a power of attorney letter and compares it to the account on file, and a person still approves every letter, on a screen that makes each flag demand an answer. All data is made up.

**Where this goes:** the root of a new repo, `poa-match`, as `PRD.md`, opened in a fresh Claude Code session. It is committed with the code, so the repo rule holds: nothing in it may reference the author's employer or its clients, any other real company, or any nonpublic information. Public sources cited by URL are fine.

**Status:** written before the build, on 2026-12-17. Roanuk chose to skip sign-off and build the same morning. The first build was one fast pass, not the six blocks in section 2, and it differs from this page in the ways listed in DECISIONS.md: two free local readers first, four bars with a different catch bar, 12 letters on the public page, and no reviewer check on all 50 yet. Section 1 is the one-page PRD. Section 2 is the build brief.

---

## 1. PRD (one page)

**Problem.** When a consumer hires a debt settlement company, the company sends the lender a power of attorney or an authorization to communicate, so it can negotiate for the consumer. Before the lender acts on it, someone has to confirm the letter belongs to the consumer on file: the name matches and the ID number matches. Software can read the letter and compare the fields. A lender that must keep a person in the loop gains little, though, if that person only clicks approve. My own tax agent's review check showed the risk: I caught 0 of 17 problems at a median of 10.5 seconds a draft, on a screen where one click cleared every flag.

**Thesis.** Reading the letter is the commodity part. The product is the review. Code decides where the reviewer looks, the screen makes each flag demand an answer, and a run with planted problems measures both the reader and the reviewer.

**Success criteria (testable).** The bars in criteria 2 and 4 are locked in `eval/prereg.yaml` before the first run.
1. One command builds the data from a fixed seed: 50 letters as images in 4 layouts, a data file, and an answer key kept out of the reviewer's sight. 10 letters carry a planted problem (a wrong digit, two digits swapped, a different last name, another consumer's letter). Of the 40 clean letters, 8 carry a harmless difference (capitals, a middle initial, spacing) and 3 are poor scans.
2. The reader labels each letter match, mismatch (naming the field), or unreadable, and it never guesses a field it can't read. Bars: it labels at least 9 of the 10 planted problems mismatch, and no more than 4 of the 40 clean letters mismatch.
3. On the review screen, every letter needs a human decision. A flagged or unreadable letter can't be decided until each flag has an answer (same person, different person, can't tell). There is no approve all and no free text, and each decision records the seconds on screen (browser test).
4. Roanuk reviews all 50 once without seeing the key. The scorecard reports the planted problems he rejected, the clean letters he wrongly rejected, and his median seconds per letter, as counts, whichever way they come out.
5. The public page shows the scorecard and lets a visitor try the screen on 10 letters from the recorded run. It makes no network requests (browser test with the network blocked) and says the data is made up.
6. No real data: every ID number starts with 000, which the Social Security Administration never assigns; every person and company name is invented; every letter carries a visible SAMPLE mark (test).
7. The tests pass with network sockets disabled.

**Scope in.** A data generator. One reader. Comparison rules. A recorded run. The review screen. The scorecard. One static page. A short README teardown.

**Scope out.** Predicting settlement amounts. Workflow engines. Call recordings. Signature or notary validity. Real documents. Logins, or hosting beyond a static page. Any real company's name or branding.

**Constraints.** All data synthetic. Python 3.12 and one HTML file, the pattern `tax-agent-ask` uses for its review demo. Under $1 of API credit (a guess). American spelling, no em or en dashes in any file. Nothing is pushed until Roanuk says proceed. About 4 hours in all (a guess).

**What already exists (checked 2026-12-17).**
- `tax-agent-ask` has a review screen, a static demo build, a locked prereg file, catch check scoring, and a browser test. Reuse those patterns and copy code where it fits.
- Its fix, each flag demands an answer, is item 12 on that page's list of next steps and isn't built. This demo builds it for a different document.
- The local folders `tax-agent-ask-review-desk` and `tax-agent-ask-fixes` may already hold part of that fix. Block 0 checks and reuses what's there.
- The large cloud providers sell document reading as a service, so the reading isn't the contribution here. The review design and its measurement are.

**Plan.** Six blocks, section 2.

**Open questions for Roanuk.**
1. Name: "Does This Power of Attorney Match?" (my pick) or another.
2. Reader: a low-cost Claude vision model (my pick, since it handles a new layout without new rules), free local OCR with rules, or both compared on catches, false alarms and cost per letter (adds about 1 hour).
3. Public on GitHub Pages like the other eight (my pick), or a private repo and a screen recording.
4. Bars: 9 of 10 caught and at most 4 of 40 false alarms (my pick), or stricter.

**Alternatives rejected.** A model that predicts settlement amounts, because it needs real outcome data. A workflow engine rebuild, because there would be nothing to click in a day. Speech to text on call recordings, because it needs audio and raises privacy questions. A written point of view alone, because the point is to show it working. Letting clean matches skip the person, because a lender that requires a human yes would reject it; it becomes a question in the README instead.

**Sources.** Power of attorney and authorization to communicate in debt settlement: https://www.achieve.com/glossary/s/settlement-authorization . Lenders receiving them from settlement companies: https://www.ftc.gov/sites/default/files/documents/public_comments/debt-settlement-industry-public-workshop-536796-00043/536796-00043.pdf . ID numbers starting with 000 are never assigned: https://www.ssa.gov/employer/randomizationfaqs.html . The review check: https://roanukz.github.io/tax-agent-ask

---

## 2. Build brief

Type in Claude Code: `Read PRD.md. Start Block 0.` Build one block at a time, report its done check, and wait for "continue."

| Block | What gets built | Who | Done when |
|---|---|---|---|
| 0 (15 min) | Check the two local folders and `tax-agent-ask` for code to reuse; confirm the current low-cost Claude vision model ID in the docs; write `CLAUDE.md`; lock `eval/prereg.yaml` | Claude Code | A `DECISIONS.md` entry lists what is reused, and the prereg commit exists |
| 1 (40 min) | Data generator, answer key, data tests | Claude Code | Criteria 1 and 6 pass |
| 2 (50 min) | Reader, comparison rules, recorded run, the reader half of the scorecard | Claude Code | Criterion 2 is scored against its bars, pass or fail |
| 3 (70 min) | Review screen, static page, browser tests | Claude Code | Criteria 3 and 5 pass |
| 4 (30 min) | The 50 blind reviews, then scoring | Roanuk reviews; Claude Code scores | Criterion 4 is reported |
| 5 (35 min) | README teardown, two screenshots, publish | Claude Code drafts; Roanuk says proceed | The page is live and criterion 7 passes |

Block 0 adds these lines to `CLAUDE.md`:

- All data is synthetic. Every ID number starts with 000, every name is invented, and every letter carries a SAMPLE mark.
- Never show Roanuk the answer key or any letter's planted problem before his 50 reviews are scored.
- The reader returns unreadable for a field it can't read with confidence. It never guesses.
- The review screen has no approve all, no free text, and no browser storage.
- Nothing in the repo names the author's employer, its clients, or any other real company, except public sources cited by URL.

**Cut order if running behind:** a second reader, then the poor scans, then 4 layouts down to 2, then the reviewer check down to 25 letters.

**Never cut:** made-up data with 000 ID numbers and SAMPLE marks, bars locked before the first run, an answer on every flag, unreadable instead of a guess, and results reported whichever way they come out.

**Done when** criteria 1 to 7 each have their evidence and the page is published after Roanuk says proceed. Then stop and report each criterion with its evidence, the scorecard, and anything still unverified.

*All people, companies, accounts and ID numbers are made up. Not legal advice.*
