from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from app.modules.catalog.exports import archive_bytes, prompt
from app.modules.catalog.registry import read_package


def test_notes_package() -> None:
    root = Path(__file__).resolve().parents[2] / "skill-registry" / "organizar-notas"
    manifest, header, files = read_package(root)
    assert manifest.slug == header.name == "organizar-notas"
    assert set(files) == {"SKILL.md", "skillvault.json"}
    markdown = files["SKILL.md"].decode()
    body = prompt(markdown, files)
    assert body.startswith("# Organizar notas")
    assert "description:" not in body
    assert "A confirmar" in body
    data = archive_bytes(manifest.slug, files)
    assert data == archive_bytes(manifest.slug, dict(reversed(files.items())))
    with ZipFile(BytesIO(data)) as archive:
        assert archive.testzip() is None
        assert archive.namelist() == [f"{manifest.slug}/{key}" for key in sorted(files)]
        for name, content in files.items():
            assert archive.read(f"{manifest.slug}/{name}") == content
