"""Do scores go up when a child comes back to the same phonics pattern?

    cd backend
    python -m scripts.reading_improvement --synthetic no_change   # made-up data
    python -m scripts.reading_improvement --sqlite dev/dev.db     # local dev data
    python -m scripts.reading_improvement --live --counts-only    # real users, counts only
    python -m scripts.reading_improvement --live                  # real users

--live reads real children's scores, so get Bruce's approval for each run. It
takes its address from WWAI_ANALYSIS_DATABASE_URL and never from .env. Every
connection is read-only, and only totals over many accounts are printed.

docs/READING_IMPROVEMENT.md explains the method and which claims the result can
and can't support. Read it before quoting a number.
"""

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np
from core.phonics_data import get_pattern
from core.phonics_scoring import line_index, normalize_word
from sqlalchemy import create_engine, event, text

COUNT_SQL = Path(__file__).with_name("count_repeats.sql")
LIVE_URL_VARIABLE = "WWAI_ANALYSIS_DATABASE_URL"

MIN_COUNT_SHOWN = 10  # smaller counts could point at particular children
MIN_ACCOUNTS = 30  # below this no estimate is printed at all
MIN_SHARED_WORDS = 5  # one word line
LATER_HOURS = 12  # a second try sooner than this mostly shows short-term memory
WEEK_HOURS = 24 * 7
BOOTSTRAP_DRAWS = 2000


@dataclass
class Try:
    """One session on a pattern. `words` is (line, pattern word on it) -> score from 0 to 1."""

    account: int
    slug: str
    started_at: datetime
    last_at: datetime
    finished: bool
    versions: set
    words: dict

    @property
    def score(self) -> float:
        return sum(self.words.values()) / len(self.words)


@dataclass
class Pair:
    """An account's first and second try at a pattern, scored on the words both read."""

    account: int
    slug: str
    first: float
    second: float
    hours: float
    second_finished: bool


@dataclass
class Found:
    first_tries: list = field(default_factory=list)
    pairs: list = field(default_factory=list)
    dropped_scoring: int = 0  # the two tries were not scored the same way
    dropped_short: int = 0  # too few words in common
    dropped_period: int = 0  # both scored the same way, but not in the period analysed


@dataclass
class Estimate:
    accounts: int
    value: float | None = None
    low: float | None = None
    high: float | None = None


# Reading the database


def make_read_only(engine):
    """Make the database itself refuse writes on every connection."""

    @event.listens_for(engine, "connect")
    def refuse_writes(connection, _):
        cursor = connection.cursor()
        if engine.dialect.name == "sqlite":
            cursor.execute("PRAGMA query_only = ON")
        elif engine.dialect.name == "mysql":
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
        else:
            raise RuntimeError(f"no read-only mode set up for {engine.dialect.name}")
        cursor.close()

    return engine


def _id_list(exclude) -> str:
    return ", ".join(str(int(i)) for i in [0, *exclude])


def shown(count: int) -> str:
    return f"fewer than {MIN_COUNT_SHOWN}" if 0 < count < MIN_COUNT_SHOWN else str(count)


def count_repeats(conn, exclude=(), suppress=True) -> dict:
    """The counts from count_repeats.sql, by column name."""
    if conn.dialect.name == "sqlite":
        # SQLite has no UNIX_TIMESTAMP, and this keeps the SQL file as production runs it.
        conn.connection.driver_connection.create_function(
            "UNIX_TIMESTAMP", 1, lambda s: s and (datetime.fromisoformat(s) - datetime(1970, 1, 1)).total_seconds()
        )
    sql = COUNT_SQL.read_text(encoding="utf-8").replace("NOT IN (0)", f"NOT IN ({_id_list(exclude)})")
    row = conn.exec_driver_sql(sql).mappings().one()
    return {name: shown(int(n)) if suppress else int(n) for name, n in row.items()}


def _as_datetime(value) -> datetime:
    return value if isinstance(value, datetime) else datetime.fromisoformat(value)


def _as_dict(value) -> dict:
    return json.loads(value) if value else {}


