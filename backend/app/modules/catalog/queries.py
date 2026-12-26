from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .models import Category, Skill, SkillTag, SkillVersion, Tag

published = (
    select(SkillVersion, Category)
    .join(Skill, Skill.public_version_id == SkillVersion.id)
    .join(Category, Category.id == Skill.category_id)
    .where(SkillVersion.status == "published")
)


def find(
    db: Session, q: str, category: str, kind: str, tag: str, limit: int, offset: int
) -> list[tuple[SkillVersion, Category]]:
    stmt = published
    if q.strip():
        term = q.strip()
        stmt = stmt.where(
            or_(
                SkillVersion.title.icontains(term, autoescape=True),
                SkillVersion.description.icontains(term, autoescape=True),
                Skill.slug.icontains(term, autoescape=True),
            )
        )
    if category:
        stmt = stmt.where(Category.slug == category)
    if kind:
        stmt = stmt.where(SkillVersion.kind == kind)
    if tag:
        stmt = (
            stmt.join(SkillTag, SkillTag.skill_id == Skill.id)
            .join(Tag, Tag.id == SkillTag.tag_id)
            .where(Tag.name == tag)
        )
    return [
        (v, c)
        for v, c in db.execute(
            stmt.order_by(SkillVersion.title, Skill.slug).limit(limit).offset(offset)
        )
    ]
