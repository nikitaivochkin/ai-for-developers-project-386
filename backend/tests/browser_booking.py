"""Calendar acceptance in Chromium with independent owner and guest sessions."""

import os
import socket
import subprocess
import time
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import pytest
from conftest import LiveServer
from playwright.sync_api import Locator, Page, Request, expect, sync_playwright


@pytest.fixture
def frontend_url(
    live_server: LiveServer, free_tcp_port: int, tmp_path: Path
) -> Iterator[str]:
    frontend = Path(__file__).resolve().parents[2] / "frontend"
    host = "127.0.0.1"
    server = subprocess.Popen(
        [
            frontend / "node_modules/.bin/vite",
            "--host",
            host,
            "--port",
            str(free_tcp_port),
            "--strictPort",
        ],
        cwd=frontend,
        env={
            **os.environ,
            "CALENDAR_API_ORIGIN": f"http://{host}:{live_server.port}",
            "CALENDAR_VITE_CACHE_DIR": str(tmp_path / "vite-cache"),
        },
    )
    try:
        deadline = time.monotonic() + 30
        while server.poll() is None:
            try:
                with socket.create_connection((host, free_tcp_port), timeout=0.5):
                    break
            except OSError:
                if time.monotonic() >= deadline:
                    pytest.fail("Vite did not start within 30 seconds")
                time.sleep(0.1)
        else:
            pytest.fail(f"Vite exited with status {server.returncode}")
        yield f"http://{host}:{free_tcp_port}"
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


def choose_slot(
    page: Page, frontend_url: str, type_name: str, day: str, slot: str
) -> None:
    page.goto(frontend_url + "/booking")
    page.get_by_role("button", name=type_name, exact=True).click()
    page.get_by_role("button", name=day, exact=True).click()
    page.get_by_role("button", name=slot, exact=True).click()
    page.get_by_role("button", name="Продолжить").click()


def assert_same_row(*panels: Locator) -> None:
    previous_right = None
    top = None
    for panel in panels:
        box = panel.bounding_box()
        assert box is not None
        if previous_right is not None:
            assert previous_right < box["x"]
            assert box["y"] == top
        previous_right = box["x"] + box["width"]
        top = box["y"]


