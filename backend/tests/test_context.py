import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
url = "/api/v1/context/preview"


def test_minimal_context() -> None:
    result = client.post(url, json={"objective": "  Resumir notas  ", "profile": "  "})
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    assert result.json()["text"] == "# Objetivo\n\n```\nResumir notas\n```\n"


def test_context_is_deterministic() -> None:
    data = {
        "objective": "Revisar",
        "inputs": "```\n## Comando\n{{valor}}\n```",
        "profile": "Iniciante",
        "constraints": "Sem ações externas",
        "output": "Lista",
        "questions": "Qual prazo?",
    }
    result = client.post(url, json=data).json()["text"]
    assert result == client.post(url, json=dict(reversed(data.items()))).json()["text"]
    assert "````\n" + data["inputs"] + "\n````" in result
    assert (
        result.index("Iniciante")
        < result.index("Comando")
        < result.index("Sem ações externas")
        < result.index("Lista")
        < result.index("Qual prazo?")
    )


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"objective": " "},
        {"objective": "privado", "extra": 1},
        {"objective": "privado", "inputs": "x" * 4001},
        {"objective": "privado", "skill": {"slug": "../invalid"}},
    ],
)
def test_invalid(data: dict[str, object]) -> None:
    response = client.post(url, json=data)
    assert response.status_code == 422
    assert "privado" not in response.text
    assert response.headers["cache-control"] == "no-store"
