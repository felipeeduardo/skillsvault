from collections.abc import Iterator
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine

from .exports import archive_bytes, prompt
from .models import Category, Skill, SkillFile, SkillVersion
from .queries import find, published
from .registry import Manifest, checksum, validate_package

router = APIRouter()


def session() -> Iterator[Session]:
    with Session(engine) as db:
        yield db


Database = Annotated[Session, Depends(session)]


class CategoryView(BaseModel):
    slug: str
    name: str


class Detail(BaseModel):
    skill_id: UUID
    manifest: Manifest
    description: str
    category: str
    markdown: str


@router.get("/categories")
def categories(db: Database) -> list[CategoryView]:
    rows = db.scalars(
        published.with_only_columns(Category, maintain_column_froms=True)
        .distinct()
        .order_by(Category.name)
    )
    return [CategoryView.model_validate(c, from_attributes=True) for c in rows]


@router.get("/skills")
def search(
    db: Database,
    q: str = Query("", max_length=100),
    category: str = "",
    type: str = "",
    tag: str = "",
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Detail]:
    return [
        Detail(
            skill_id=v.skill_id,
            manifest=Manifest.model_validate(v.manifest),
            description=v.description,
            category=c.name,
            markdown="",
        )
        for v, c in find(db, q, category, type, tag, limit, offset)
    ]


def current(db: Session, slug: str) -> tuple[SkillVersion, Category]:
    row = db.execute(published.where(Skill.slug == slug)).one_or_none()
    if row is None:
        raise HTTPException(404, "Skill indisponível")
    return row[0], row[1]


@router.get("/skills/{slug}")
def detail(db: Database, slug: str) -> Detail:
    v, c = current(db, slug)
    return Detail(
        skill_id=v.skill_id,
        manifest=Manifest.model_validate(v.manifest),
        description=v.description,
        category=c.name,
        markdown=v.skill_md,
    )


def verified_files(db: Session, v: SkillVersion, slug: str) -> dict[str, bytes]:
    files = {
        f.path: f.content
        for f in db.scalars(select(SkillFile).where(SkillFile.version_id == v.id))
    }
    try:
        manifest, header = validate_package(slug, files)
        if (
            checksum(files) != v.checksum
            or files["SKILL.md"] != v.skill_md.encode()
            or manifest.model_dump() != v.manifest
            or manifest.version != v.version
            or header.description != v.description
        ):
            raise ValueError
    except ValueError:
        raise HTTPException(409, "Pacote inválido") from None
    return files


@router.get("/skills/{slug}/versions/{version}/export")
def export(
    db: Database, slug: str, version: str, format: Literal["zip", "markdown", "prompt"]
) -> Response:
    v, _ = current(db, slug)
    if v.version != version:
        raise HTTPException(404, "Versão indisponível")
    files = verified_files(db, v, slug)
    headers = {"Cache-Control": "no-store"}
    if format == "zip":
        headers["Content-Disposition"] = f'attachment; filename="{slug}-{version}.zip"'
        return Response(
            archive_bytes(slug, files), media_type="application/zip", headers=headers
        )
    if format == "markdown":
        if len(files) > 2:
            raise HTTPException(409, "Use o ZIP para incluir os arquivos auxiliares.")
        headers["Content-Disposition"] = 'attachment; filename="SKILL.md"'
        return Response(v.skill_md, media_type="text/markdown", headers=headers)
    body = prompt(v.skill_md, files)
    return Response(body, media_type="text/plain", headers=headers)