def load_tries(conn, exclude=()) -> list[Try]:
    """Every pattern session with a scored pattern word, and no names, emails or sentences.

    Only three parts of each saved analysis are fetched, because the whole thing is large.
    """
    rows = conn.execution_options(stream_results=True).execute(text(f"""
        SELECT s.user_id, s.id AS session_id, p.pattern_slug, p.completed_at, f.created_at, f.sentence,
               JSON_EXTRACT(f.phoneme_analysis, '$.pronunciation_dataframe.ground_truth_word') AS words,
               JSON_EXTRACT(f.phoneme_analysis, '$.pronunciation_dataframe.per') AS pers,
               JSON_EXTRACT(f.phoneme_analysis, '$.per_summary.scoring_version') AS version
        FROM pattern_sessions p
        JOIN sessions s ON s.id = p.session_id
        JOIN users u ON u.id = s.user_id
        JOIN feedback_entries f ON f.session_id = s.id
        WHERE u.is_guest = 0
          AND u.id NOT IN ({_id_list(exclude)})
          AND NOT EXISTS (SELECT 1 FROM classes c WHERE c.teacher_id = u.id)
        ORDER BY f.id
    """)).mappings()
    tries: dict[int, Try] = {}
    lines_read = defaultdict(set)
    for row in rows:
        pattern = get_pattern(row["pattern_slug"])
        if pattern is None:
            continue  # no longer in the curriculum
        at = _as_datetime(row["created_at"])
        found = tries.setdefault(row["session_id"], Try(
            row["user_id"], row["pattern_slug"], at, at, row["completed_at"] is not None, set(), {}
        ))
        line = line_index(pattern, row["sentence"] or "")
        if line is None or line in lines_read[row["session_id"]]:
            continue  # reading a line again in one sitting is practice, not a new try
        lines_read[row["session_id"]].add(line)
        found.last_at = max(found.last_at, at)
        found.versions.add(None if row["version"] is None else int(row["version"]))
        found.words.update(_pattern_word_scores(pattern, line, _as_dict(row["words"]), _as_dict(row["pers"])))
    return [t for t in tries.values() if t.words]


def _pattern_word_scores(pattern, line, words, pers) -> dict:
    """(line, position) -> 1 minus the word's sound error rate, for the words that practise the pattern."""
    pattern_words = {normalize_word(word) for word in pattern["words"]}
    # MySQL orders JSON keys as text, so put the rows back in reading order.
    expected = [(row, words[row]) for row in sorted(words, key=int) if words[row]]
    scores = {}
    for position, (row, word) in enumerate(expected):
        if line < pattern["word_line_count"] or normalize_word(word) in pattern_words:
            per = pers.get(row)
            scores[(line, position)] = 1 - min(1.0 if per is None else per, 1.0)
    return scores


# Choosing what to compare


def _period(found: Try, changes):
    """How this try was scored, or None if the scoring changed partway through."""
    before, after = (sum(at >= change for change in changes) for at in (found.started_at, found.last_at))
    if len(found.versions) != 1 or before != after:
        return None
    return next(iter(found.versions)), before


def find_pairs(tries, changes=()) -> Found:
    """First tries, and first-to-second pairs, from the scoring period with the most repeats.

    The second try is used and never the best or last one, because a child who
    stops once they do well makes the last try look good by luck alone.
    """
    by_pattern = defaultdict(list)
    for one in tries:
        by_pattern[one.account, one.slug].append(one)
    result = Found()
    firsts, pairs = defaultdict(list), defaultdict(list)
    for (account, slug), group in by_pattern.items():
        group.sort(key=lambda t: t.started_at)
        first = group[0]
        period = _period(first, changes)
        if period is not None:
            firsts[period].append(first)
        if len(group) < 2:
            continue
        second = group[1]
        shared = first.words.keys() & second.words.keys()
        if period is None or _period(second, changes) != period:
            result.dropped_scoring += 1
        elif len(shared) < MIN_SHARED_WORDS:
            result.dropped_short += 1
        else:
            pairs[period].append(Pair(
                account, slug,
                sum(first.words[w] for w in shared) / len(shared),
                sum(second.words[w] for w in shared) / len(shared),
                (second.started_at - first.started_at).total_seconds() / 3600,
                second.finished,
            ))
    if firsts:
        best = max(firsts, key=lambda p: (len({x.account for x in pairs[p]}), len(firsts[p])))
        result.first_tries, result.pairs = firsts[best], pairs[best]
        result.dropped_period = sum(len(p) for p in pairs.values()) - len(result.pairs)
    return result


