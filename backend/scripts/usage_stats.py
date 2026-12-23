"""Count real usage: accounts, active readers, words read and weekly return.

    cd backend
    python scripts/usage_stats.py                  # the local dev database (dev/dev.db)
    python scripts/usage_stats.py --sqlite my.db   # another SQLite file
    python scripts/usage_stats.py --live           # DATABASE_URL, which is production in backend/.env

It only reads. SQLite files are opened read-only and MySQL sessions are put in
READ ONLY mode, so the database refuses a write. The output is counts, with no
names, emails or sentences. What each number means, and what it doesn't, is in
docs/usage-stats.md. Keep that file in step with this one.
"""

import argparse
import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import sqlalchemy as sa

BACKEND_DIR = Path(__file__).resolve().parent.parent
DEV_DB = BACKEND_DIR / "dev" / "dev.db"
TABLES = ["users", "sessions", "feedback_entries", "classes", "class_memberships"]


def read_only_engine(url):
    """An engine whose connections can't write."""
    url = sa.make_url(url)
    backend = url.get_backend_name()
    if backend == "sqlite":
        uri = Path(url.database).resolve().as_uri() + "?mode=ro"
        return sa.create_engine("sqlite://", creator=lambda: sqlite3.connect(uri, uri=True),
                                poolclass=sa.pool.NullPool)
    if backend == "mysql":
        engine = sa.create_engine(url)

        @sa.event.listens_for(engine, "connect")
        def refuse_writes(connection, _record):
            with connection.cursor() as cursor:
                cursor.execute("SET SESSION TRANSACTION READ ONLY")

        return engine
    raise SystemExit(f"Don't know how to open {backend} read-only.")


def collect(conn, *, now=None, tz_name="UTC", weeks=8, exclude=()):
    """Every number in the report, as a JSON-ready dict.

    now: naive UTC, like the stored timestamps. exclude: user ids to leave out
    of everything (test accounts).
    """
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    tz = ZoneInfo(tz_name)

    # Reflected rather than imported from models, so this runs whether or not
    # the database has had the signed_up_at migration.
    metadata = sa.MetaData()
    metadata.reflect(conn, only=TABLES)
    users, sessions, entries, classes, memberships = (metadata.tables[t] for t in TABLES)
    has_signup_date = "signed_up_at" in users.c

    def local_day(stamp) -> date:
        return stamp.replace(tzinfo=timezone.utc).astimezone(tz).date()

    def week_of(stamp) -> date:
        day = local_day(stamp)
        return day - timedelta(days=day.weekday())

    signed_up = users.c.signed_up_at if has_signup_date else sa.null()
    rows = conn.execute(sa.select(users.c.id, users.c.is_guest, signed_up)).all()
    excluded = {row[0] for row in rows} & set(exclude)
    guests = {user_id for user_id, is_guest, _ in rows if is_guest} - excluded
    real = {row[0] for row in rows} - guests - excluded
    signup_dates = [stamp for user_id, _, stamp in rows if user_id in real and stamp]

    def real_ids(column):
        return real & set(conn.scalars(sa.select(column).distinct()))

    readings = [
        (user_id, stamp, len((sentence or "").split()))
        for user_id, stamp, sentence in conn.execute(
            sa.select(sessions.c.user_id, sa.func.coalesce(entries.c.created_at, sessions.c.created_at), entries.c.sentence)
            .join_from(entries, sessions, entries.c.session_id == sessions.c.id)
        )
        if user_id in real
    ]

    def since(days):
        start = now - timedelta(days=days)
        return [r for r in readings if start <= r[1] <= now]

    # Weeks run Monday to Sunday in tz.
    readers, week_readings, week_words = defaultdict(set), Counter(), Counter()
    first_week = {}
    for user_id, stamp, words in readings:
        week = week_of(stamp)
        readers[week].add(user_id)
        week_readings[week] += 1
        week_words[week] += words
        first_week[user_id] = min(week, first_week.get(user_id, week))
    new_readers = Counter(first_week.values())
    signups = Counter(week_of(stamp) for stamp in signup_dates)
    # Accounts without a date joined before dating began, in weeks we can't name,
    # so those weeks show no signup count rather than a wrong 0.
    dated_from = week_of(min(signup_dates)) if signup_dates else date.max
    if len(signup_dates) == len(real):
        dated_from = date.min

    this_week = week_of(now)
    report = []
    for back in range(weeks - 1, -1, -1):
        week = this_week - timedelta(weeks=back)
        report.append({
            "week": week.isoformat(),
            "complete": back > 0,
            "signups": signups[week] if week >= dated_from else None,
            "readers": len(readers[week]),
            "new_readers": new_readers[week],
            "readings": week_readings[week],
            "words": week_words[week],
            # Unknown until the following week is over too.
            "returned": len(readers[week] & readers[week + timedelta(weeks=1)]) if back > 1 else None,
        })
    settled = [w for w in report if w["returned"] is not None]
    came = sum(w["readers"] for w in settled)
    returned = sum(w["returned"] for w in settled)

    last_28 = since(28)
    return {
        "as_of_utc": now.isoformat(timespec="seconds"),
        "timezone": tz_name,
        "accounts": {
            "real": len(real),
            "guests": len(guests),
            "excluded": len(excluded),
            "undated": len(real) - len(signup_dates),
            "started_session": len(real_ids(sessions.c.user_id)),
            "read_aloud": len({r[0] for r in readings}),
            "teachers": len(real_ids(classes.c.teacher_id)),
            "class_students": len(real_ids(memberships.c.student_id)),
        },
        "reading": {
            "readings": len(readings),
            "words": sum(r[2] for r in readings),
            "readers_last_7_days": len({r[0] for r in since(7)}),
            "readers_last_28_days": len({r[0] for r in last_28}),
            "words_last_28_days": sum(r[2] for r in last_28),
        },
        "weekly_return": {
            "readers": came,
            "returned": returned,
            "rate": round(returned / came, 3) if came else None,
        },
        "weeks": report,
    }