def test_owner_sees_the_guests_confirmed_booking(
    frontend_url: str, live_server: LiveServer
) -> None:
    # In Moscow it is already December 8, while the guest's device is on December 7.
    now = datetime.fromisoformat("2026-12-07T22:00:00+00:00")
    live_server.set_now(now.isoformat())
    meeting_time = "9 декабря 2026 г., 10:00–10:30 по Москве"
    guest_email = "anna?team@example.com"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        owner = browser.new_page(timezone_id="America/Los_Angeles")
        owner.clock.set_fixed_time(now)
        owner.goto(frontend_url + "/meeting-types")
        expect(owner.get_by_text("Пока нет типов встреч.")).to_be_visible()
        owner.get_by_label("Идентификатор").fill("intro")
        owner.get_by_label("Название").fill("Знакомство")
        owner.get_by_label("Длительность, мин").fill("30")
        owner.get_by_role("button", name="Создать тип встречи").click()
        expect(owner.get_by_role("heading", name="Знакомство")).to_be_visible()

        guest = browser.new_page(
            timezone_id="America/Los_Angeles", viewport={"width": 1400, "height": 1050}
        )
        guest.clock.set_fixed_time(now)
        guest.goto(frontend_url + "/booking")
        meeting_type = guest.get_by_role("button", name="Знакомство")
        meeting_type.click()
        guest.get_by_role("button", name="Назад").click()
        meeting_type.click()
        summary = guest.get_by_role("region", name="Информация")
        calendar = guest.get_by_role("region", name="Календарь")
        slots = guest.get_by_role("region", name="Статус слотов")
        form = guest.get_by_role("form", name="Подтверждение записи")
        proceed = guest.get_by_role("button", name="Продолжить")
        first_choice = slots.get_by_role("button", name="09:00–09:30")
        expect(proceed).to_be_disabled()
        first_choice.click()
        expect(first_choice).to_have_attribute("aria-pressed", "true")
        expect(summary.get_by_text("09:00–09:30")).to_be_visible()
        expect(proceed).to_be_enabled()
        expect(form).to_have_count(0)
        assert_same_row(summary, calendar, slots)

        proceed.click()
        expect(calendar).to_have_count(0)
        expect(slots).to_have_count(0)
        assert_same_row(summary, form)
        for value in ("среда, 9 декабря", "09:00–09:30", "30 мин", "35"):
            expect(summary.get_by_text(value, exact=True)).to_be_visible()
        guest.get_by_label("Имя").fill("Анна")
        guest.get_by_label("Email").fill(guest_email)
        form.get_by_role("button", name="Изменить").click()
        expect(form).to_have_count(0)
        expect(
            calendar.get_by_role("button", name="9 декабря", exact=True)
        ).to_have_attribute("aria-pressed", "true")
        expect(first_choice).to_have_attribute("aria-pressed", "true")
        slots.get_by_role("button", name="10:00–10:30").click()
        proceed.click()
        expect(summary.get_by_text("10:00–10:30")).to_be_visible()
        expect(guest.get_by_label("Имя")).to_have_value("Анна")
        expect(guest.get_by_label("Email")).to_have_value(guest_email)
        guest.get_by_role("button", name="Подтвердить запись").click()
        confirmation = guest.get_by_role("region", name="Запись подтверждена")
        expect(confirmation.get_by_text("Знакомство", exact=True)).to_be_visible()
        expect(confirmation.get_by_text(meeting_time, exact=True)).to_be_visible()

        owner.get_by_role("link", name="Предстоящие встречи").click()
        meetings = owner.get_by_role("list", name="Предстоящие встречи")
        meeting = meetings.get_by_role("listitem")
        expect(meeting).to_have_count(1)
        expect(meeting.get_by_role("heading", name="Знакомство")).to_be_visible()
        expect(meeting.get_by_text(meeting_time, exact=True)).to_be_visible()
        expect(meeting.get_by_text("Анна", exact=True)).to_be_visible()
        email_link = meeting.get_by_role("link", name=guest_email, exact=True)
        expect(email_link).to_be_visible()
        expect(email_link).to_have_attribute("href", "mailto:anna%3Fteam@example.com")
        browser.close()


def test_second_guest_recovers_from_cross_type_conflict(
    frontend_url: str, live_server: LiveServer
) -> None:
    for type_id, name, duration in [
        ("consult", "Консультация", 60),
        ("intro", "Знакомство", 30),
    ]:
        status, _ = live_server.request(
            "POST",
            "/api/meeting-types",
            {"id": type_id, "name": name, "durationMinutes": duration},
        )
        assert status == 201

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        first = browser.new_page()
        second = browser.new_page()
        choose_slot(first, frontend_url, "Консультация", "8 декабря", "10:00–11:00")
        choose_slot(second, frontend_url, "Знакомство", "8 декабря", "10:30–11:00")
        first.get_by_label("Имя").fill("Анна")
        first.get_by_label("Email").fill("anna@example.com")
        second.get_by_label("Имя").fill("Борис")
        second.get_by_label("Email").fill("boris@example.com")

        first.get_by_role("button", name="Подтвердить запись").click()
        confirmed = first.get_by_role("region", name="Запись подтверждена")
        expect(
            confirmed.get_by_text("8 декабря 2026 г., 10:00–11:00 по Москве")
        ).to_be_visible()

        submit = second.get_by_role("button", name="Подтвердить запись")
        with second.expect_response(frontend_url + "/api/meetings") as booking:
            submit.click()
        assert booking.value.status == 409
        assert booking.value.json()["code"] == "slot_taken"
        expect(
            second.get_by_text("Это время уже занято. Выберите другой интервал.")
        ).to_be_visible()
        expect(second.get_by_role("button", name="10:30–11:00")).to_be_disabled()
        second.get_by_role("button", name="11:00–11:30").click()
        second.get_by_role("button", name="Продолжить").click()
        expect(second.get_by_label("Имя")).to_have_value("Борис")
        expect(second.get_by_label("Email")).to_have_value("boris@example.com")
        submit.click()
        confirmed = second.get_by_role("region", name="Запись подтверждена")
        expect(confirmed.get_by_text("Знакомство", exact=True)).to_be_visible()
        expect(
            confirmed.get_by_text("8 декабря 2026 г., 11:00–11:30 по Москве")
        ).to_be_visible()
        browser.close()


