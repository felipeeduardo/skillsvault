import shutil
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.modules.catalog.models import Skill, SkillVersion
from app.modules.catalog.publish import REGISTRY, publish


def test_publication(tmp_path: Path) -> None:
    slug = "organizar-notas"
    root = tmp_path / "registry"
    shutil.copytree(REGISTRY, root)
    with engine.connect() as conn:
        transaction = conn.begin()
        try:
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                with pytest.raises(ValueError, match="sem aprovação"):
                    publish(db, "../invalid", root)
                publish(db, slug, root)
                assert not publish(db, slug, root)
                with db.begin():
                    skill = db.scalars(select(Skill).where(Skill.slug == slug)).one()
                    version = db.scalars(
                        select(SkillVersion).where(SkillVersion.skill_id == skill.id)
                    ).one()
                    assert version.id == skill.public_version_id
                    assert version.version == "1.0.0"
                    version.status = "revoked"
                with pytest.raises(ValueError, match="já cadastrada"):
                    publish(db, slug, root)
                with (root / slug / "SKILL.md").open("a") as file:
                    file.write("alteração")
                with pytest.raises(ValueError, match="divergente"):
                    publish(db, slug, root)
        finally:
            transaction.rollback()
