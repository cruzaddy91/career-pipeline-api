"""Tests for the applications CRUD endpoints."""


def test_create_and_get_application(client):
    """An application can be created and then fetched by id."""

    payload = {"company": "Mastercard", "role_title": "Data Platform Engineer"}
    create = client.post("/applications", json=payload)
    assert create.status_code == 201

    created = create.json()
    assert created["company"] == "Mastercard"
    assert created["status"] == "saved"  # default status

    fetched = client.get(f"/applications/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == created["id"]


def test_list_applications(client):
    """Listing returns created applications."""

    client.post("/applications", json={"company": "Quest", "role_title": "Engineer"})
    client.post("/applications", json={"company": "Zions", "role_title": "Analyst"})

    response = client.get("/applications")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_update_application_status(client):
    """An application's status can be advanced via PATCH."""

    created = client.post(
        "/applications", json={"company": "SGA", "role_title": "Developer"}
    ).json()

    response = client.patch(
        f"/applications/{created['id']}", json={"status": "applied"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "applied"


def test_delete_application(client):
    """A deleted application returns 404 afterwards."""

    created = client.post(
        "/applications", json={"company": "UV Cyber", "role_title": "Security Engineer"}
    ).json()

    deleted = client.delete(f"/applications/{created['id']}")
    assert deleted.status_code == 204

    missing = client.get(f"/applications/{created['id']}")
    assert missing.status_code == 404


def test_get_missing_application_returns_404(client):
    """Fetching an unknown id returns 404."""

    assert client.get("/applications/999999").status_code == 404
