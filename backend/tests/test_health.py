from conftest import LiveServer


def test_server_responds_to_health_request(live_server: LiveServer) -> None:
    assert live_server.request("GET", "/api/health") == (200, {"status": "ok"})
