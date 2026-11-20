"""Portable equivalents of the project's existing clock and permission helpers.

Flask globals are deliberately unnecessary: the reporting service accepts an
explicit SQLite connection, actor and UTC-aware clock, just like the project.
"""

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol


class RuleError(ValueError):
    """Expected domain or authorization rejection."""


class Clock(Protocol):
    """An injectable source of UTC-aware server time."""

    def now(self) -> datetime:
        """Return the current timezone-aware instant."""


@dataclass(frozen=True)
class Actor:
    """The authenticated identity fields used by course authorization."""

    id: int
    role: str


def timestamp(clock: Clock) -> int:
    """Convert aware time to integer Unix microseconds without float rounding."""
    current = clock.now()
    if current.tzinfo is None:
        raise ValueError("Clock must be timezone-aware")
    elapsed = current.astimezone(UTC) - datetime(1970, 1, 1, tzinfo=UTC)
    return (elapsed.days * 86_400 + elapsed.seconds) * 1_000_000 + elapsed.microseconds


def authorized_course(
    database: sqlite3.Connection, actor: Actor, course_id: int, staff_only: bool = False
) -> sqlite3.Row:
    """Preserve the production service's course-existence and ownership rules."""
    course = database.execute("SELECT * FROM courses WHERE id=?", (course_id,)).fetchone()
    if course is None:
        raise RuleError("Course not found.")
    if actor.role == "admin":
        return course
    if actor.role == "instructor":
        allowed = database.execute(
            "SELECT 1 FROM course_instructors WHERE course_id=? AND instructor_id=?",
            (course_id, actor.id),
        ).fetchone()
    else:
        allowed = (
            not staff_only
            and database.execute(
                "SELECT 1 FROM enrollments WHERE course_id=? AND student_id=?",
                (course_id, actor.id),
            ).fetchone()
        )
    if not allowed:
        raise RuleError("You do not have permission to manage or view this course.")
    return course
