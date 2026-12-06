import os
import socket
import subprocess
import sys
from collections.abc import Generator
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path


@contextmanager
def run_server(database: Path) -> Generator[HTTPConnection, None, None]:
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
            env={**os.environ, "CALENDAR_DB": str(database)},
            pass_fds=(listener.fileno(),),
        )

    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        yield connection
    finally:
        connection.close()
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()
