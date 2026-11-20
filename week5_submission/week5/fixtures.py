"""Small in-memory SQLite fixture using the real project's schema."""

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from week5.project_context import Actor

START = 1_000_000
DEADLINE = START + 600_000_000


class FakeClock:
    """Deterministic microsecond clock; tests never sleep."""

    def __init__(self, microseconds: int):
        self.current = microseconds
        self.calls = 0

    def now(self) -> datetime:
        """Return the configured instant and count observations."""
        self.calls += 1
        return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(microseconds=self.current)


class SequenceClock:
    """Return successive instants to reproduce a deadline crossed mid-report."""

    def __init__(self, *instants: int):
        self.instants = iter(instants)
        self.last = instants[-1]
        self.calls = 0

    def now(self) -> datetime:
        """Advance to the next supplied instant, reusing the final one."""
        self.calls += 1
        self.last = next(self.instants, self.last)
        return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(microseconds=self.last)


def database_fixture() -> sqlite3.Connection:
    """Create one course with two eligible students and one late enrollee."""
    database = sqlite3.connect(":memory:", isolation_level=None)
    database.row_factory = sqlite3.Row
    database.execute("PRAGMA foreign_keys = ON")
    database.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
    for identity, name, role, number in (
        (1, "Teacher", "instructor", None),
        (2, "Administrator", "admin", None),
        (3, "Alice", "student", "S003"),
        (4, "Bob", "student", "S004"),
        (5, "Late student", "student", "S005"),
        (6, "Other teacher", "instructor", None),
    ):
        database.execute(
            "INSERT INTO users(id,full_name,email,student_number,password_hash,role,created_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (identity, name, f"user{identity}@university.edu", number, "test-only", role, 0),
        )
    database.execute(
        "INSERT INTO courses(id,course_code,name,description,semester,created_at) "
        "VALUES(1,'CS301','Software Engineering','','Fall 2026',0)"
    )
    database.execute("INSERT INTO course_instructors(course_id,instructor_id) VALUES(1,1)")
    for student_id, enrolled_at in ((3, START), (4, START), (5, START + 1)):
        database.execute(
            "INSERT INTO enrollments(course_id,student_id,enrolled_at) VALUES(1,?,?)",
            (student_id, enrolled_at),
        )
    database.execute(
        "INSERT INTO attendance_sessions"
        "(id,course_id,instructor_id,started_at,deadline_at,nonce) VALUES(1,1,1,?,?,?)",
        (START, DEADLINE, "fixture-only-randomness-not-used-for-QR"),
    )
    database.execute(
        "INSERT INTO attendance_records(session_id,student_id,status,marked_at,marking_method) "
        "VALUES(1,3,'present',?,'qr')",
        (START + 1,),
    )
    return database


TEACHER = Actor(1, "instructor")
ADMIN = Actor(2, "admin")
STUDENT = Actor(3, "student")
OTHER_TEACHER = Actor(6, "instructor")
