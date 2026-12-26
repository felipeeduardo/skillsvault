from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Entity:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Category(Entity, Base):
    __tablename__ = "categories"
    __table_args__ = (CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'"),)
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    description: Mapped[str]


class Tag(Entity, Base):
    __tablename__ = "tags"
    name: Mapped[str] = mapped_column(String(64), unique=True)
    __table_args__ = (CheckConstraint("name = lower(btrim(name)) AND name <> ''"),)


class Skill(Entity, Base):
    __tablename__ = "skills"
    __table_args__ = (
        CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'"),
        ForeignKeyConstraint(
            ["id", "public_version_id"],
            ["skill_versions.skill_id", "skill_versions.id"],
            name="fk_public_version",
            use_alter=True,
        ),
    )
    slug: Mapped[str] = mapped_column(String(64), unique=True)
    category_id: Mapped[UUID] = mapped_column(ForeignKey("categories.id"), index=True)
    public_version_id: Mapped[UUID | None] = mapped_column(index=True)


class SkillTag(Base):
    __tablename__ = "skill_tags"
    skill_id: Mapped[UUID] = mapped_column(ForeignKey("skills.id"), primary_key=True)
    tag_id: Mapped[UUID] = mapped_column(
        ForeignKey("tags.id"), primary_key=True, index=True
    )


class SkillVersion(Entity, Base):
    __tablename__ = "skill_versions"
    __table_args__ = (
        UniqueConstraint("skill_id", "version"),
        CheckConstraint("kind IN ('instruction','context','tool','workflow')"),
        UniqueConstraint("skill_id", "id"),
        CheckConstraint(
            "status IN ('draft','review','published','archived','revoked')"
        ),
        CheckConstraint("status <> 'published' OR published_at IS NOT NULL"),
        CheckConstraint("checksum ~ '^[0-9a-f]{64}$'"),
        Index("ix_visibility", "status", "published_at", "id"),
        Index("ix_manifest_type", "kind"),
    )
    skill_id: Mapped[UUID] = mapped_column(ForeignKey("skills.id"))
    version: Mapped[str] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(16), default="draft")
    kind: Mapped[str] = mapped_column(String(32))
    title: Mapped[str]
    description: Mapped[str]
    manifest: Mapped[dict[str, object]] = mapped_column(JSONB)
    skill_md: Mapped[str]
    checksum: Mapped[str] = mapped_column(String(64))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SkillFile(Base):
    __tablename__ = "skill_files"
    __table_args__ = (
        CheckConstraint("octet_length(content) BETWEEN 1 AND 1048576"),
        CheckConstraint("checksum ~ '^[0-9a-f]{64}$'"),
        CheckConstraint("path !~ '(^/|(^|/)[.]{1,2}(/|$)|//)' AND path <> ''"),
    )
    version_id: Mapped[UUID] = mapped_column(
        ForeignKey("skill_versions.id"), primary_key=True
    )
    path: Mapped[str] = mapped_column(String(255), primary_key=True)
    content: Mapped[bytes]
    checksum: Mapped[str] = mapped_column(String(64))
