"""Tests for the health check endpoint."""


def test_healthz_reports_ok(client):
    """/healthz returns 200 with the app status and version."""

    response = client.get("/healthz")
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "ok"
    assert "version" in body
    # The real Postgres engine is not used in tests, so db may be "unavailable"; either is fine.
    assert body["db"] in {"ok", "unavailable"}
