from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.modules.auth.api import Database, protect, require_admin, require_editor
from app.modules.auth.models import User
from app.modules.catalog.models import SkillVersion
from app.modules.catalog.registry import Slug

from . import service
from .models import AuditEvent

router = APIRouter(prefix="/admin", dependencies=[Depends(protect)])
Editor = Annotated[User, Depends(require_editor)]
Admin = Annotated[User, Depends(require_admin)]


class Package(BaseModel):
    slug: Slug
    category_name: str = Field(default="", max_length=120)
    files: dict[str, str] = Field(min_length=2, max_length=50)


class Summary(BaseModel):
    id: UUID
    title: str
    version: str
    status: str


class Event(BaseModel):
    id: UUID
    actor_id: UUID | None
    target_id: UUID
    created_at: datetime
    action: str
    result: str


@router.get("/skills")
def versions(db: Database, actor: Editor) -> list[Summary]:
    rows = db.scalars(select(SkillVersion).order_by(SkillVersion.created_at.desc()))
    return [Summary.model_validate(v, from_attributes=True) for v in rows]


@router.get("/versions/{version_id}")
def preview(version_id: UUID, db: Database, actor: Editor) -> dict[str, str]:
    version = db.get(SkillVersion, version_id)
    if not version:
        raise HTTPException(404, "Versão indisponível.")
    return {name: data.decode() for name, data in service.contents(db, version).items()}


@router.get("/audit")
def events(db: Database, actor: Admin) -> list[Event]:
    return [
        Event.model_validate(row, from_attributes=True)
        for row in db.scalars(
            select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(100)
        )
    ]


@router.post("/skills", status_code=201)
def create(package: Package, db: Database, actor: Editor) -> Summary:
    try:
        version = service.draft(
            db,
            package.slug,
            {k: v.encode() for k, v in package.files.items()},
            package.category_name.strip(),
        )
        service.audit(db, actor.id, version.id, "draft")
        db.commit()
        return Summary.model_validate(version, from_attributes=True)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Versão ou categoria já cadastrada. Confira o manifesto."
        ) from None
    except ValueError:
        db.rollback()
        raise HTTPException(
            422, "Confira o manifesto, a categoria e os arquivos do pacote."
        ) from None


@router.post("/versions/{version_id}/{action}", status_code=204)
def change(
    version_id: UUID,
    action: Literal["review", "publish", "archive", "revoke"],
    db: Database,
    actor: Editor,
) -> None:
    actor_id = actor.id
    if action != "review" and actor.role != "admin":
        service.audit(db, actor_id, version_id, action, "denied")
        db.commit()
        raise HTTPException(403, "Apenas administradores.")
    try:
        service.transition(db, version_id, action)
        service.audit(db, actor_id, version_id, action)
        db.commit()
    except LookupError:
        raise HTTPException(404, "Versão indisponível.") from None
    except (ValueError, IntegrityError):
        db.rollback()
        service.audit(db, actor_id, version_id, action, "rejected")
        db.commit()
        raise HTTPException(
            409, "Confira o estado da versão, a licença e o pacote."
        ) from None
