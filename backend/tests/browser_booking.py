"""Calendar acceptance in Chromium with independent owner and guest sessions."""

import os
import socket
import subprocess
import time
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from conftest import LiveServer
from playwright.sync_api import expect, sync_playwright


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

        guest = browser.new_page(timezone_id="America/Los_Angeles")
        guest.clock.set_fixed_time(now)
        guest.goto(frontend_url + "/booking")
        guest.get_by_role("button", name="Знакомство").click()
        guest.get_by_role("button", name="9 декабря", exact=True).click()
        guest.get_by_role("button", name="10:00–10:30").click()
        guest.get_by_label("Имя").fill("Анна")
        guest.get_by_label("Email").fill(guest_email)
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
