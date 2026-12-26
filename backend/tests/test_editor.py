from html.parser import HTMLParser

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.catalog.publish import REGISTRY

client = TestClient(app)
url = "/api/v1/editor/preview"
header = "---\nname: teste\ndescription: Exemplo\n---\n"


class Tags(HTMLParser):
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        assert tag not in {
            "script",
            "img",
            "a",
            "iframe",
            "object",
            "style",
            "svg",
            "form",
            "link",
            "meta",
        }
        assert not any(k.startswith("on") or k in {"href", "src"} for k, _ in attrs)


def test_editor() -> None:
    text = (REGISTRY / "organizar-notas" / "SKILL.md").read_text()
    result = client.post(url, json={"markdown": text})
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    assert result.json()["name"] == "organizar-notas"
    html = result.json()["html"]
    assert "<h1>" in html and "<table>" in html and "<li>" in html
    assert "description:" not in html


@pytest.mark.parametrize(
    "body",
    [
        '<script>alert(1)</script><img src=x onerror="alert(1)">',
        "[link](javascript:alert(1)) ![foto](https://example.com/pixel)",
        "<https://example.org> <svg onload=alert(1)>",
        '</iframe><style>@import "https://example.org"</style>',
        '```html"onload="x\n<script>\n```',
    ],
)
def test_inert(body: str) -> None:
    result = client.post(url, json={"markdown": header + body})
    assert result.status_code == 200
    Tags().feed(result.json()["html"])


@pytest.mark.parametrize(
    "source",
    [
        "sem YAML",
        "---\nname: teste",
        header,
        header.replace("name: teste", "name: A B") + "texto",
        header.replace("description: Exemplo", "description: ''") + "texto",
        header.replace("name: teste", "name: a\nname: b") + "texto",
        header.replace("name: teste", "name: &x a") + "texto",
        header.replace("name: teste", "name: !!str a") + "texto",
        header + "\0",
        header + "é" * 530000,
    ],
)
def test_invalid_document(source: str) -> None:
    result = client.post(url, json={"markdown": source})
    assert result.status_code == 422
    assert result.headers["cache-control"] == "no-store"
    assert result.json()["detail"]["message"]
