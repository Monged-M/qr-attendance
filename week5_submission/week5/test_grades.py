"""Examples and boundary cases for the attendance-percentage kata."""

import unittest

from week5.grades import attendance_percentage


class AttendancePercentageTests(unittest.TestCase):
    """The kata substitutes attendance counts for the unrelated grades example."""

    def test_no_eligible_sessions_is_not_zero_percent(self):
        self.assertIsNone(attendance_percentage(0, 0))

    def test_valid_percentages_and_one_decimal_rounding(self):
        for attended, eligible, expected in (
            (0, 4, 0.0),
            (1, 4, 25.0),
            (2, 4, 50.0),
            (3, 4, 75.0),
            (4, 4, 100.0),
            (1, 3, 33.3),
            (2, 3, 66.7),
        ):
            with self.subTest(attended=attended, eligible=eligible):
                self.assertEqual(attendance_percentage(attended, eligible), expected)

    def test_invalid_count_ranges(self):
        for attended, eligible in ((-1, 2), (1, -1), (3, 2), (1, 0)):
            with self.subTest(attended=attended, eligible=eligible), self.assertRaises(ValueError):
                attendance_percentage(attended, eligible)

    def test_non_integer_counts_and_booleans_are_rejected(self):
        for attended, eligible in ((True, 2), (1, False), (1.5, 3), (1, "3"), (None, 2)):
            with self.subTest(attended=attended, eligible=eligible), self.assertRaises(TypeError):
                attendance_percentage(attended, eligible)


if __name__ == "__main__":
    unittest.main()
