"""Provisionamento local pelo operador com acesso ao banco."""

import argparse
import sys

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.modules.auth.models import LoginSession, User

from .models import AuditEvent


def provision(db: Session, email: str, role: str) -> None:
    if role not in {"user", "editor", "admin"}:
        raise ValueError("Papel inválido")
    with db.begin():
        user = db.scalar(
            select(User).where(User.email == email.strip().lower()).with_for_update()
        )
        if not user:
            raise ValueError("Conta não encontrada")
        if user.role == role:
            return
        user.role = role
        user.reset_hash = None
        user.recovery_until = None
        db.execute(delete(LoginSession).where(LoginSession.user_id == user.id))
        audit_event_action = f"local-role:{role}"
        db.add(
            AuditEvent(
                actor_id=None, target_id=user.id, action=audit_event_action, result="ok"
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["user", "editor", "admin"])
    args = parser.parse_args()
    if engine.url.host not in {"localhost", "127.0.0.1", "::1"}:
        sys.exit("Apenas banco local.")
    try:
        with Session(engine) as db:
            provision(db, input("E-mail da conta local verificada: "), args.role)
    except ValueError as error:
        sys.exit(str(error))
    print("Papel confirmado. Entre novamente se sua sessão foi encerrada.")
