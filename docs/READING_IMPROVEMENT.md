# Can stored scores show that children's reading improves?

**Short answer.** They can show whether scores rise when a child comes back to the
same words. They cannot show that a child reads better in general, or that Word Wiz
is the cause. Nothing here has been run on real users yet, so there is no result to quote.

## Running it

From `backend/`:

```bash
python -m scripts.reading_improvement --synthetic no_change   # made-up data
python -m scripts.reading_improvement --sqlite dev/dev.db     # local dev data
```

The real data belongs to children, so **each live run needs Bruce's approval**. Start with
the counts, which load no scores:

```bash
export WWAI_ANALYSIS_DATABASE_URL=...   # best with a database user that can only SELECT
python -m scripts.reading_improvement --live --counts-only
python -m scripts.reading_improvement --live --scoring-change 2026-11-15T20:00
```

- Leave out your own test accounts with `--exclude-account ID`.
- Give `--scoring-change` once for each time (UTC) that new scoring code or a new speech
  model reached the server after the phonics path went live. The date in the example is made up.
- The database session refuses writes. Counts from 1 to 9 print as "fewer than 10", and no
  average prints for fewer than 30 accounts.
- `scripts/count_repeats.sql` is the counting query by itself.

## What is compared

An account's **first try** at a pattern against its **second**, at least 12 hours later, on
the words read in both. Each word scores 1 minus its sound error rate (PER), never below 0.
Only the first reading of a line in a session counts. Accounts weigh the same however much
they practise, and the 95% intervals come from resampling whole accounts.

| Problem | What the analysis does | What is left |
|---|---|---|
| **Regression to the mean.** The app sends children back to patterns they scored low on, and some lows are bad luck. | Reports the gain expected from an average first score, fitted across all repeats. The raw gain is printed beside it and shouldn't be quoted. | Low scores that are lower for a reason the first score doesn't show. |
| **Stopping when it goes well.** The last or best try looks good by luck. | Always uses the second try. | Nothing about gains after the second try. |
| **Practice effects.** Every try at a pattern has the same words in the same order. | Separates repeats under 12 hours, 12+ hours and 7+ days. | A child who remembers the list can't be told from one who learned the pattern. |
| **Scoring changes.** | Drops pairs whose `scoring_version` differs, or that fall on both sides of a `--scoring-change`. Analyses only the scoring period with the most repeats. | `scoring_version` records the word scoring rules only. A new phoneme model, speech recognizer or audio step doesn't change it, and whether the browser or the server found the sounds isn't saved. |
| **Dropout.** | Compares first scores of accounts that came back and those that didn't. Keeps unfinished second tries. | Children who never came back have no second score, so the result is only about those who did. |
| **Who is reading.** | Leaves out guests and accounts that own a class. | A parent, sibling or tester on the account looks the same as the child. Say "accounts", not "children". |

First tries at *new* patterns looked like a way to test wider improvement. They aren't. The
path has a fixed order, so later patterns are both harder and reached after more practice,
and the data can't pull those apart. A trial version of that check found almost none of a gain
built into made-up data, so it was removed.

## Checked on made-up data

These are **synthetic** results from 300 simulated datasets per row, each with 120 accounts, about
70 of which came back. They test the method and say nothing about real children.

| Truth in the simulation | Raw gain | Adjusted gain | Runs that would have supported a claim |
|---|---|---|---|
| Nobody improves | +2.6 points | -0.6 points | 0.3% |
| A gain of 4.9 points | +8.4 points | +4.6 points | 93% |
| Nobody improves, but stronger readers come back more | +3.4 points | **+2.7 points** | **58%** |

The last row matters most. If stronger readers are the ones who return, the analysis reports
a gain that isn't there, and the stored data can't rule that out. An adjusted gain of about 3
points or less therefore means little. With about 40 returning accounts, a true 5-point gain was found
in roughly three runs out of four, so expect to need at least that many.

The counting query and the report gave the same output on MySQL 8.0 and SQLite.

## What could be claimed

**Could be supported**, if the live run prints "Supported":

> Among N accounts that came back to a phonics pattern at least 12 hours later, sound accuracy
> on the same words was X points higher than regression to the mean predicts.

Quote N, the interval and the period with it.

**Can't be supported by this data, whatever the numbers say:**

- "Word Wiz improves reading" or "children learn faster with Word Wiz". There is no comparison group.
- "Children read X% better". Only repeated words are measured, and only as pronunciation.
  Fluency and comprehension aren't measured at all.
- Anything about grade levels, dyslexia or reading tests. None of that is stored.
- Anything about all users. It covers only those who came back.

The scorer also makes mistakes. On expert-rated recordings of children, 45% of readings led to a
correction of a word that was read correctly (`BENCHMARK.md`), so scores should be read as averages over many
accounts and never as one child's progress.

## What would support a stronger claim

A short fixed check on words the app never lets children practise, taken at sign-up and again some
weeks later, with some families given the phonics path later than others by chance. Saving the
phoneme model, speech recognizer and processing path with every reading would also make scores
comparable over time.
