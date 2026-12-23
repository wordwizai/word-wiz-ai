"""Tests for scripts/reading_improvement.py, on made-up data only.

Run from backend/:  python -m unittest tests.test_reading_improvement
"""

import unittest
from datetime import datetime, timedelta

from tests.phonics_helpers import analysis, make_class, make_db, make_pattern_session, make_user

from models import FeedbackEntry  # noqa: E402
from scripts.reading_improvement import (  # noqa: E402
    Pair,
    Try,
    adjusted_gain,
    count_repeats,
    find_pairs,
    load_tries,
    make_read_only,
    raw_gain,
    report,
    shown,
    verdict,
)
from scripts.synthetic_readings import SCENARIOS, make_tries, write_tries  # noqa: E402

DAY = datetime(2026, 11, 1, 15)
LINE = "cat hat bat mat rat"  # the first line of at-family
LINE_2 = "sat fat pat vat that"


def read(db, session, sentence, pers, at, version=2, inserted=0):
    saved = analysis(list(zip(sentence.lower().strip(".").split(), pers)), inserted)
    if version is not None:
        saved["per_summary"] = {"scoring_version": version}
    db.add(FeedbackEntry(session_id=session.id, sentence=sentence, phoneme_analysis=saved, created_at=at))
    db.commit()


def a_try(account=1, at=DAY, score=0.5, slug="at-family", version=2, words=10, finished=True):
    return Try(account, slug, at, at, finished, {version}, {(0, i): score for i in range(words)})


class DatabaseCase(unittest.TestCase):
    def setUp(self):
        self.db = make_db()()
        self.addCleanup(self.db.close)
        self.conn = self.db.connection()

    def session_read_at(self, user, at, pers=(0, 0, 0, 0, 0), slug="at-family", version=2):
        session = make_pattern_session(self.db, user, slug)
        read(self.db, session, LINE, pers, at, version)
        return session


class LoadTriesTest(DatabaseCase):
    def test_scores_each_word_as_one_minus_its_error_rate(self):
        maya = make_user(self.db, "Maya")
        self.session_read_at(maya, DAY, (0, 0.25, 1, 1.5, 0))
        (found,) = load_tries(self.db.connection())
        self.assertEqual(found.words, {(0, 0): 1, (0, 1): 0.75, (0, 2): 0, (0, 3): 0, (0, 4): 1})
        self.assertEqual(found.started_at, DAY)
        self.assertEqual(found.versions, {2})

    def test_only_the_first_reading_of_a_line_counts(self):
        maya = make_user(self.db, "Maya")
        session = self.session_read_at(maya, DAY, (1, 1, 1, 1, 1))
        read(self.db, session, LINE, (0, 0, 0, 0, 0), DAY + timedelta(minutes=1))
        (found,) = load_tries(self.db.connection())
        self.assertEqual(set(found.words.values()), {0})

    def test_sentence_lines_count_only_pattern_words_and_skip_inserted_sounds(self):
        maya = make_user(self.db, "Maya")
        session = make_pattern_session(self.db, maya, "at-family")
        read(self.db, session, "The cat sat on the mat.", (1, 0, 0, 1, 1, 0), DAY, inserted=2)
        (found,) = load_tries(self.db.connection())
        self.assertEqual(found.words, {(3, 1): 1, (3, 2): 1, (3, 5): 1})

    def test_guests_teachers_and_excluded_accounts_are_left_out(self):
        maya, guest, teacher, tester = (make_user(self.db, n) for n in ("Maya", "Guest", "Teacher", "Tester"))
        guest.is_guest = True
        make_class(self.db, teacher, maya)
        for user in (maya, guest, teacher, tester):
            self.session_read_at(user, DAY)
        found = load_tries(self.db.connection(), exclude=[tester.id])
        self.assertEqual([t.account for t in found], [maya.id])

    def test_a_missing_scoring_version_is_kept_as_unknown(self):
        self.session_read_at(make_user(self.db, "Maya"), DAY, version=None)
        self.assertEqual(load_tries(self.db.connection())[0].versions, {None})

    def test_the_connection_refuses_writes(self):
        from sqlalchemy import create_engine, text
        from sqlalchemy.exc import OperationalError

        engine = make_read_only(create_engine("sqlite://"))
        with engine.connect() as conn, self.assertRaises(OperationalError):
            conn.execute(text("CREATE TABLE t (id INTEGER)"))


