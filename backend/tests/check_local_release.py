"""Verificação manual da publicação local pelo servidor Next.js."""

from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from app.modules.catalog.exports import prompt
from app.modules.catalog.registry import read_package

BASE = "http://127.0.0.1:3000"
SLUG = "organizar-notas"


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.links.append(href)


def get(path: str) -> bytes:
    with urlopen(BASE + path, timeout=10) as response:
        assert response.status == 200
        return bytes(response.read())


def links(path: str) -> list[str]:
    page = Links()
    page.feed(get(path).decode())
    return page.links


def main() -> None:
    detail = "/skills/" + SLUG
    assert "/skills" in links("/")
    assert (
        links("/skills?q=notas&category=produtividade&type=instruction").count(detail)
        == 1
    )
    assert detail not in links("/skills?q=notas&type=tool")
    assert detail not in links("/skills?q=xyznotfound")
    assert detail not in links("/skills?category=inexistente")
    downloads = links(detail)
    m, _, files = read_package(
        Path(__file__).resolve().parents[2] / "skill-registry" / SLUG
    )
    prefix = f"{detail}/export?version={m.version}&format="
    for fmt in ("zip", "markdown", "prompt"):
        assert prefix + fmt in downloads
    assert get(prefix + "markdown") == files["SKILL.md"]
    assert get(prefix + "prompt").decode() == prompt(files["SKILL.md"].decode(), files)
    data = get(prefix + "zip")
    assert data == get(prefix + "zip")
    with ZipFile(BytesIO(data)) as archive:
        assert {name: archive.read(name) for name in archive.namelist()} == {
            f"{SLUG}/{key}": value for key, value in files.items()
        }
    print("Busca, filtros, detalhes, Markdown, prompt e ZIP verificados.")


if __name__ == "__main__":
    main()
