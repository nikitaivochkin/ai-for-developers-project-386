import sqlite3
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from database import connect
from generated.models.booking_window import BookingWindow
from generated.models.time_interval import TimeInterval
from meeting_types import get_meeting_type
from problems import ApiProblem
from schedule import clock

MOSCOW = ZoneInfo("Europe/Moscow")
OPENING = time(9)
CLOSING = time(18)
STEP_MINUTES = 15


def booking_window(now: datetime) -> BookingWindow:
    today = now.astimezone(MOSCOW).date()
    return BookingWindow(
        firstDate=datetime.combine(today + timedelta(days=1), time.min, MOSCOW),
        lastDate=datetime.combine(today + timedelta(days=14), time.min, MOSCOW),
    )


def require_bookable_date(day: date, now: datetime) -> None:
    window = booking_window(now)
    if not window.first_date.date() <= day <= window.last_date.date():
        raise ApiProblem("date_outside_booking_window")


def candidate_interval(start: datetime, duration_minutes: int) -> TimeInterval | None:
    if start.utcoffset() is None:
        return None
    local = start.astimezone(MOSCOW)
    closing = datetime.combine(local.date(), CLOSING, MOSCOW)
    end = local + timedelta(minutes=duration_minutes)
    if (
        local.time() < OPENING
        or local.minute % STEP_MINUTES
        or local.second
        or local.microsecond
        or end > closing
    ):
        return None
    return TimeInterval(startAt=local, endAt=end)


def occupied_intervals(
    connection: sqlite3.Connection, start: datetime, end: datetime
) -> list[sqlite3.Row]:
    return connection.execute(
        """SELECT start_utc, end_utc FROM meetings WHERE start_utc < ? AND end_utc > ?""",
        (end.timestamp(), start.timestamp()),
    ).fetchall()


def list_free_intervals(type_id: str, day: date) -> list[TimeInterval]:
    start = datetime.combine(day, OPENING, MOSCOW)
    closing = datetime.combine(day, CLOSING, MOSCOW)
    with connect() as connection:
        meeting_type = get_meeting_type(connection, type_id)
        if meeting_type is None:
            raise ApiProblem("meeting_type_not_found")
        require_bookable_date(day, clock.now())
        occupied = occupied_intervals(connection, start, closing)

    slots = []
    while interval := candidate_interval(start, meeting_type.duration_minutes):
        end = interval.end_at.timestamp()
        begin = start.timestamp()
        if all(row["end_utc"] <= begin or row["start_utc"] >= end for row in occupied):
            slots.append(interval)
        start += timedelta(minutes=STEP_MINUTES)
    return slots