class CountRepeatsTest(DatabaseCase):
    def test_counts_repeats_by_gap(self):
        gaps = [None, timedelta(hours=1), timedelta(hours=20), timedelta(days=8)]
        for i, gap in enumerate(gaps):
            user = make_user(self.db, f"Child {i}")
            self.session_read_at(user, DAY)
            make_pattern_session(self.db, user, "an-family")  # opened, never read
            if gap:
                self.session_read_at(user, DAY + gap)
        counts = count_repeats(self.db.connection(), suppress=False)
        self.assertEqual(counts, {
            "accounts that read any pattern": 4,
            "accounts that repeated a pattern": 3,
            "accounts that repeated one 12+ hours later": 2,
            "accounts that repeated one 7+ days later": 1,
            "account-pattern pairs that were repeated": 3,
        })

    def test_small_counts_are_hidden(self):
        self.session_read_at(make_user(self.db, "Maya"), DAY)
        counts = count_repeats(self.db.connection())
        self.assertEqual(counts["accounts that read any pattern"], "fewer than 10")
        self.assertEqual(counts["accounts that repeated a pattern"], "0")
        self.assertEqual((shown(0), shown(9), shown(10)), ("0", "fewer than 10", "10"))

    def test_exclusions_match_the_analysis(self):
        maya, guest, teacher, tester = (make_user(self.db, n) for n in ("Maya", "Guest", "Teacher", "Tester"))
        guest.is_guest = True
        make_class(self.db, teacher, maya)
        for user in (maya, guest, teacher, tester):
            self.session_read_at(user, DAY)
        counts = count_repeats(self.db.connection(), exclude=[tester.id], suppress=False)
        self.assertEqual(counts["accounts that read any pattern"], 1)


class FindPairsTest(unittest.TestCase):
    def test_compares_the_first_try_with_the_second_not_the_best_or_last(self):
        tries = [a_try(at=DAY + timedelta(days=d), score=s) for d, s in ((2, 1.0), (0, 0.4), (1, 0.6))]
        (pair,) = find_pairs(tries).pairs
        self.assertAlmostEqual(pair.first, 0.4)
        self.assertAlmostEqual(pair.second, 0.6)
        self.assertEqual(pair.hours, 24)

    def test_an_unfinished_second_try_is_compared_on_the_words_both_tries_read(self):
        first = a_try()
        first.words = {(0, i): (1.0 if i < 5 else 0.0) for i in range(10)}
        (pair,) = find_pairs([first, a_try(at=DAY + timedelta(days=1), score=1.0, words=5, finished=False)]).pairs
        self.assertEqual((pair.first, pair.second), (1.0, 1.0))
        self.assertFalse(pair.second_finished)

    def test_pairs_with_fewer_than_five_shared_words_are_dropped(self):
        found = find_pairs([a_try(), a_try(at=DAY + timedelta(days=1), words=4)])
        self.assertEqual((found.pairs, found.dropped_short), ([], 1))

    def test_pairs_across_a_scoring_version_are_dropped(self):
        found = find_pairs([a_try(version=1), a_try(at=DAY + timedelta(days=1))])
        self.assertEqual((found.pairs, found.dropped_scoring), ([], 1))

    def test_pairs_across_a_dated_scoring_change_are_dropped(self):
        tries = [a_try(), a_try(at=DAY + timedelta(days=2))]
        self.assertEqual(len(find_pairs(tries).pairs), 1)
        found = find_pairs(tries, changes=[DAY + timedelta(days=1)])
        self.assertEqual((found.pairs, found.dropped_scoring), ([], 1))

    def test_a_session_resumed_across_a_scoring_change_is_dropped(self):
        first = a_try()
        first.last_at = DAY + timedelta(days=2)
        found = find_pairs([first, a_try(at=DAY + timedelta(days=3))], changes=[DAY + timedelta(days=1)])
        self.assertEqual(found.dropped_scoring, 1)

    def test_only_the_largest_scoring_period_is_analysed(self):
        tries = []
        for account in range(3):
            version = 1 if account == 0 else 2
            tries += [a_try(account, version=version), a_try(account, DAY + timedelta(days=1), version=version)]
        found = find_pairs(tries)
        self.assertEqual({p.account for p in found.pairs}, {1, 2})
        self.assertEqual({t.account for t in found.first_tries}, {1, 2})


