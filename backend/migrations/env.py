from alembic import context

from app.core.database import engine
from app.modules.admin.models import AuditEvent
from app.modules.auth.models import User
from app.modules.catalog.models import Skill
from app.modules.workspace.models import Favorite

assert User.metadata is Skill.metadata is AuditEvent.metadata is Favorite.metadata

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Skill.metadata)
    with context.begin_transaction():
        context.run_migrations()
