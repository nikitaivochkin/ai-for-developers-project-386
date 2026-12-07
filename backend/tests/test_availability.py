import sqlite3
from datetime import datetime

from conftest import LiveServer


def test_window_moves_at_moscow_midnight(live_server: LiveServer) -> None:
    assert live_server.request("GET", "/api/booking-window") == (
        200,
        {
            "firstDate": "2026-12-08T00:00:00+03:00",
            "lastDate": "2026-12-21T00:00:00+03:00",
        },
    )

    live_server.set_now("2026-12-07T21:00:00Z")
    assert live_server.request("GET", "/api/booking-window") == (
        200,
        {
            "firstDate": "2026-12-09T00:00:00+03:00",
            "lastDate": "2026-12-22T00:00:00+03:00",
        },
    )


def add_type(server: LiveServer, type_id: str, minutes: int) -> None:
    with sqlite3.connect(server.database) as connection:
        connection.execute(
            "INSERT INTO meeting_types (id, name, duration_minutes) VALUES (?, ?, ?)",
            (type_id, type_id, minutes),
        )


def test_twenty_minute_slots_through_last_evening(live_server: LiveServer) -> None:
    add_type(live_server, "consult", 20)
    status, slots = live_server.request(
        "GET", "/api/meeting-types/consult/slots?date=2026-12-21"
    )
    assert status == 200
    assert isinstance(slots, list)
    assert slots[0] == {
        "startAt": "2026-12-21T09:00:00+03:00",
        "endAt": "2026-12-21T09:20:00+03:00",
    }
    assert slots[-1] == {
        "startAt": "2026-12-21T17:30:00+03:00",
        "endAt": "2026-12-21T17:50:00+03:00",
    }
    starts = [slot["startAt"][11:16] for slot in slots]
    assert starts == [
        f"{hour:02}:{minute:02}"
        for hour in range(9, 18)
        for minute in (0, 15, 30, 45)
        if (hour, minute) <= (17, 30)
    ]


def add_meeting(server: LiveServer, type_id: str, start: str, end: str) -> None:
    with sqlite3.connect(server.database) as connection:
        connection.execute(
            """INSERT INTO meetings (id, meeting_type_id, start_utc, end_utc, guest_name, email)
               VALUES ('anna', ?, ?, ?, 'Анна', 'anna@example.com')""",
            (
                type_id,
                datetime.fromisoformat(start).timestamp(),
                datetime.fromisoformat(end).timestamp(),
            ),
        )


def test_other_type_blocks_overlaps_but_allows_touching(
    live_server: LiveServer,
) -> None:
    add_type(live_server, "intro", 30)
    add_type(live_server, "consult", 45)
    add_meeting(live_server, "intro", "2026-12-08T07:00:00Z", "2026-12-08T07:30:00Z")
    status, slots = live_server.request(
        "GET", "/api/meeting-types/consult/slots?date=2026-12-08"
    )
    assert status == 200
    assert isinstance(slots, list)
    assert [(slot["startAt"][11:16], slot["endAt"][11:16]) for slot in slots[:3]] == [
        ("09:00", "09:45"),
        ("09:15", "10:00"),
        ("10:30", "11:15"),
    ]


def test_fully_booked_day_returns_empty_list(live_server: LiveServer) -> None:
    add_type(live_server, "day", 540)
    add_meeting(
        live_server, "day", "2026-12-08T09:00:00+03:00", "2026-12-08T18:00:00+03:00"
    )
    assert live_server.request(
        "GET", "/api/meeting-types/day/slots?date=2026-12-08"
    ) == (200, [])


def test_slot_date_is_required(live_server: LiveServer) -> None:
    add_type(live_server, "intro", 30)
    status, problem = live_server.request("GET", "/api/meeting-types/intro/slots")
    assert status == 422
    assert isinstance(problem, dict)
    assert problem["code"] == "validation_failed"
    [error] = problem["errors"]
    assert (error["in"], error["name"], error["code"]) == ("query", "date", "required")


def test_slot_date_accepts_only_full_calendar_dates(live_server: LiveServer) -> None:
    add_type(live_server, "intro", 30)
    for invalid in ("2026-12-08T00:00:00", "1796688000", "2026-02-30"):
        status, problem = live_server.request(
            "GET", f"/api/meeting-types/intro/slots?date={invalid}"
        )
        assert status == 422
        assert isinstance(problem, dict)
        assert problem["code"] == "validation_failed"
        [error] = problem["errors"]
        assert (error["in"], error["name"], error["code"]) == (
            "query",
            "date",
            "invalid_value",
        )


def test_previous_first_day_expires_at_midnight(live_server: LiveServer) -> None:
    add_type(live_server, "intro", 30)
    live_server.set_now("2026-12-07T21:00:00Z")
    status, problem = live_server.request(
        "GET", "/api/meeting-types/intro/slots?date=2026-12-08"
    )
    assert status == 409
    assert isinstance(problem, dict)
    assert problem["code"] == "date_outside_booking_window"


def test_unknown_type_is_not_found(live_server: LiveServer) -> None:
    status, problem = live_server.request(
        "GET", "/api/meeting-types/missing/slots?date=2026-12-08"
    )
    assert status == 404
    assert isinstance(problem, dict)
    assert problem["code"] == "meeting_type_not_found"
