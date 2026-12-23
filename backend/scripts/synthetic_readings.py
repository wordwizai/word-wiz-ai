"""Made-up phonics practice for testing scripts/reading_improvement.py. No real child is in it.

Each scenario fixes the truth, so the analysis can be checked against it. In all
of them a session has its own luck (a bad microphone, a tired child), and a low
score makes coming back to a pattern much more likely, as the app encourages.
"""

from datetime import datetime, timedelta

import numpy as np
from core.phonics_data import all_patterns
from core.phonics_scoring import CORRECT_PER, MASTERY, normalize_word
from scripts.reading_improvement import Try
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

SCENARIOS = {
    "no_change": "nobody improves",
    "practice_gain": "children improve on the patterns they repeat",
    "motivated_return": "nobody improves, but stronger readers come back more",
}
START = datetime(2026, 10, 10, 15)


def _pattern_positions(pattern) -> list:
    """(line, position) of every word that practises the pattern."""
    words = {normalize_word(word) for word in pattern["words"]}
    return [
        (line, position)
        for line, sentence in enumerate(pattern["lines"])
        for position, word in enumerate(sentence.split())
        if line < pattern["word_line_count"] or normalize_word(word) in words
    ]


def make_tries(scenario: str, accounts: int, seed: int = 0) -> list[Try]:
    if scenario not in SCENARIOS:
        raise ValueError(scenario)
    rng = np.random.default_rng(seed)
    patterns = list(all_patterns().items())
    difficulty = np.random.default_rng(99).normal(0, 0.4, len(patterns))
    tries = []
    for account in range(1, accounts + 1):
        ability = rng.normal(1.2, 0.8)
        at = START + timedelta(days=rng.uniform(0, 30))
        for index in range(1 + rng.geometric(0.3)):
            slug, pattern = patterns[index]
            positions = _pattern_positions(pattern)
            fit = rng.normal(0, 0.5)
            for attempt in range(4):
                skill = ability + fit - difficulty[index] + rng.normal(0, 0.5)
                if scenario == "practice_gain":
                    skill += 0.5 * attempt
                right = rng.random(len(positions)) < 1 / (1 + np.exp(-skill))
                pers = np.where(right, 0.0, rng.choice([0.3333, 0.6667, 1.0], len(positions)))
                finished = attempt == 0 or rng.random() > 0.15
                keep = positions if finished else [p for p in positions if p[0] < 2]
                words = {p: 1 - float(per) for p, per in zip(positions, pers) if p in keep}
                tries.append(Try(account, slug, at, at, finished, {2}, words))
                mastered = np.mean(pers < CORRECT_PER) >= MASTERY
                chance = 0.08 if mastered else 0.6
                if scenario == "motivated_return":
                    chance *= 2 / (1 + np.exp(-2 * (ability + fit - 1.2)))
                at += timedelta(hours=rng.uniform(0.1, 2)) if rng.random() < 0.3 else timedelta(days=rng.uniform(1, 14))
                if rng.random() > chance:
                    break
    return tries


def write_tries(conn, tries) -> None:
    """Save tries as the app would, in the models' own tables."""
    import models  # noqa: F401  (registers the tables)
    from database import Base

    tables = Base.metadata.tables
    conn.execute(tables["activities"].insert(), [{
        "id": 1, "title": "Phonics path", "description": "", "emoji_icon": "Blocks",
        "activity_type": "phonics-pattern", "activity_settings": {},
    }])
    conn.execute(tables["users"].insert(), [
        {"id": account, "username": f"synthetic-{account}", "is_guest": False}
        for account in sorted({t.account for t in tries})
    ])
    sessions, scores, readings = [], [], []
    for session_id, one in enumerate(tries, start=1):
        sessions.append({
            "id": session_id, "user_id": one.account, "activity_id": 1,
            "created_at": one.started_at, "is_completed": int(one.finished),
        })
        scores.append({
            "session_id": session_id, "pattern_slug": one.slug,
            "completed_at": one.last_at if one.finished else None,
        })
        lines = all_patterns()[one.slug]["lines"]
        for line in sorted({line for line, _ in one.words}):
            words = [word.strip(".,!?").lower() for word in lines[line].split()]
            readings.append({
                "session_id": session_id, "sentence": lines[line], "created_at": one.started_at,
                "phoneme_analysis": {
                    "pronunciation_dataframe": {
                        "ground_truth_word": {str(i): word for i, word in enumerate(words)},
                        "per": {str(i): round(1 - one.words.get((line, i), 1), 4) for i in range(len(words))},
                    },
                    "per_summary": {"scoring_version": next(iter(one.versions))},
                },
            })
    conn.execute(tables["sessions"].insert(), sessions)
    conn.execute(tables["pattern_sessions"].insert(), scores)
    conn.execute(tables["feedback_entries"].insert(), readings)


def synthetic_engine(scenario: str, accounts: int):
    """An in-memory database holding one scenario."""
    import os

    # Set before models imports database.py, so it can't reach the real one.
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    import models  # noqa: F401
    from database import Base

    engine = create_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with engine.begin() as conn:
        write_tries(conn, make_tries(scenario, accounts))
    return engine
