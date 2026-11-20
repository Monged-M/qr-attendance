"""Shared characterization tests plus regressions for the reporting refactor."""

import unittest

from week5.fees import AttendanceReportService
from week5.fixtures import (
    ADMIN,
    DEADLINE,
    OTHER_TEACHER,
    START,
    STUDENT,
    TEACHER,
    FakeClock,
    SequenceClock,
    database_fixture,
)
from week5.legacy_fees import AttendanceReportService as LegacyReportService
from week5.project_context import RuleError


class CharacterizationContract:
    """The same observed contract runs against legacy and refactored services."""

    service_class = LegacyReportService

    def setUp(self):
        self.database = database_fixture()
        self.addCleanup(self.database.close)
        self.clock = FakeClock(DEADLINE)
        self.reports = self.service_class(self.database, self.clock)

    def test_zero_eligible_is_na(self):
        self.assertEqual(
            self.reports.student_summary(5, 1),
            {"total": 0, "attended": 0, "missed": 0, "percentage": None},
        )

    def test_active_checkins_do_not_count_before_deadline(self):
        self.clock.current = DEADLINE - 1
        self.assertEqual(self.reports.student_summary(3, 1)["total"], 0)

    def test_exact_deadline_counts_present_and_missing_as_absent(self):
        self.assertEqual(self.reports.student_summary(3, 1)["percentage"], 100.0)
        self.assertEqual(
            self.reports.student_summary(4, 1),
            {"total": 1, "attended": 0, "missed": 1, "percentage": 0.0},
        )

    def test_explicitly_closed_session_counts_early(self):
        self.clock.current = START + 10
        self.database.execute(
            "UPDATE attendance_sessions SET status='closed',closed_at=? WHERE id=1",
            (self.clock.current,),
        )
        self.assertEqual(self.reports.student_summary(3, 1)["total"], 1)

    def test_enrolled_at_start_is_eligible_but_later_is_not(self):
        self.assertEqual(self.reports.student_summary(3, 1)["total"], 1)
        self.assertEqual(self.reports.student_summary(5, 1)["total"], 0)

    def test_history_shape_and_implicit_absence(self):
        history = self.reports.student_history(4, 1)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["attendance_status"], "absent")
        self.assertIsNone(history[0]["marked_at"])
        self.assertEqual(history[0]["session_id"], 1)
        self.assertEqual(self.reports.student_history(4, 999), [])

    def test_course_report_alphabetical_roster_and_counts(self):
        report = self.reports.course_report(TEACHER, 1)
        self.assertEqual([row["full_name"] for row in report], ["Alice", "Bob", "Late student"])
        self.assertEqual([row["total"] for row in report], [1, 1, 0])
        self.assertEqual([row["attended"] for row in report], [1, 0, 0])

    def test_instructor_ownership_student_denial_and_admin_access(self):
        for actor in (STUDENT, OTHER_TEACHER):
            with self.subTest(actor=actor), self.assertRaises(RuleError):
                self.reports.course_report(actor, 1)
        self.assertEqual(len(self.reports.course_report(ADMIN, 1)), 3)
        with self.assertRaisesRegex(RuleError, "Course not found"):
            self.reports.course_report(ADMIN, 999)

    def test_absent_manual_correction_affects_summary(self):
        self.database.execute("UPDATE attendance_records SET status='absent' WHERE id=1")
        self.assertEqual(self.reports.student_summary(3, 1)["percentage"], 0.0)

    def test_empty_course_roster_has_no_synthetic_student(self):
        self.database.execute("DELETE FROM attendance_records")
        self.database.execute("DELETE FROM enrollments")
        self.assertEqual(self.reports.course_report(TEACHER, 1), [])

    def test_multiple_sessions_rounding_and_history_order(self):
        second_start = DEADLINE + 1
        self.database.execute(
            "INSERT INTO attendance_sessions"
            "(id,course_id,instructor_id,started_at,deadline_at,closed_at,status,nonce) "
            "VALUES(2,1,1,?,?,?,'closed','second-fixture')",
            (second_start, second_start + 600_000_000, second_start + 1),
        )
        self.clock.current = second_start + 1
        self.assertEqual(self.reports.student_summary(3, 1)["percentage"], 50.0)
        self.assertEqual(
            [row["session_id"] for row in self.reports.student_history(3)],
            [2, 1],
        )
        course_report = self.reports.course_report(TEACHER, 1)
        self.assertEqual(course_report[0]["percentage"], 50.0)
        self.assertEqual(course_report[2]["total"], 1)


class LegacyCharacterizationTests(CharacterizationContract, unittest.TestCase):
    """Freeze existing production behavior under a fixed clock."""


class RefactoredCharacterizationTests(CharacterizationContract, unittest.TestCase):
    """Preserve the same behavior after refactoring."""

    service_class = AttendanceReportService


class HiddenBugTests(unittest.TestCase):
    """Reproduce the actual defect and require its deliberate correction."""

    def setUp(self):
        self.database = database_fixture()
        self.addCleanup(self.database.close)

    def test_legacy_can_use_different_denominators_in_one_report(self):
        clock = SequenceClock(DEADLINE - 1, DEADLINE, DEADLINE)
        report = LegacyReportService(self.database, clock).course_report(TEACHER, 1)
        self.assertEqual([row["total"] for row in report], [0, 1, 0])
        self.assertEqual(clock.calls, 3)

    def test_refactored_report_captures_time_once(self):
        clock = SequenceClock(DEADLINE - 1, DEADLINE, DEADLINE)
        report = AttendanceReportService(self.database, clock).course_report(TEACHER, 1)
        self.assertEqual([row["total"] for row in report], [0, 0, 0])
        self.assertEqual(clock.calls, 1)

    def test_refactored_course_query_count_does_not_grow_with_roster(self):
        statements = []
        self.database.set_trace_callback(statements.append)
        AttendanceReportService(self.database, FakeClock(DEADLINE)).course_report(TEACHER, 1)
        selects = [sql for sql in statements if sql.lstrip().upper().startswith("SELECT")]
        # Two ownership SELECTs plus one aggregate, regardless of roster size.
        self.assertEqual(len(selects), 3)
        for student_id in range(10, 30):
            self.database.execute(
                "INSERT INTO users"
                "(id,full_name,email,student_number,password_hash,role,created_at) "
                "VALUES(?,?,?,?,?,'student',0)",
                (
                    student_id,
                    f"Student {student_id}",
                    f"{student_id}@uni.edu",
                    f"S{student_id}",
                    "test-only",
                ),
            )
            self.database.execute(
                "INSERT INTO enrollments(course_id,student_id,enrolled_at) VALUES(1,?,?)",
                (student_id, START),
            )
        statements.clear()
        AttendanceReportService(self.database, FakeClock(DEADLINE)).course_report(TEACHER, 1)
        selects = [sql for sql in statements if sql.lstrip().upper().startswith("SELECT")]
        self.assertEqual(len(selects), 3)


if __name__ == "__main__":
    unittest.main()
