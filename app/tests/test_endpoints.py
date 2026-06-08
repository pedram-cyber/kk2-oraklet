import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import data as dataset_store
from app.chain.steps import LLMRunner
from app.schemas import LLMRunnerOutput

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_dataset():
    dataset_store._dataset = None
    yield
    dataset_store._dataset = None


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_valid_csv():
    csv_content = b"city,temp\nMalmo,8\nStockholm,6\n"

    response = client.post(
        "/data/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["rows"] == 2
    assert "city" in data["columns"]
    assert "temp" in data["dtypes"]


def test_upload_invalid_extension_returns_400():
    response = client.post(
        "/data/upload",
        files={"file": ("test.txt", io.BytesIO(b"hello"), "text/plain")},
    )

    assert response.status_code == 400


def test_upload_empty_file_returns_400():
    response = client.post(
        "/data/upload",
        files={"file": ("empty.csv", io.BytesIO(b""), "text/csv")},
    )

    assert response.status_code == 400


def test_stats_without_dataset_returns_404():
    response = client.get("/data/stats")

    assert response.status_code == 404


def test_ask_without_dataset_returns_400():
    response = client.post("/ai/ask", json={"question": "Vilken stad ar varmast?"})

    assert response.status_code == 400


def test_ask_with_dataset_and_mocked_model(monkeypatch):
    def mock_invoke(self, data):
        return LLMRunnerOutput(raw_output="Svar: Malmo ar varmast.")

    monkeypatch.setattr(LLMRunner, "invoke", mock_invoke)

    client.post(
        "/data/upload",
        files={"file": ("test.csv", io.BytesIO(b"city,temp\nMalmo,8\n"), "text/csv")},
    )
    response = client.post("/ai/ask", json={"question": "Vilken stad ar varmast?"})

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Malmo ar varmast."
    assert "SmolLM2" in body["model"]