# Estimating


def _bootstrap(rows: dict, statistic, accounts: int) -> Estimate:
    """`statistic` of the summed rows, with a 95% interval from resampling whole accounts.

    Accounts are resampled, not tries, because one child's tries resemble each other.
    """
    if accounts < MIN_ACCOUNTS:
        return Estimate(accounts)
    table = np.array(list(rows.values()), dtype=float)
    rng = np.random.default_rng(0)
    weights = rng.multinomial(len(table), np.full(len(table), 1 / len(table)), size=BOOTSTRAP_DRAWS)
    with np.errstate(divide="ignore", invalid="ignore"):
        value = statistic(table.sum(axis=0))
        draws = statistic((weights @ table).T)
    if not np.isfinite(value):
        return Estimate(accounts)
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return Estimate(accounts, float(value), float(low), float(high))


def raw_gain(pairs) -> Estimate:
    """Second try minus first, averaged within each account and then over accounts."""
    gains = defaultdict(list)
    for pair in pairs:
        gains[pair.account].append(pair.second - pair.first)
    rows = {account: (sum(g) / len(g), 1) for account, g in gains.items()}
    return _bootstrap(rows, lambda s: s[0] / s[1], len(rows))


def adjusted_gain(pairs, first_tries) -> Estimate:
    """The gain for a try that began at the average first score.

    The app sends children back to patterns they scored low on. Some of those
    lows were bad luck and would rise on their own, so the raw gain is too big.
    This fits second score on first score, which stays valid when the first score
    decides who repeats, and reads the line at the average first score of
    everyone, repeaters or not. With no learning that comes out near zero, unless
    those who come back differ in some way their first score doesn't show.
    """
    tries_per_account = Counter(t.account for t in first_tries)
    # Per account: weight, first score over all first tries, then the pairs' regression sums.
    rows = {account: np.zeros(7) for account in tries_per_account}
    for one in first_tries:
        rows[one.account][:2] += np.array([1, one.score]) / tries_per_account[one.account]
    for p in pairs:
        rows[p.account][2:] += (
            np.array([1, p.first, p.second, p.first**2, p.first * p.second]) / tries_per_account[p.account]
        )

    def gain(s):
        average = s[1] / s[0]
        first, second = s[3] / s[2], s[4] / s[2]
        slope = (s[6] / s[2] - first * second) / (s[5] / s[2] - first**2)
        return second + slope * (average - first) - average

    return _bootstrap(rows, gain, len({p.account for p in pairs}))


# Reporting


def verdict(estimate: Estimate) -> str:
    if estimate.value is None:
        return f"Too few accounts repeated a pattern 12+ hours later (this needs {MIN_ACCOUNTS}). Make no claim."
    if estimate.high < 0:
        return "Scores were lower on the second try. Make no claim."
    if estimate.low <= 0:
        return "No reliable change was found. Make no claim."
    return (
        f"Supported: among {estimate.accounts} accounts that came back to a phonics pattern 12+ hours later, "
        f"sound accuracy on the same words was {estimate.value * 100:.1f} points higher than regression to the "
        f"mean predicts (95% interval {estimate.low * 100:.1f} to {estimate.high * 100:.1f}).\n"
        "This does not show that reading improved. Stronger readers being the ones who come back can look like\n"
        "a gain of about 3 points, the words were already practised, and there is no comparison group."
    )


def _show(label: str, estimate: Estimate) -> str:
    if estimate.value is None:
        return f"  {label}: not estimated ({shown(estimate.accounts)} accounts, needs {MIN_ACCOUNTS})"
    return (
        f"  {label}: {estimate.value * 100:+.1f} points "
        f"(95% interval {estimate.low * 100:+.1f} to {estimate.high * 100:+.1f}, {estimate.accounts} accounts)"
    )


