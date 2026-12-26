from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.api import Database, protect
from app.modules.builder.parameters import render
from app.modules.catalog.api import verified_files
from app.modules.catalog.exports import prompt
from app.modules.catalog.models import Skill, SkillVersion
from app.modules.catalog.queries import published
from app.modules.catalog.registry import Manifest, Slug, parse_header

from .api import Owner
from .models import UserSkill

router = APIRouter(prefix="/me/skills", dependencies=[Depends(protect)])
Kind = Literal["markdown", "prompt", "context"]


class Fields(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=120,
            pattern=r"^[^\x00-\x1f]+$",
        ),
    ]
    content: str = Field(min_length=1, max_length=1048576)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip() or "\0" in value or len(value.encode()) > 1048576:
            raise ValueError("Conteúdo inválido.")
        return value


class Create(Fields):
    slug: Slug
    version: str = Field(min_length=1, max_length=128)
    kind: Kind
    parameters: dict[str, object] = Field(default_factory=dict, max_length=40)


class Change(Fields):
    revision: int = Field(strict=True, ge=1)


class Summary(BaseModel):
    id: UUID
    name: str
    kind: str
    slug: str
    version: str
    revision: int
    updated_at: datetime
    revoked: bool


class Detail(Summary):
    content: str
    parameters: dict[str, object]


def owned(
    db: Session, user_id: UUID, item_id: UUID, revision: int | None = None
) -> tuple[UserSkill, SkillVersion]:
    stmt = (
        select(UserSkill, SkillVersion)
        .join(SkillVersion)
        .where(UserSkill.id == item_id, UserSkill.user_id == user_id)
    )
    if revision is not None:
        stmt = stmt.with_for_update(of=UserSkill)
    row = db.execute(stmt).one_or_none()
    if not row:
        raise HTTPException(404, "Cópia indisponível.")
    item, source = row
    if revision is not None and revision != item.revision:
        raise HTTPException(
            409, "Esta cópia mudou. Confira a revisão atual antes de continuar."
        )
    return item, source


def detail(item: UserSkill, source: SkillVersion) -> Detail:
    return Detail(
        id=item.id,
        name=item.name,
        kind=item.kind,
        slug=str(source.manifest["slug"]),
        version=source.version,
        revision=item.revision,
        updated_at=item.updated_at,
        revoked=source.status == "revoked",
        content=item.content,
        parameters=item.parameters,
    )


def validate_markdown(content: str) -> None:
    try:
        parse_header(content)
    except ValueError:
        raise HTTPException(
            422, "Confira o cabeçalho YAML e as instruções do Markdown."
        ) from None


@router.get("")
def listing(
    db: Database,
    owner: Owner,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Summary]:
    stmt = (
        select(
            UserSkill.id,
            UserSkill.name,
            UserSkill.kind,
            Skill.slug,
            SkillVersion.version,
            UserSkill.revision,
            UserSkill.updated_at,
            (SkillVersion.status == "revoked").label("revoked"),
        )
        .select_from(UserSkill)
        .join(SkillVersion)
        .join(Skill, Skill.id == SkillVersion.skill_id)
        .where(UserSkill.user_id == owner.id)
        .order_by(UserSkill.updated_at.desc(), UserSkill.id)
        .limit(limit)
        .offset(offset)
    )
    return [Summary.model_validate(row) for row in db.execute(stmt).mappings()]


@router.post("", status_code=201)
def create(data: Create, db: Database, owner: Owner) -> Detail:
    source = db.scalar(
        published.where(
            Skill.slug == data.slug, SkillVersion.version == data.version
        ).with_for_update(of=Skill)
    )
    if not source:
        raise HTTPException(404, "Versão pública indisponível.")
    verified_files(db, source, data.slug)
    if data.kind == "markdown":
        validate_markdown(data.content)
        if data.parameters:
            raise HTTPException(422, "Markdown não recebe parâmetros separados.")
    else:
        fields = Manifest.model_validate(source.manifest).parameters
        _, errors = render(prompt(source.skill_md, {}), fields, data.parameters)
        if errors:
            raise HTTPException(422, "Confira os parâmetros da skill.")
    item = UserSkill(
        user_id=owner.id,
        skill_version_id=source.id,
        name=data.name,
        content=data.content,
        kind=data.kind,
        parameters=data.parameters,
    )
    db.add(item)
    db.flush()
    result = detail(item, source)
    db.commit()
    return result


@router.get("/{item_id}")
def read(item_id: UUID, db: Database, owner: Owner) -> Detail:
    return detail(*owned(db, owner.id, item_id))


@router.patch("/{item_id}")
def update(item_id: UUID, data: Change, db: Database, owner: Owner) -> Detail:
    item, source = owned(db, owner.id, item_id, data.revision)
    if item.kind == "markdown":
        validate_markdown(data.content)
    item.name = data.name
    item.content = data.content
    item.revision += 1
    db.flush()
    result = detail(item, source)
    db.commit()
    return result


@router.delete("/{item_id}", status_code=204)
def remove(
    item_id: UUID, db: Database, owner: Owner, revision: int = Query(ge=1)
) -> None:
    item, _ = owned(db, owner.id, item_id, revision)
    db.delete(item)
    db.commit()


@router.get("/{item_id}/export")
def export(item_id: UUID, db: Database, owner: Owner) -> Response:
    item, source = owned(db, owner.id, item_id)
    if source.status == "revoked":
        raise HTTPException(
            409, "Exportação bloqueada. A versão de origem foi revogada."
        )
    filename = {
        "markdown": "SKILL.md",
        "prompt": "prompt.txt",
        "context": "contexto.md",
    }[item.kind]
    return Response(
        item.content,
        media_type="text/plain",
        headers={
            "Cache-Control": "no-store",
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
