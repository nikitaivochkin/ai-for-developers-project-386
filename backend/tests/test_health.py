import json
import socket
import subprocess
import sys
from http.client import HTTPConnection
from pathlib import Path


def test_server_responds_to_health_request() -> None:
    # Reserve a free port and let the OS queue the request while Uvicorn starts.
    with socket.create_server(("127.0.0.1", 0)) as listener:
        port = listener.getsockname()[1]
        server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "main:app",
                "--fd",
                str(listener.fileno()),
            ],
            cwd=Path(__file__).resolve().parents[1],
            pass_fds=(listener.fileno(),),
        )

    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", "/api/health")
        response = connection.getresponse()
        assert response.status == 200
        assert json.load(response) == {"status": "ok"}
    finally:
        connection.close()
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
