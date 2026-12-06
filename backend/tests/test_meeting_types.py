import json
from pathlib import Path

from server import run_server

PATH = "/api/meeting-types"


def test_created_types_are_listed_after_restart(tmp_path: Path) -> None:
    database = tmp_path / "calendar.db"
    created = []
    with run_server(database) as server:
        for minutes in (1, 20, 540):
            draft = {
                "name": f"Звонок на {minutes} мин",
                "description": "Обсудим задачу",
                "durationMinutes": minutes,
            }
            server.request(
                "POST", PATH, json.dumps(draft), {"Content-Type": "application/json"}
            )
            response = server.getresponse()
            assert response.status == 201
            meeting_type = json.load(response)
            assert meeting_type == {**draft, "id": meeting_type["id"]}
            created.append(meeting_type)

    with run_server(database) as server:
        server.request("GET", PATH)
        response = server.getresponse()
        assert response.status == 200
        assert json.load(response) == created


def test_invalid_drafts_report_all_fields_without_saving(tmp_path: Path) -> None:
    with run_server(tmp_path / "calendar.db") as server:
        for minutes in (0, 541, 1.5, True, "20"):
            draft = {"name": " ", "description": "", "durationMinutes": minutes}
            server.request(
                "POST", PATH, json.dumps(draft), {"Content-Type": "application/json"}
            )
            response = server.getresponse()
            assert response.status == 422
            assert response.headers.get_content_type() == "application/problem+json"
            problem = json.load(response)
            assert problem["code"] == "validation_failed"
            assert problem["type"] == "/problems/validation_failed"
            assert problem["status"] == 422
            assert problem["title"] == "Проверьте поля формы"
            assert {error["pointer"]: error["code"] for error in problem["errors"]} == {
                "/name": "invalid_text",
                "/description": "invalid_text",
                "/durationMinutes": "invalid_duration",
            }
            assert all(
                error["in"] == "body" and error["detail"] and error["detail"].isascii()
                for error in problem["errors"]
            )

        server.request("GET", PATH)
        assert json.load(server.getresponse()) == []


def test_public_schema_documents_problem_responses(tmp_path: Path) -> None:
    with run_server(tmp_path / "calendar.db") as server:
        server.request("GET", "/openapi.json")
        schema = json.load(server.getresponse())
    responses = schema["paths"][PATH]["post"]["responses"]
    assert set(responses["422"]["content"]) == {"application/problem+json"}
    assert set(responses["500"]["content"]) == {"application/problem+json"}
    assert "/api/health" in schema["paths"]