class EstimateTest(unittest.TestCase):
    def test_raw_gain_weighs_accounts_equally(self):
        pairs = [Pair(1, str(i), 0.5, 0.6, 24, True) for i in range(50)]
        pairs += [Pair(account, "a", 0.5, 0.9, 24, True) for account in range(2, 31)]
        self.assertAlmostEqual(raw_gain(pairs).value, (0.1 + 29 * 0.4) / 30)

    def gains(self, scenario):
        found = find_pairs(make_tries(scenario, 3000, seed=1))
        later = [p for p in found.pairs if p.hours >= 12]
        return raw_gain(later).value, adjusted_gain(later, found.first_tries).value

    def test_regression_to_the_mean_looks_like_a_gain_until_it_is_adjusted(self):
        raw, adjusted = self.gains("no_change")
        self.assertGreater(raw, 0.02)
        self.assertLess(abs(adjusted), 0.015)

    def test_a_real_gain_survives_the_adjustment(self):
        # The true gain for an average account in this scenario is 4.9 points.
        raw, adjusted = self.gains("practice_gain")
        self.assertGreater(raw, 0.07)
        self.assertAlmostEqual(adjusted, 0.049, delta=0.015)

    def test_stronger_readers_coming_back_still_looks_like_a_gain(self):
        # A known limit that docs/READING_IMPROVEMENT.md and verdict() both state.
        self.assertGreater(self.gains("motivated_return")[1], 0.015)

    def test_too_few_accounts_give_no_estimate(self):
        pairs = [Pair(i, "a", 0.5, 0.6, 24, True) for i in range(29)]
        self.assertIsNone(raw_gain(pairs).value)


class VerdictTest(unittest.TestCase):
    def test_wording_follows_the_evidence(self):
        from scripts.reading_improvement import Estimate

        self.assertIn("Too few", verdict(Estimate(12)))
        self.assertIn("No reliable change", verdict(Estimate(50, 0.03, -0.01, 0.07)))
        self.assertIn("lower", verdict(Estimate(50, -0.03, -0.05, -0.01)))
        claim = verdict(Estimate(50, 0.05, 0.02, 0.08))
        self.assertIn("50 accounts", claim)
        self.assertIn("does not show that reading improved", claim)


class SyntheticTest(DatabaseCase):
    def test_every_scenario_survives_a_round_trip_through_the_database(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario):
                engine_db = make_db()()
                self.addCleanup(engine_db.close)
                made = make_tries(scenario, 40, seed=1)
                write_tries(engine_db.connection(), made)
                loaded = load_tries(engine_db.connection())
                self.assertEqual(len(loaded), len(made))
                self.assertAlmostEqual(sum(t.score for t in loaded), sum(t.score for t in made), places=2)

    def test_the_report_names_no_account(self):
        write_tries(self.db.connection(), make_tries("no_change", 200, seed=1))
        text = report(self.db.connection())
        self.assertIn("Accounts that read any pattern", text)
        self.assertNotIn("synthetic-", text)


if __name__ == "__main__":
    unittest.main()
