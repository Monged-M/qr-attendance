from behave import given, when, then
from services.errors import RuleError
from services.reporting_service import AttendanceReportService


def current_token(context):
    return context.tokens.issue(context.service.get_session(context.sid))


def submit(context, actor, token):
    context.error, context.success = None, False
    try:
        context.service.check_in(actor, token)
        context.success = True
    except RuleError as error:
        context.error = str(error)


def record_count(context):
    return context.case.db.execute('SELECT COUNT(*) FROM attendance_records').fetchone()[0]


@given('a course with an instructor and an enrolled student')
def step_course(context):
    pass  # AttendanceTestCase.setUp already created admin, instructor, student, course and enrollment


@given('the instructor has started an attendance session')
def step_start(context):
    context.sid = context.service.start_session(context.case.teacher, context.case.course)


@given('the student has already checked in')
def step_already(context):
    submit(context, context.case.student, current_token(context))
    assert context.success, context.error


@given('the student holds the QR code issued at the start of the session')
def step_hold_first(context):
    context.held_token = current_token(context)


@given('the student holds the QR code valid at second {second:d}')
def step_hold_at(context, second):
    context.case.clock.advance(second)
    context.held_token = current_token(context)
    context.case.clock.advance(-second)  # submission time is set explicitly in the When step


@given('a registered student who is not enrolled in the course')
def step_outsider(context):
    context.outsider = context.case.actor(context.case.user())


@given('the session is closed with no record for the student')
def step_closed(context):
    context.service.close_session(context.case.teacher, context.sid)


@given("two completed sessions and the student attended only the first")
def step_two_sessions(context):
    case = context.case
    submit(context, case.student, current_token(context))
    assert context.success, context.error
    context.service.close_session(case.teacher, context.sid)
    case.clock.advance(60)
    second = context.service.start_session(case.teacher, case.course)
    context.service.close_session(case.teacher, second)
    case.clock.advance(1)


@when('the student submits the current QR code')
def step_submit_current(context):
    submit(context, context.case.student, current_token(context))


@when('that student submits the current QR code')
def step_outsider_submit(context):
    submit(context, context.outsider, current_token(context))


@when('the student submits it {seconds:d} seconds after the session started')
def step_submit_after(context, seconds):
    context.case.clock.advance(seconds)
    submit(context, context.case.student, context.held_token)


@when('the instructor closes the session')
def step_close(context):
    context.service.close_session(context.case.teacher, context.sid)


@when('the student submits the held QR code')
def step_submit_held(context):
    submit(context, context.case.student, context.held_token)


@when('the instructor marks the student present with the reason "{reason}"')
def step_correct(context, reason):
    context.error, context.success = None, False
    try:
        context.service.correct(context.case.teacher, context.sid, context.case.student_id, 'present', reason)
        context.success = True
    except RuleError as error:
        context.error = str(error)


@then('the student is recorded as present')
def step_present(context):
    row = context.case.db.execute('SELECT status FROM attendance_records WHERE student_id=?', (context.case.student_id,)).fetchone()
    assert row is not None and row['status'] == 'present', f'record: {row and row["status"]}'


@then('the live count shows {present:d} of {total:d} present')
def step_live(context, present, total):
    stats = context.service.live_stats(context.sid)
    assert (stats['present'], stats['total']) == (present, total), stats


@then('the check-in is rejected with "{message}"')
def step_rejected(context, message):
    assert not context.success, 'check-in unexpectedly succeeded'
    assert context.error == message, f'got: {context.error!r}'


@then('the check-in result is "{result}"')
def step_result(context, result):
    actual = 'accepted' if context.success else f'rejected: {context.error}'
    assert actual == result, f'got: {actual!r}'


@then('only {count:d} attendance record exists')
@then('only {count:d} attendance records exist')
def step_count(context, count):
    assert record_count(context) == count, record_count(context)


@then('the audit log shows a change from "{old}" to "{new}" with the reason "{reason}"')
def step_audit(context, old, new, reason):
    rows = context.service.correction_history(context.sid)
    assert len(rows) == 1, len(rows)
    row = rows[0]
    assert (row['previous_status'], row['new_status'], row['reason']) == (old, new, reason), dict(row)
    assert row['instructor_id'] == context.case.teacher_id


@then('the correction is refused')
def step_refused(context):
    assert not context.success and context.error, 'correction should have been refused'


@then("the student's attendance percentage is {percent:f}")
def step_percent(context, percent):
    summary = AttendanceReportService(context.case.db, context.case.clock).student_summary(context.case.student_id, context.case.course)
    assert summary['percentage'] == percent, summary
