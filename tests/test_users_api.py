from fastapi.testclient import TestClient


def valid_user(**overrides: object) -> dict[str, object]:
    """Build a valid user payload and allow field overrides per test."""

    payload: dict[str, object] = {
        "username": "manuel.gonzalez",
        "email": "manuel@example.com",
        "first_name": "Manuel",
        "last_name": "Gonzalez",
        "role": "user",
        "active": True,
    }
    payload.update(overrides)
    return payload


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_user(client: TestClient) -> None:
    response = client.post("/users", json=valid_user())

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["username"] == "manuel.gonzalez"
    assert body["email"] == "manuel@example.com"
    assert body["role"] == "user"
    assert body["active"] is True
    assert "created_at" in body
    assert "updated_at" in body


def test_create_user_rejects_duplicate_username(client: TestClient) -> None:
    client.post("/users", json=valid_user())

    response = client.post(
        "/users",
        json=valid_user(email="another@example.com"),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "username already exists"


def test_create_user_rejects_duplicate_email(client: TestClient) -> None:
    client.post("/users", json=valid_user())

    response = client.post(
        "/users",
        json=valid_user(username="another", email="manuel@example.com"),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "email already exists"


def test_create_user_rejects_invalid_email(client: TestClient) -> None:
    response = client.post("/users", json=valid_user(email="not-an-email"))

    assert response.status_code == 422


def test_create_user_rejects_invalid_username(client: TestClient) -> None:
    response = client.post("/users", json=valid_user(username="invalid username"))

    assert response.status_code == 422


def test_create_user_rejects_invalid_role(client: TestClient) -> None:
    response = client.post("/users", json=valid_user(role="owner"))

    assert response.status_code == 422


def test_list_users_rejects_limit_above_maximum(client: TestClient) -> None:
    response = client.get("/users", params={"limit": 101})

    assert response.status_code == 422


def test_list_users_with_filters(client: TestClient) -> None:
    client.post(
        "/users",
        json=valid_user(username="admin", email="admin@example.com", role="admin"),
    )
    client.post(
        "/users",
        json=valid_user(username="guest", email="guest@example.com", role="guest", active=False),
    )

    response = client.get("/users", params={"role": "guest", "active": False})

    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1
    assert users[0]["username"] == "guest"


def test_get_user_by_id(client: TestClient) -> None:
    created = client.post("/users", json=valid_user()).json()

    response = client.get(f"/users/{created['id']}")

    assert response.status_code == 200
    assert response.json()["email"] == "manuel@example.com"


def test_get_user_returns_404(client: TestClient) -> None:
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "user not found"


def test_patch_user(client: TestClient) -> None:
    created = client.post("/users", json=valid_user()).json()

    response = client.patch(
        f"/users/{created['id']}",
        json={"first_name": "Manu", "role": "admin", "active": False},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["first_name"] == "Manu"
    assert body["role"] == "admin"
    assert body["active"] is False


def test_patch_user_rejects_duplicate_email(client: TestClient) -> None:
    first = client.post("/users", json=valid_user()).json()
    client.post("/users", json=valid_user(username="other", email="other@example.com"))

    response = client.patch(f"/users/{first['id']}", json={"email": "other@example.com"})

    assert response.status_code == 409
    assert response.json()["detail"] == "email already exists"


def test_patch_user_returns_404(client: TestClient) -> None:
    response = client.patch("/users/999", json={"first_name": "Missing"})

    assert response.status_code == 404
    assert response.json()["detail"] == "user not found"


def test_delete_user(client: TestClient) -> None:
    created = client.post("/users", json=valid_user()).json()

    response = client.delete(f"/users/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/users/{created['id']}").status_code == 404


def test_delete_user_returns_404(client: TestClient) -> None:
    response = client.delete("/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "user not found"


def test_openapi_documents_user_routes(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/users" in paths
    assert "/users/{user_id}" in paths
