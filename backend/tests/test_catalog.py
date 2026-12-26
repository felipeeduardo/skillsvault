import hashlib
import json
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import engine
from app.main import app
from app.modules.catalog.api import session
from app.modules.catalog.models import Category, Skill, SkillFile, SkillVersion
from app.modules.catalog.registry import (
    checksum,
    parse_header,
    read_package,
    validate_files,
)


@pytest.mark.parametrize(
    "name",
    [
        "../bad",
        "assets/../bad.md",
        "scripts/run.py",
        "/etc/passwd",
        "references/a.exe",
        "assets/a\\b.md",
    ],
)
def test_paths(name: str) -> None:
    with pytest.raises(ValueError):
        validate_files({name: b"x"})


@pytest.mark.parametrize(
    "yaml", ["name: a\nname: b", "name: &a test", "name: !!str test", "name: bad--slug"]
)
def test_yaml(yaml: str) -> None:
    with pytest.raises(ValueError):
        parse_header(f"---\n{yaml}\ndescription: test\n---\nbody")


def test_limits() -> None:
    with pytest.raises(ValueError):
        validate_files({"SKILL.md": b"x" * (1024**2 + 1)})
    with pytest.raises(ValueError):
        validate_files({f"assets/{i}.md": b"x" for i in range(51)})


def test_catalog(tmp_path: Path) -> None:
    slug = "test-" + uuid4().hex
    root = tmp_path / slug
    root.mkdir()
    (root / "SKILL.md").write_text(
        f"---\nname: {slug}\ndescription: Exemplo\n---\nOrganize as notas."
    )
    (root / "skillvault.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "slug": slug,
                "title": "Notas",
                "version": "1.0.0",
                "locale": "pt-BR",
                "category": slug,
                "tags": [],
                "type": "instruction",
                "difficulty": "beginner",
                "author": "Teste",
                "license": "CC0-1.0",
                "provenance": "Sintético",
                "parameters": [],
                "dependencies": [],
                "permissions": [],
                "compatibility": [],
                "limitations": ["Manual"],
                "usage_examples": ["Notas"],
                "requires_confirmation": False,
            }
        )
    )
    m, h, files = read_package(root)
    with Session(engine) as db:
        c = Category(slug=slug, name=slug, description="Teste")
        db.add(c)
        db.flush()
        s = Skill(slug=slug, category_id=c.id)
        db.add(s)
        db.flush()
        v = SkillVersion(
            skill_id=s.id,
            version=m.version,
            kind=m.type,
            title=m.title,
            description=h.description,
            manifest=m.model_dump(),
            skill_md=files["SKILL.md"].decode(),
            checksum=checksum(files),
        )
        db.add(v)
        db.flush()
        for path, data in files.items():
            db.add(
                SkillFile(
                    version_id=v.id,
                    path=path,
                    content=data,
                    checksum=hashlib.sha256(data).hexdigest(),
                )
            )
        s.public_version_id = v.id
        db.flush()
        with pytest.raises(IntegrityError), db.begin_nested():
            db.add(Skill(slug=slug, category_id=c.id))
            db.flush()

        def override() -> Session:
            return db

        app.dependency_overrides[session] = override
        try:
            client = TestClient(app)
            api = "/api/v1/skills"
            url = f"{api}/{slug}"
            download = url + "/versions/1.0.0/export?format="
            assert client.get(url).status_code == 404
            v.status = "published"
            v.published_at = datetime.now(UTC)
            db.flush()
            assert any(
                x["slug"] == slug for x in client.get("/api/v1/categories").json()
            )
            assert (
                len(
                    client.get(f"{api}?q=NOTAS&category={slug}&type=instruction").json()
                )
                == 1
            )
            assert client.get(f"{api}?category={slug}&offset=1").json() == []
            assert client.get(f"{api}?limit=101").status_code == 422
            assert client.get(url).json()["manifest"]["slug"] == slug
            preview = url + "/versions/1.0.0/preview"
            assert client.post(preview, json={}).json() == {
                "text": "Organize as notas."
            }
            assert (
                client.post(preview, json={"values": {"extra": "x"}}).status_code == 422
            )
            assert (
                client.post(url + "/versions/2.0.0/preview", json={}).status_code == 404
            )
            assert client.get(download + "prompt").text == "Organize as notas."
            assert client.get(download + "markdown").content == files["SKILL.md"]
            data = client.get(download + "zip").content
            assert client.get(download + "zip").content == data
            with ZipFile(BytesIO(data)) as archive:
                assert archive.read(slug + "/SKILL.md") == files["SKILL.md"]
            assert (
                client.get(url + "/versions/2.0.0/export?format=zip").status_code == 404
            )
            v.checksum = "0" * 64
            db.flush()
            assert client.post(preview, json={}).status_code == 409
            assert client.get(download + "zip").status_code == 409
            v.checksum = checksum(files)
            v.status = "revoked"
            db.flush()
            assert client.post(preview, json={}).status_code == 404
            assert client.get(download + "zip").status_code == 404
            assert client.get(f"{api}?category={slug}").json() == []
        finally:
            del app.dependency_overrides[session]


def test_duplicate_manifest_fields(tmp_path: Path) -> None:
    (tmp_path / "SKILL.md").write_text("placeholder")
    (tmp_path / "skillvault.json").write_text('{"slug":"a","slug":"b"}')
    with pytest.raises(ValueError, match="duplicado"):
        read_package(tmp_path)


def test_case_collision() -> None:
    with pytest.raises(ValueError, match="ambíguos"):
        validate_files({"assets/A.txt": b"a", "assets/a.txt": b"b"})


def test_symlink(tmp_path: Path) -> None:
    (tmp_path / "SKILL.md").symlink_to(tmp_path / "missing")
    with pytest.raises(ValueError, match="simbólico"):
        read_package(tmp_path)


def test_total_size() -> None:
    with pytest.raises(ValueError, match="excessivo"):
        validate_files({f"assets/{i}.txt": b"x" * 1024**2 for i in range(6)})
