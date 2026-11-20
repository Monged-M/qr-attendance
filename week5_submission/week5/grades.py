"""Attendance-percentage kata, retaining the assignment's grades.py filename."""


def attendance_percentage(attended: int, eligible: int) -> float | None:
    """Return a percentage for valid counts, or None for no eligible sessions."""
    if any(not isinstance(value, int) or isinstance(value, bool) for value in (attended, eligible)):
        raise TypeError("Attendance counts must be integers, excluding booleans.")
    if attended < 0 or eligible < 0 or attended > eligible:
        raise ValueError("Require 0 <= attended <= eligible.")
    return round(attended / eligible * 100, 1) if eligible else None
