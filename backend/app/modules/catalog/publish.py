"""Publicação inicial explícita de um pacote aprovado no banco local."""

import argparse
import hashlib
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, TypeAdapter
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import engine

from .models import Category, Skill, SkillFile, SkillTag, SkillVersion, Tag
from .registry import Slug, checksum, read_package

REGISTRY = Path(__file__).resolve().parents[4] / "skill-registry"


class Approval(BaseModel):
    version: str
    checksum: str
    category_name: str


def publish(db: Session, slug: str, registry: Path = REGISTRY) -> bool:
    approvals = TypeAdapter(dict[Slug, Approval]).validate_json(
        (registry / "approved.json").read_bytes()
    )
    approval = approvals.get(slug)
    if not approval:
        raise ValueError("Skill sem aprovação")
    m, header, files = read_package(registry / slug)
    digest = checksum(files)
    if (
        digest != approval.checksum
        or m.version != approval.version
        or m.license in {"NOASSERTION", "NONE"}
    ):
        raise ValueError("Pacote divergente ou licença pendente")

    with db.begin():
        existing = db.scalar(select(Skill).where(Skill.slug == slug).with_for_update())
        if existing:
            current = (
                db.get(SkillVersion, existing.public_version_id)
                if existing.public_version_id
                else None
            )
            if current and current.status == "published" and current.checksum == digest:
                return False
            raise ValueError("Publicação inicial recusada para skill já cadastrada")
        category = db.scalar(select(Category).where(Category.slug == m.category))
        if category is None:
            category = Category(
                slug=m.category, name=approval.category_name, description=""
            )
            db.add(category)
            db.flush()
        skill = Skill(slug=slug, category_id=category.id)
        db.add(skill)
        db.flush()
        version = SkillVersion(
            skill_id=skill.id,
            version=m.version,
            status="published",
            kind=m.type,
            title=m.title,
            description=header.description,
            manifest=m.model_dump(),
            skill_md=files["SKILL.md"].decode(),
            checksum=digest,
            published_at=datetime.now(UTC),
        )
        db.add(version)
        db.flush()
        for name in sorted(set(m.tags)):
            tag = db.scalar(select(Tag).where(Tag.name == name))
            if tag is None:
                tag = Tag(name=name)
                db.add(tag)
                db.flush()
            db.add(SkillTag(skill_id=skill.id, tag_id=tag.id))
        for path, content in files.items():
            db.add(
                SkillFile(
                    version_id=version.id,
                    path=path,
                    content=content,
                    checksum=hashlib.sha256(content).hexdigest(),
                )
            )
        skill.public_version_id = version.id
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug")
    args = parser.parse_args()
    if engine.url.host not in {"127.0.0.1", "localhost", "::1"}:
        parser.error("Apenas PostgreSQL local")
    try:
        with Session(engine) as db:
            created = publish(db, args.slug)
    except (OSError, ValueError, SQLAlchemyError):
        parser.error("Publicação cancelada. Confira aprovação, pacote e banco local.")
    print("Publicação concluída." if created else "Versão já publicada.")