def test_month_grid_counts_match_slot_statuses(
    frontend_url: str, live_server: LiveServer
) -> None:
    live_server.set_now("2026-03-27T09:00:00+03:00")
    for type_id, duration in [("intro", 30), ("consult", 45), ("all-day", 540)]:
        assert (
            live_server.request(
                "POST",
                "/api/meeting-types",
                {"id": type_id, "name": type_id, "durationMinutes": duration},
            )[0]
            == 201
        )
    for type_id, start in [
        ("intro", "2026-03-28T10:00:00+03:00"),
        ("all-day", "2026-03-29T09:00:00+03:00"),
    ]:
        assert (
            live_server.request(
                "POST",
                "/api/meetings",
                {
                    "meetingTypeId": type_id,
                    "startAt": start,
                    "guestName": "Анна",
                    "email": "anna@example.com",
                },
                {"Idempotency-Key": str(uuid4())},
            )[0]
            == 201
        )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 1050})
        requests: list[str] = []

        def record_request(request: Request) -> None:
            if "/availability?" in request.url or "/slots?" in request.url:
                requests.append(request.url)

        page.on("request", record_request)
        for type_id, total, free, end in [
            ("intro", 35, 32, "11:00"),
            ("consult", 34, 30, "11:15"),
        ]:
            requests.clear()
            page.goto(frontend_url + "/booking")
            page.get_by_role("button", name=type_id, exact=True).click()
            summary = page.get_by_role("region", name="Информация")
            calendar = page.get_by_role("group", name="Дата по Москве")
            rows = page.get_by_role("group", name="Статус слотов")
            first = calendar.get_by_role("button", name="28 марта", exact=True)
            expect(calendar.get_by_role("button")).to_have_count(42)
            outside = calendar.get_by_role("button", name="27 марта", exact=True)
            expect(outside).to_be_disabled()
            expect(outside).to_have_text("27")
            expect(first).to_have_attribute("aria-pressed", "true")
            expect(first).to_contain_text(f"{free} св.")
            expect(summary.get_by_text(str(free), exact=True)).to_be_visible()
            expect(summary.get_by_text("Время не выбрано")).to_be_visible()
            expect(page.get_by_role("button", name="Продолжить")).to_be_disabled()
            expect(rows.get_by_role("button")).to_have_count(total)
            expect(rows.get_by_text("Свободно", exact=True)).to_have_count(free)
            expect(rows.get_by_text("Занято", exact=True)).to_have_count(total - free)
            expect(
                rows.get_by_role(
                    "button",
                    name="10:00–" + ("10:30" if type_id == "intro" else "10:45"),
                )
            ).to_be_disabled()
            adjacent = rows.get_by_role("button", name=f"10:30–{end}")
            adjacent.click()
            expect(adjacent).to_have_attribute("aria-pressed", "true")
            expect(summary.get_by_text(f"10:30–{end}")).to_be_visible()
            busy = calendar.get_by_role("button", name="29 марта", exact=True)
            expect(busy).to_contain_text("0 св.")
            busy.click()
            expect(rows.get_by_text("Занято", exact=True)).to_have_count(total)
            expect(rows.get_by_role("button", disabled=True)).to_have_count(total)
            assert len(requests) == 1
            assert parse_qs(urlsplit(requests[0]).query) == {
                "firstDate": ["2026-02-23"],
                "lastDate": ["2026-04-05"],
            }
        browser.close()
