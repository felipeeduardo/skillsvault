import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.builder.parameters import Parameter, check_template, render

client = TestClient(app)
URL = "/api/v1/builder/example/preview"


def test_public_example() -> None:
    values = {"tema": "Pauta {{limite}} <script>", "tarefas": False}
    result = client.post(URL, json={"values": values})
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    text = result.json()["text"]
    assert "Pauta {{limite}} <script>" in text
    assert "Lista de tópicos" in text and "Máximo de itens: 5" in text
    assert "responsáveis: não" in text
    assert client.post(URL, json={"values": values}).json() == result.json()


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("tema", "  "),
        ("tema", "x" * 121),
        ("tema", 123),
        ("limite", True),
        ("limite", 1.5),
        ("limite", 11),
        ("limite", "2"),
        ("tarefas", 1),
        ("formato", "outro"),
    ],
)
def test_field_errors(key: str, value: object) -> None:
    response = client.post(URL, json={"values": {"tema": "Teste", key: value}})
    assert response.status_code == 422 and key in response.json()["detail"]


def test_no_private_values_in_errors() -> None:
    for body in [
        {"values": {"tema": "privado", "invalido": "privado"}},
        {"values": ["privado"]},
        {"extra": "privado"},
    ]:
        result = client.post(URL, json=body)
        assert result.status_code == 422 and "privado" not in result.text
        assert result.headers["cache-control"] == "no-store"


def test_schema_and_template() -> None:
    field = Parameter(key="nome", label="Nome", type="string")
    for text in [
        "{{outra}}",
        "{{nome.upper()}}",
        "{{nome}} {{nao_declarado}}",
        "sem campo",
    ]:
        with pytest.raises(ValueError):
            check_template(text, [field])
    with pytest.raises(ValueError):
        check_template("{{nome}}", [field, field])
    with pytest.raises(ValueError):
        Parameter(key="tipo", label="Tipo", type="enum", choices=["A"], default="B")
    assert render("{{nome}}", [field], {}) == ("não informado", {})
