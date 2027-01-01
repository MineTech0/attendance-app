import base64
import os

import pytest

from app_api import app

PAYLOAD = {
    "course_name": "Testikurssi",
    "start_date": "2026-01-05",
    "end_date": "2026-01-19",
}


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("name", ["Testi Äijälä", "Testi Šarić", "Testi Łukasz", "Тест Тестов", "Testi 😀"])
def test_pdf_is_created_for_any_name(client, name):
    response = client.post("/api/attendance/file", json={**PAYLOAD, "participants": [name]})

    assert response.status_code == 200
    assert response.content_type == "application/pdf"
    assert response.data.startswith(b"%PDF-")


def test_pdf_is_not_written_to_disk(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = client.post("/api/attendance/file", json={**PAYLOAD, "participants": ["Testi Testinen"]})

    assert response.status_code == 200
    assert os.listdir(tmp_path) == []


def test_course_name_may_contain_a_slash(client):
    payload = {**PAYLOAD, "course_name": "Kevät 1/2", "participants": ["Testi Testinen"]}

    assert client.post("/api/attendance/file", json=payload).status_code == 200


def test_base64_endpoint_reads_names_from_csv(client):
    content = "\ufeffname,city\nTesti Šarić,Helsinki\n,Espoo\nToinen Testi,Vantaa\n".encode("utf-8")
    response = client.post(
        "/api/attendance", json={**PAYLOAD, "csv_data": base64.b64encode(content).decode("ascii")}
    )

    assert response.status_code == 200
    assert response.json["participant_count"] == 2
    assert base64.b64decode(response.json["pdf_base64"]).startswith(b"%PDF-")


def test_csv_without_name_column_is_rejected(client):
    csv_data = base64.b64encode(b"city\nHelsinki\n").decode("ascii")

    assert client.post("/api/attendance", json={**PAYLOAD, "csv_data": csv_data}).status_code == 400
