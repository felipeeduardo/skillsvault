import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from .models import Attempt, LoginSession, User

hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_urlsafe())
LIFETIME = 8 * 3600


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def allowed(db: Session, action: str, subject: str) -> bool:
    now = datetime.now(UTC)
    db.execute(delete(Attempt).where(Attempt.expires <= now))
    for key, limit in [(action, 100), (action + ":" + subject, 5)]:
        stmt = insert(Attempt).values(
            key=digest(key), count=1, expires=now + timedelta(minutes=5)
        )
        count = db.scalar(
            stmt.on_conflict_do_update(
                index_elements=[Attempt.key], set_={"count": Attempt.count + 1}
            ).returning(Attempt.count)
        )
        if count is None or count > limit:
            db.commit()
            return False
    db.commit()
    return True


def register(db: Session, email: str, password: str) -> None:
    db.execute(
        insert(User)
        .values(email=email, password_hash=hasher.hash(password))
        .on_conflict_do_nothing(index_elements=[User.email])
    )
    db.commit()


def login(db: Session, email: str, password: str) -> tuple[User, str] | None:
    user = db.scalar(select(User).where(User.email == email).with_for_update())
    try:
        hasher.verify(user.password_hash if user else dummy, password)
    except VerifyMismatchError:
        return None
    if not user:
        return None
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    db.execute(delete(LoginSession).where(LoginSession.expires <= now))
    db.add(
        LoginSession(
            digest=digest(token),
            user_id=user.id,
            expires=now + timedelta(seconds=LIFETIME),
        )
    )
    db.commit()
    return user, token


def request_reset(db: Session, email: str) -> None:
    user = db.scalar(select(User).where(User.email == email).with_for_update())
    now = datetime.now(UTC)
    if user and (not user.recovery_until or user.recovery_until <= now):
        user.recovery_until = now + timedelta(minutes=15)
        user.reset_hash = None
    db.commit()


def issue(db: Session, email: str) -> str | None:
    user = db.scalar(
        select(User)
        .where(
            User.email == email,
            User.recovery_until > datetime.now(UTC),
            User.reset_hash.is_(None),
        )
        .with_for_update()
    )
    if not user:
        return None
    token = secrets.token_urlsafe(32)
    user.reset_hash = digest(token)
    db.commit()
    return token


def reset(db: Session, token: str, password: str) -> bool:
    user = db.scalar(
        select(User)
        .where(
            User.reset_hash == digest(token), User.recovery_until > datetime.now(UTC)
        )
        .with_for_update()
    )
    if not user:
        return False
    user.password_hash = hasher.hash(password)
    user.reset_hash = None
    user.recovery_until = None
    db.execute(delete(LoginSession).where(LoginSession.user_id == user.id))
    db.commit()
    return True
