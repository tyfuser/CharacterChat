"""API smoke and CRUD tests for CharacterChat backend."""
import os
import tempfile

# Use an isolated temporary SQLite database before importing the app
_tmp_dir = tempfile.mkdtemp(prefix="characterchat_test_")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_tmp_dir, 'test.db')}"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def test_root_and_health():
    with TestClient(app) as client:
        root_resp = client.get("/")
        assert root_resp.status_code == 200
        assert root_resp.json()["message"] == "CharacterChat API"

        health_resp = client.get("/health")
        assert health_resp.status_code == 200
        assert health_resp.json() == {"status": "healthy"}


def test_seed_roles_loaded_on_startup():
    with TestClient(app) as client:
        resp = client.get("/api/roles")
        assert resp.status_code == 200
        roles = resp.json()
        assert isinstance(roles, list)
        assert len(roles) >= 1


def test_create_and_fetch_role():
    with TestClient(app) as client:
        payload = {
            "name": "Test Architect",
            "intro": "Focused on distributed LLM inference and systems engineering.",
            "worldview": "Rigorous, measurement-driven systems thinking.",
            "style": "Analytical and concise.",
            "boundaries": "Stays grounded in verifiable facts and metrics.",
        }
        create_resp = client.post("/api/roles", json=payload)
        assert create_resp.status_code == 200
        created = create_resp.json()
        assert created["name"] == payload["name"]

        # Duplicate name should be rejected with 400
        dup_resp = client.post("/api/roles", json=payload)
        assert dup_resp.status_code == 400

        # Fetching by ID should succeed
        get_resp = client.get(f"/api/roles/{created['id']}")
        assert get_resp.status_code == 200
        assert get_resp.json()["name"] == payload["name"]


def test_nonexistent_role_returns_404():
    with TestClient(app) as client:
        resp = client.get("/api/roles/999999")
        assert resp.status_code == 404
