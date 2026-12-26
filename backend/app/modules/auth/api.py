import os
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import engine

from . import service
from .models import LoginSession, User

COOKIE = "sv_session"


def session() -> Iterator[Session]:
    with Session(engine) as db:
        yield db


Database = Annotated[Session, Depends(session)]


def protect(request: Request, response: Response) -> None:
    response.headers["Cache-Control"] = "no-store"
    if request.method in {"POST", "PATCH", "DELETE"} and (
        request.headers.get("origin")
        not in {"http://localhost:3000", "http://127.0.0.1:3000"}
        or request.headers.get("x-skillvault") != "1"
        or request.headers.get("content-type", "").split(";")[0] != "application/json"
    ):
        raise HTTPException(403, "Origem inválida.")


router = APIRouter(dependencies=[Depends(protect)])


class Address(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr


class Credentials(Address):
    password: SecretStr = Field(min_length=12, max_length=128)


class Reset(BaseModel):
    token: SecretStr = Field(min_length=32, max_length=128)
    password: SecretStr = Field(min_length=12, max_length=128)


class Profile(BaseModel):
    email: str
    role: str


def throttle(db: Session, action: str, key: str) -> None:
    if not service.allowed(db, action, key):
        raise HTTPException(429, "Tente novamente em cinco minutos.")


def authenticated(request: Request, db: Database) -> User:
    key = service.digest(request.cookies.get(COOKIE, ""))
    user = db.scalar(
        select(User)
        .join(LoginSession)
        .where(LoginSession.digest == key, LoginSession.expires > datetime.now(UTC))
    )
    if not user:
        raise HTTPException(401, "Entre na sua conta.")
    return user


def require_editor(user: Annotated[User, Depends(authenticated)]) -> User:
    if user.role not in {"editor", "admin"}:
        raise HTTPException(403, "Acesso restrito.")
    return user


def require_admin(user: Annotated[User, Depends(authenticated)]) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Acesso restrito.")
    return user


@router.post("/auth/register", status_code=202)
def register(data: Credentials, db: Database) -> None:
    email = data.email.lower()
    throttle(db, "register", email)
    service.register(db, email, data.password.get_secret_value())


@router.post("/auth/login")
def login(data: Credentials, response: Response, db: Database) -> Profile:
    email = data.email.lower()
    throttle(db, "login", email)
    result = service.login(db, email, data.password.get_secret_value())
    if not result:
        raise HTTPException(401, "E-mail ou senha inválidos.")
    user, token = result
    response.set_cookie(
        COOKIE,
        token,
        max_age=service.LIFETIME,
        httponly=True,
        secure=os.getenv("SV_LOCAL_HTTP") != "1",
        samesite="lax",
    )
    return Profile(email=user.email, role=user.role)


@router.get("/users/me")
def me(user: Annotated[User, Depends(authenticated)]) -> Profile:
    return Profile(email=user.email, role=user.role)


@router.post("/auth/logout", status_code=204)
def logout(request: Request, response: Response, db: Database) -> None:
    db.execute(
        delete(LoginSession).where(
            LoginSession.digest == service.digest(request.cookies.get(COOKIE, ""))
        )
    )
    db.commit()
    response.delete_cookie(COOKIE)


@router.post("/auth/recovery", status_code=202)
def recovery(data: Address, db: Database) -> None:
    email = data.email.lower()
    throttle(db, "recovery", email)
    service.request_reset(db, email)


@router.post("/auth/reset", status_code=204)
def reset(data: Reset, db: Database) -> None:
    token = data.token.get_secret_value()
    throttle(db, "reset", token)
    if not service.reset(db, token, data.password.get_secret_value()):
        raise HTTPException(400, "Código inválido ou expirado.")