def render(stats):
    accounts, reading, back = stats["accounts"], stats["reading"], stats["weekly_return"]

    def line(label, value):
        return f"  {label:<44}{value:>9,}"

    def cell(value):
        return "-" if value is None else f"{value:,}"

    out = [
        f"Word Wiz usage, {stats['as_of_utc']} UTC (weeks in {stats['timezone']})",
        "",
        "Accounts",
        line("Real accounts (signed up)", accounts["real"]),
        line("  started a session", accounts["started_session"]),
        line("  read at least one sentence", accounts["read_aloud"]),
        line("  own a class (teachers)", accounts["teachers"]),
        line("  joined a class (students)", accounts["class_students"]),
        line("  signup date unknown", accounts["undated"]),
        line("Guest rows from /try, NOT counted above", accounts["guests"]),
        line("Test accounts left out", accounts["excluded"]),
        "",
        "Reading (real accounts only)",
        line("Active readers, last 7 days", reading["readers_last_7_days"]),
        line("Active readers, last 28 days", reading["readers_last_28_days"]),
        line("Words read, last 28 days", reading["words_last_28_days"]),
        line("Words read, all time", reading["words"]),
        line("Readings, all time", reading["readings"]),
        "",
        f"{'Week of':<12}{'signups':>9}{'readers':>9}{'new':>6}{'readings':>10}{'words':>9}{'returned':>10}",
    ]
    for w in stats["weeks"]:
        out.append(
            f"{w['week']:<12}{cell(w['signups']):>9}{w['readers']:>9,}{w['new_readers']:>6,}"
            f"{w['readings']:>10,}{w['words']:>9,}{cell(w['returned']):>10}"
            + ("" if w["complete"] else "  so far")
        )
    rate = "not enough data" if back["rate"] is None else f"{back['rate']:.0%} ({back['returned']} of {back['readers']})"
    out += ["", f"Read again the following week, over the weeks above: {rate}"]
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    where = parser.add_mutually_exclusive_group()
    where.add_argument("--sqlite", type=Path, default=DEV_DB, help="SQLite file to read (default: dev/dev.db)")
    where.add_argument("--live", action="store_true", help="read DATABASE_URL (production, with the usual backend/.env)")
    parser.add_argument("--weeks", type=int, default=8, help="weeks to list, this one included (default 8)")
    parser.add_argument("--tz", default="UTC", help="timezone that weeks start in, e.g. America/Los_Angeles")
    parser.add_argument("--exclude", type=int, nargs="+", default=[], metavar="USER_ID", help="test accounts to leave out")
    parser.add_argument("--json", action="store_true", help="print JSON instead of the table")
    args = parser.parse_args(argv)

    if args.live:
        import dotenv

        dotenv.load_dotenv(BACKEND_DIR / ".env")
        url = os.getenv("DATABASE_URL") or sys.exit("DATABASE_URL is not set.")
    else:
        if not args.sqlite.is_file():
            sys.exit(f"No database at {args.sqlite}. Start dev_server.py once to make the local one.")
        url = sa.URL.create("sqlite", database=str(args.sqlite))

    engine = read_only_engine(url)
    try:
        with engine.connect() as conn:
            stats = collect(conn, tz_name=args.tz, weeks=args.weeks, exclude=args.exclude)
    finally:
        engine.dispose()
    print(json.dumps(stats, indent=2) if args.json else render(stats))


if __name__ == "__main__":
    main()
