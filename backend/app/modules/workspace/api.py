from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert

from app.modules.auth.api import Database, authenticated, protect
from app.modules.auth.models import User
from app.modules.catalog.models import Skill, SkillVersion
from app.modules.catalog.queries import published

from .models import Favorite

router = APIRouter(prefix="/me/favorites", dependencies=[Depends(protect)])
Owner = Annotated[User, Depends(authenticated)]


class Target(BaseModel):
    model_config = ConfigDict(extra="forbid")
    skill_id: UUID


class Saved(Target):
    slug: str
    title: str
    version: str
    description: str


@router.get("")
def favorites(
    db: Database,
    owner: Owner,
    skill_id: UUID | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Saved]:
    stmt = (
        published.with_only_columns(
            Skill.id.label("skill_id"),
            Skill.slug,
            SkillVersion.title,
            SkillVersion.version,
            SkillVersion.description,
            maintain_column_froms=True,
        )
        .join(Favorite, Favorite.skill_id == Skill.id)
        .where(Favorite.user_id == owner.id)
    )
    if skill_id is not None:
        stmt = stmt.where(Skill.id == skill_id)
    rows = db.execute(
        stmt.order_by(Favorite.created_at.desc(), Skill.id).limit(limit).offset(offset)
    )
    return [Saved.model_validate(row) for row in rows.mappings()]


@router.post("", status_code=204)
def save(target: Target, db: Database, owner: Owner) -> None:
    stmt = published.where(Skill.id == target.skill_id).with_for_update(of=Skill)
    if db.execute(stmt).one_or_none() is None:
        raise HTTPException(404, "Skill indisponível.")
    db.execute(
        insert(Favorite)
        .values(user_id=owner.id, skill_id=target.skill_id)
        .on_conflict_do_nothing()
    )
    db.commit()


@router.delete("/{skill_id}", status_code=204)
def remove(skill_id: UUID, db: Database, owner: Owner) -> None:
    db.execute(
        delete(Favorite).where(
            Favorite.user_id == owner.id, Favorite.skill_id == skill_id
        )
    )
    db.commit()
