Feature: QR attendance check-in
  As an instructor I want students to check in with a short-lived signed QR code
  so that attendance is recorded fairly and cannot be reused after the window closes.

  Background:
    Given a course with an instructor and an enrolled student
    And the instructor has started an attendance session

  Scenario: Enrolled student checks in with the current QR code
    When the student submits the current QR code
    Then the student is recorded as present
    And the live count shows 1 of 1 present

  Scenario: Submitting the same check-in twice is rejected
    Given the student has already checked in
    When the student submits the current QR code
    Then the check-in is rejected with "Already marked present."
    And only 1 attendance record exists

  Scenario Outline: The QR code rotates every 30 seconds
    Given the student holds the QR code issued at the start of the session
    When the student submits it <seconds> seconds after the session started
    Then the check-in result is "<result>"

    Examples:
      | seconds | result                         |
      | 29      | accepted                       |
      | 30      | rejected: QR code expired.     |

  Scenario Outline: The ten-minute window closes at exactly 600 seconds
    Given the student holds the QR code valid at second 599
    When the student submits it <seconds> seconds after the session started
    Then the check-in result is "<result>"

    Examples:
      | seconds | result                              |
      | 599     | accepted                            |
      | 600     | rejected: Attendance window ended.  |

  Scenario: A student who is not enrolled cannot check in
    Given a registered student who is not enrolled in the course
    When that student submits the current QR code
    Then the check-in is rejected with "Student not enrolled in this course."
    And only 0 attendance records exist

  Scenario: Closing the session early stops check-in immediately
    Given the student holds the QR code issued at the start of the session
    When the instructor closes the session
    And the student submits the held QR code
    Then the check-in is rejected with "Attendance session closed."

  Scenario: Instructor corrects a missing record and the change is audited
    Given the session is closed with no record for the student
    When the instructor marks the student present with the reason "Paper register verified"
    Then the student is recorded as present
    And the audit log shows a change from "absent" to "present" with the reason "Paper register verified"

  Scenario: A correction without a reason is refused
    Given the session is closed with no record for the student
    When the instructor marks the student present with the reason " "
    Then the correction is refused
    And only 0 attendance records exist

  Scenario: Attendance percentage counts only completed sessions
    Given two completed sessions and the student attended only the first
    Then the student's attendance percentage is 50.0
