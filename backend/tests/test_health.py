import json
from pathlib import Path

from server import run_server


def test_server_responds_to_health_request(tmp_path: Path) -> None:
    with run_server(tmp_path / "calendar.db") as server:
        server.request("GET", "/api/health")
        response = server.getresponse()
        assert response.status == 200
        assert json.load(response) == {"status": "ok"}
