"""QR attendance reporting refactor, retaining the rubric's fees.py filename.

Each public report observes the server clock once. The course summary uses one
aggregate query so a larger roster does not produce one history query per user.
The public constructor, methods, row keys and attendance rules match the project.
"""

import sqlite3

from week5.grades import attendance_percentage
from week5.project_context import Actor, Clock, authorized_course, timestamp

HISTORY_QUERY = """
    SELECT s.id AS session_id, s.course_id, s.started_at, s.deadline_at, s.closed_at,
           c.course_code, c.name, c.semester,
           COALESCE(r.status, 'absent') AS attendance_status,
           r.marked_at, r.marking_method
    FROM attendance_sessions s
    JOIN courses c ON c.id = s.course_id
    JOIN enrollments e ON e.course_id = s.course_id
         AND e.student_id = ? AND e.enrolled_at <= s.started_at
    LEFT JOIN attendance_records r ON r.session_id = s.id AND r.student_id = e.student_id
    WHERE (s.status = 'closed' OR s.deadline_at <= ?)
"""

COURSE_SUMMARY_QUERY = """
    SELECT u.id, u.full_name, u.student_number, e.enrolled_at,
           COUNT(s.id) AS total,
           COALESCE(SUM(CASE WHEN r.status = 'present' THEN 1 ELSE 0 END), 0) AS attended
    FROM enrollments e
    JOIN users u ON u.id = e.student_id
    LEFT JOIN attendance_sessions s ON s.course_id = e.course_id
         AND e.enrolled_at <= s.started_at
         AND (s.status = 'closed' OR s.deadline_at <= ?)
    LEFT JOIN attendance_records r ON r.session_id = s.id AND r.student_id = e.student_id
    WHERE e.course_id = ?
    GROUP BY u.id, u.full_name, u.student_number, e.enrolled_at
    ORDER BY u.full_name
"""


def summarize_counts(attended: int, total: int) -> dict:
    """Keep N/A, absence counts and rounding in one place for every report."""
    return {
        "total": total,
        "attended": attended,
        "missed": total - attended,
        "percentage": attendance_percentage(attended, total),
    }


class AttendanceReportService:
    """Read attendance using enrollment-aware, completed-session-only rules."""

    def __init__(self, db: sqlite3.Connection, clock: Clock):
        self.db = db
        self.clock = clock

    def student_history(self, student_id: int, course_id: int | None = None) -> list:
        """List eligible completed sessions, newest first, at one server instant."""
        return self._history_at(student_id, course_id, timestamp(self.clock))

    def _history_at(self, student_id: int, course_id: int | None, observed_at: int) -> list:
        parameters = [student_id, observed_at]
        query = HISTORY_QUERY
        if course_id is not None:
            query += " AND s.course_id = ?"
            parameters.append(course_id)
        query += " ORDER BY s.started_at DESC, s.id DESC"
        return self.db.execute(query, parameters).fetchall()

    def student_summary(self, student_id: int, course_id: int) -> dict:
        """Summarize only sessions included in this student's eligible history."""
        rows = self._history_at(student_id, course_id, timestamp(self.clock))
        attended = sum(row["attendance_status"] == "present" for row in rows)
        return summarize_counts(attended, len(rows))

    def course_report(self, actor: Actor, course_id: int) -> list:
        """Authorize staff and summarize the whole roster at one shared instant."""
        authorized_course(self.db, actor, course_id, staff_only=True)
        observed_at = timestamp(self.clock)
        rows = self.db.execute(COURSE_SUMMARY_QUERY, (observed_at, course_id)).fetchall()
        return [{**dict(row), **summarize_counts(row["attended"], row["total"])} for row in rows]
