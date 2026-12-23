"""Tests for scripts/usage_stats.py and the signup date it reads.

Run from backend/:  python -m unittest tests.test_usage_stats
"""

import contextlib
import io
import json
import os
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from tests.phonics_helpers import BACKEND, make_class, make_db, make_user

import sqlalchemy as sa  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from auth.auth_handler import create_user  # noqa: E402
from crud.guest_users import record_guest_user, upgrade_guest_user  # noqa: E402
from database import Base  # noqa: E402
from models import FeedbackEntry, Session, User  # noqa: E402
from scripts import usage_stats  # noqa: E402

# A Wednesday. Its week starts Monday 2026-12-21, so the last complete week
# starts on the 14th.
NOW = datetime(2026, 12, 23, 12, 0)


def read(db, user, when, *sentences):
    """One session at `when` (naive UTC, as stored) with these readings."""
    session = Session(user_id=user.id, activity_id=1, created_at=when)
    db.add(session)
    db.flush()
    for sentence in sentences:
        db.add(FeedbackEntry(session_id=session.id, sentence=sentence, created_at=when))
    db.commit()


class CollectTest(unittest.TestCase):
    def setUp(self):
        self.db = make_db()()
        self.addCleanup(self.db.close)

    def collect(self, **kwargs):
        return usage_stats.collect(self.db.connection(), now=NOW, **kwargs)

    def week(self, stats, start):
        return next(w for w in stats["weeks"] if w["week"] == start)

    def test_guests_are_not_accounts(self):
        make_user(self.db, "Maya")
        record_guest_user(self.db, str(uuid.uuid4()))
        record_guest_user(self.db, str(uuid.uuid4()))
        accounts = self.collect()["accounts"]
        self.assertEqual((accounts["real"], accounts["guests"]), (1, 2))

    def test_a_guest_who_signs_up_is_one_account(self):
        guest_id = str(uuid.uuid4())
        record_guest_user(self.db, guest_id)
        upgrade_guest_user(self.db, guest_id, username="leo", email="leo@example.test",
                           full_name="Leo", hashed_password=None)
        accounts = self.collect()["accounts"]
        self.assertEqual((accounts["real"], accounts["guests"]), (1, 0))

    def test_starting_a_session_is_not_reading(self):
        reader, starter = make_user(self.db, "Reader"), make_user(self.db, "Starter")
        make_user(self.db, "Neither")
        read(self.db, reader, NOW, "The cat sat.")
        read(self.db, starter, NOW)
        accounts = self.collect()["accounts"]
        self.assertEqual((accounts["started_session"], accounts["read_aloud"]), (2, 1))

    def test_teachers_and_class_students_are_counted_once_each(self):
        teacher, a, b = (make_user(self.db, n) for n in ("Teacher", "A", "B"))
        make_class(self.db, teacher, a, b)
        make_class(self.db, teacher, a, name="Room 5")
        accounts = self.collect()["accounts"]
        self.assertEqual((accounts["teachers"], accounts["class_students"]), (1, 2))

    def test_words_read_counts_every_reading_of_a_sentence(self):
        maya = make_user(self.db, "Maya")
        read(self.db, maya, NOW, "The cat sat.", "The cat sat.", "It's hot")
        reading = self.collect()["reading"]
        self.assertEqual((reading["readings"], reading["words"]), (3, 8))

    def test_active_reader_windows(self):
        for name, days in (("A", 2), ("B", 8), ("C", 27), ("D", 29)):
            read(self.db, make_user(self.db, name), NOW - timedelta(days=days), "The cat sat.")
        reading = self.collect()["reading"]
        self.assertEqual(reading["readers_last_7_days"], 1)
        self.assertEqual(reading["readers_last_28_days"], 3)
        self.assertEqual(reading["words_last_28_days"], 9)

    def test_weekly_return(self):
        a, b = make_user(self.db, "A"), make_user(self.db, "B")
        read(self.db, a, datetime(2026, 12, 8), "One two.")
        read(self.db, a, datetime(2026, 12, 9), "One two.")
        read(self.db, b, datetime(2026, 12, 13, 23, 59), "One two.")
        read(self.db, a, datetime(2026, 12, 14), "One two.")
        stats = self.collect()
        week = self.week(stats, "2026-12-07")
        self.assertEqual((week["readers"], week["new_readers"], week["returned"]), (2, 2, 1))
        self.assertEqual(self.week(stats, "2026-12-14")["new_readers"], 0)
        self.assertEqual(stats["weekly_return"], {"readers": 2, "returned": 1, "rate": 0.5})

    def test_return_is_unknown_until_the_next_week_is_over(self):
        read(self.db, make_user(self.db, "A"), datetime(2026, 12, 15), "One two.")
        stats = self.collect()
        self.assertIsNone(self.week(stats, "2026-12-14")["returned"])
        self.assertFalse(self.week(stats, "2026-12-21")["complete"])
        self.assertIsNone(stats["weekly_return"]["rate"])

    def test_weeks_without_reading_are_listed(self):
        self.assertEqual([w["week"] for w in self.collect(weeks=3)["weeks"]],
                         ["2026-12-07", "2026-12-14", "2026-12-21"])

    def test_weeks_follow_the_timezone(self):
        # 03:00 UTC on Monday is still Sunday evening in California.
        read(self.db, make_user(self.db, "A"), datetime(2026, 12, 14, 3), "One two.")
        stats = self.collect(tz_name="America/Los_Angeles")
        self.assertEqual(self.week(stats, "2026-12-07")["readers"], 1)

    def test_excluded_accounts_are_left_out_everywhere(self):
        tester, maya = make_user(self.db, "Tester"), make_user(self.db, "Maya")
        make_class(self.db, tester, maya)
        for user in (tester, maya):
            read(self.db, user, NOW, "The cat sat.")
        stats = self.collect(exclude=[tester.id])
        self.assertEqual((stats["accounts"]["real"], stats["accounts"]["teachers"]), (1, 0))
        self.assertEqual((stats["accounts"]["excluded"], stats["reading"]["words"]), (1, 3))

    def test_signups_by_week_with_undated_accounts_reported(self):
        make_user(self.db, "Old")
        new = make_user(self.db, "New")
        new.signed_up_at = datetime(2026, 12, 15)
        self.db.commit()
        stats = self.collect()
        self.assertEqual(self.week(stats, "2026-12-14")["signups"], 1)
        self.assertEqual(stats["accounts"]["undated"], 1)
        # Undated accounts may have joined in any earlier week, so not 0.
        self.assertIsNone(self.week(stats, "2026-12-07")["signups"])
        self.assertEqual(self.week(stats, "2026-12-21")["signups"], 0)

    def test_works_before_the_signup_date_migration(self):
        make_user(self.db, "Maya")
        self.db.execute(sa.text("ALTER TABLE users DROP COLUMN signed_up_at"))
        stats = self.collect()
        self.assertEqual((stats["accounts"]["real"], stats["accounts"]["undated"]), (1, 1))
        self.assertIsNone(stats["weeks"][0]["signups"])


class CommandTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "local.db"
        engine = sa.create_engine(f"sqlite:///{self.path}")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        with sessionmaker(bind=engine)() as db:
            maya = make_user(db, "Maya Okafor")
            read(db, maya, datetime.now(timezone.utc).replace(tzinfo=None), "The cat sat.")

    def run_script(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            usage_stats.main(["--sqlite", str(self.path), *args])
        return out.getvalue()

    def test_connection_refuses_writes(self):
        engine = usage_stats.read_only_engine(f"sqlite:///{self.path}")
        self.addCleanup(engine.dispose)
        with engine.connect() as conn, self.assertRaises(sa.exc.OperationalError):
            conn.execute(sa.text("DELETE FROM users"))

    def test_output_has_counts_and_no_personal_details(self):
        for args in ((), ("--json",)):
            text = self.run_script(*args)
            self.assertNotIn("maya", text.lower())
            self.assertNotIn("cat sat", text)
        self.assertEqual(json.loads(text)["reading"]["words"], 3)

    def test_database_url_is_ignored_without_live(self):
        with mock.patch.dict(os.environ, {"DATABASE_URL": "mysql+pymysql://nobody@db.invalid/x"}):
            self.assertIn("Real accounts", self.run_script())

    def test_missing_local_database_is_an_error_not_a_new_file(self):
        missing = self.path.with_name("missing.db")
        with self.assertRaises(SystemExit):
            usage_stats.main(["--sqlite", str(missing)])
        self.assertFalse(missing.exists())


class SignupDateTest(unittest.TestCase):
    def setUp(self):
        self.db = make_db()()
        self.addCleanup(self.db.close)

    def assertJustNow(self, value):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        self.assertLess(abs(now - value), timedelta(minutes=1))

    def test_new_account_gets_a_signup_date(self):
        user = create_user(self.db, User(username="maya", email="maya@example.test"))
        self.assertJustNow(user.signed_up_at)

    def test_guest_gets_one_only_on_signing_up(self):
        guest_id = str(uuid.uuid4())
        self.assertIsNone(record_guest_user(self.db, guest_id).signed_up_at)
        user = upgrade_guest_user(self.db, guest_id, username="leo", email="leo@example.test",
                                  full_name="Leo", hashed_password=None)
        self.assertJustNow(user.signed_up_at)

    def test_migration_leaves_existing_accounts_undated(self):
        with tempfile.TemporaryDirectory() as folder:
            url = f"sqlite:///{Path(folder) / 'old.db'}"
            engine = sa.create_engine(url)
            Base.metadata.create_all(engine)
            with engine.begin() as conn:
                conn.execute(sa.text("ALTER TABLE users DROP COLUMN signed_up_at"))
                conn.execute(sa.text("INSERT INTO users (username) VALUES ('old')"))
            config = Config()
            config.set_main_option("script_location", str(BACKEND / "alembic"))
            with mock.patch.dict(os.environ, {"DATABASE_URL": url}):
                command.stamp(config, "d4b1a12a7bc9")
                command.upgrade(config, "head")
                with engine.connect() as conn:
                    self.assertEqual(conn.execute(sa.text("SELECT signed_up_at FROM users")).all(), [(None,)])
                command.downgrade(config, "d4b1a12a7bc9")
            columns = {c["name"] for c in sa.inspect(engine).get_columns("users")}
            engine.dispose()
            self.assertNotIn("signed_up_at", columns)


if __name__ == "__main__":
    unittest.main()