def _average_first_score(first_tries) -> str:
    scores = defaultdict(list)
    for one in first_tries:
        scores[one.account].append(one.score)
    if len(scores) < MIN_ACCOUNTS:
        return f"not shown ({shown(len(scores))} accounts)"
    return f"{100 * sum(sum(s) / len(s) for s in scores.values()) / len(scores):.1f}% ({len(scores)} accounts)"


def report_counts(conn, exclude=()) -> str:
    lines = [f"  {name[0].upper()}{name[1:]}: {n}" for name, n in count_repeats(conn, exclude).items()]
    return "\n".join(["How many repeated a pattern", *lines])


def report(conn, exclude=(), changes=()) -> str:
    found = find_pairs(load_tries(conn, exclude), changes)
    soon = [p for p in found.pairs if p.hours < LATER_HOURS]
    later = [p for p in found.pairs if p.hours >= LATER_HOURS]
    week = [p for p in found.pairs if p.hours >= WEEK_HOURS]
    returned = {p.account for p in later}
    headline = adjusted_gain(later, found.first_tries)
    return "\n".join([
        report_counts(conn, exclude),
        "",
        "Pairs left out",
        f"  Scoring changed between or during the tries: {shown(found.dropped_scoring)}",
        f"  Fewer than {MIN_SHARED_WORDS} words in common: {shown(found.dropped_short)}",
        f"  From a smaller scoring period: {shown(found.dropped_period)}",
        "",
        "Second try against first, same words, share of sounds right",
        _show("Under 12 hours apart, raw", raw_gain(soon)),
        _show("12+ hours apart, raw", raw_gain(later)),
        _show("12+ hours apart, adjusted for regression to the mean", headline),
        _show("7+ days apart, adjusted for regression to the mean", adjusted_gain(week, found.first_tries)),
        "",
        "Who came back (dropout)",
        f"  Average first score, came back 12+ hours later: "
        f"{_average_first_score([t for t in found.first_tries if t.account in returned])}",
        f"  Average first score, did not: "
        f"{_average_first_score([t for t in found.first_tries if t.account not in returned])}",
        f"  Second tries 12+ hours later that were left unfinished: {shown(sum(not p.second_finished for p in later))}",
        "",
        "What this supports",
        verdict(headline),
    ])


def main(argv=None) -> None:
    from scripts.synthetic_readings import SCENARIOS, synthetic_engine

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--synthetic", choices=SCENARIOS, help="made-up data")
    source.add_argument("--sqlite", type=Path, help="a local SQLite file")
    source.add_argument("--live", action="store_true", help=f"the database in {LIVE_URL_VARIABLE}; needs Bruce's approval")
    parser.add_argument("--counts-only", action="store_true", help="only count repeats, and load no scores")
    parser.add_argument("--exclude-account", type=int, action="append", default=[], metavar="ID", help="a test account")
    parser.add_argument(
        "--scoring-change", type=datetime.fromisoformat, action="append", default=[], metavar="DATE",
        help="UTC time a scoring or speech model change went live; tries on either side are not compared",
    )
    parser.add_argument("--accounts", type=int, default=400, help="synthetic accounts to make")
    args = parser.parse_args(argv)

    if args.synthetic:
        engine = synthetic_engine(args.synthetic, args.accounts)
        banner = f"SYNTHETIC DATA ({args.synthetic}). No real child is in these numbers. Do not quote them."
    elif args.sqlite:
        if not args.sqlite.is_file():
            sys.exit(f"{args.sqlite} does not exist")
        engine = create_engine(f"sqlite:///{args.sqlite}")
        banner = "LOCAL DATABASE. These are not real users. Do not quote these numbers."
    else:
        url = os.environ.get(LIVE_URL_VARIABLE) or sys.exit(f"Set {LIVE_URL_VARIABLE} first")
        engine = create_engine(url)
        banner = "LIVE DATABASE"
    with make_read_only(engine).connect() as conn:
        body = report_counts(conn, args.exclude_account) if args.counts_only else report(
            conn, args.exclude_account, args.scoring_change
        )
    print(f"{banner}\n\n{body}\n\n{banner}")


if __name__ == "__main__":
    main()
