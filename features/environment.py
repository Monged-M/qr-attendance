"""behave hooks. The Gherkin steps reuse the unit-test fixtures (temp SQLite DB, FakeClock, helper users)."""
from tests.attendance_base import AttendanceTestCase
from services.attendance_service import AttendanceService
from services.qr_service import QRTokenService


def before_scenario(context, scenario):
    context.case = AttendanceTestCase()
    context.case.setUp()
    case = context.case
    context.tokens = QRTokenService('feature-secret', case.clock)
    context.service = AttendanceService(case.db, case.clock, context.tokens)
    context.sid = None
    context.held_token = None
    context.error = None
    context.success = False


def after_scenario(context, scenario):
    context.case.tearDown()
