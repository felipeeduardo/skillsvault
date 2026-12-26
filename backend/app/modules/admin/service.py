import hashlib
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.modules.catalog.models import (
    Category,
    Skill,
    SkillFile,
    SkillTag,
    SkillVersion,
    Tag,
)
from app.modules.catalog.registry import checksum, validate_package

from .models import AuditEvent


def audit(
    db: Session, actor: UUID, target: UUID, action: str, result: str = "ok"
) -> None:
    db.add(AuditEvent(actor_id=actor, target_id=target, action=action, result=result))


def draft(
    db: Session, slug: str, files: dict[str, bytes], category_name: str
) -> SkillVersion:
    m, h = validate_package(slug, files)
    category = db.scalar(select(Category).where(Category.slug == m.category))
    if category is None:
        category = Category(
            slug=m.category, name=category_name or m.category, description=""
        )
        db.add(category)
        db.flush()
    skill = db.scalar(select(Skill).where(Skill.slug == slug).with_for_update())
    if not skill:
        skill = Skill(slug=slug, category_id=category.id)
        db.add(skill)
        db.flush()
    elif skill.category_id != category.id:
        raise ValueError("Categoria divergente")
    version = SkillVersion(
        skill_id=skill.id,
        version=m.version,
        kind=m.type,
        title=m.title,
        description=h.description,
        manifest=m.model_dump(),
        skill_md=files["SKILL.md"].decode(),
        checksum=checksum(files),
    )
    db.add(version)
    db.flush()
    for path, data in files.items():
        db.add(
            SkillFile(
                version_id=version.id,
                path=path,
                content=data,
                checksum=hashlib.sha256(data).hexdigest(),
            )
        )
    return version


def contents(db: Session, version: SkillVersion) -> dict[str, bytes]:
    return {
        f.path: f.content
        for f in db.scalars(select(SkillFile).where(SkillFile.version_id == version.id))
    }


def transition(db: Session, version_id: UUID, action: str) -> None:
    skill = db.scalar(
        select(Skill)
        .join(SkillVersion, SkillVersion.skill_id == Skill.id)
        .where(SkillVersion.id == version_id)
        .with_for_update(of=Skill)
    )
    version = db.get(SkillVersion, version_id, populate_existing=True)
    if not skill or not version:
        raise LookupError
    allowed = {
        "review": {"draft"},
        "publish": {"review"},
        "archive": {"draft", "review", "published"},
        "revoke": {"published", "archived"},
    }
    if version.status not in allowed[action]:
        raise ValueError
    if action == "publish":
        files = contents(db, version)
        m, h = validate_package(skill.slug, files)
        if (
            checksum(files) != version.checksum
            or m.model_dump() != version.manifest
            or m.license.upper() in {"NOASSERTION", "NONE"}
            or h.description != version.description
            or files["SKILL.md"].decode() != version.skill_md
        ):
            raise ValueError
        if skill.public_version_id:
            previous = db.get(SkillVersion, skill.public_version_id)
            if previous:
                previous.status = "archived"
        db.execute(delete(SkillTag).where(SkillTag.skill_id == skill.id))
        for name in sorted(set(m.tags)):
            tag = db.scalar(select(Tag).where(Tag.name == name))
            if not tag:
                tag = Tag(name=name)
                db.add(tag)
                db.flush()
            db.add(SkillTag(skill_id=skill.id, tag_id=tag.id))
        skill.public_version_id = version.id
        version.published_at = datetime.now(UTC)
    elif skill.public_version_id == version.id:
        skill.public_version_id = None
    version.status = {
        "review": "review",
        "publish": "published",
        "archive": "archived",
        "revoke": "revoked",
    }[action]
