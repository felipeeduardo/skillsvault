from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.main import app
from app.modules.auth.api import require_admin, require_editor, session
from app.modules.auth.models import LoginSession, User
from app.modules.auth.service import issue

AUTH = "/api/v1/auth/"
ME = "/api/v1/users/me"


def test_account() -> None:
    email = f"{uuid4().hex}@example.com"
    data = {"email": email, "password": "senha-sintetica-123"}
    with engine.connect() as conn:
        transaction = conn.begin()
        try:

            def override() -> Session:
                return Session(
                    conn,
                    join_transaction_mode="create_savepoint",
                    expire_on_commit=False,
                )

            def scoped() -> Iterator[Session]:
                with override() as db:
                    yield db

            app.dependency_overrides[session] = scoped
            client = TestClient(app, base_url="https://testserver")
            assert client.post(AUTH + "register", json=data).status_code == 403
            client.headers.update(
                {"Origin": "http://localhost:3000", "X-SkillVault": "1"}
            )
            bad = client.post(AUTH + "register", json={**data, "role": "admin"})
            assert bad.status_code == 422 and data["password"] not in bad.text
            short = client.post(AUTH + "register", json={**data, "password": "abcdef"})
            assert short.status_code == 422 and "abcdef" not in short.text
            for _ in range(2):
                assert client.post(AUTH + "register", json=data).status_code == 202
            assert client.get(ME).status_code == 401
            response = client.post(AUTH + "login", json=data)
            assert response.json() == {"email": email, "role": "user"}
            assert all(
                x in response.headers["set-cookie"].lower()
                for x in ("httponly", "secure", "samesite=lax")
            )
            assert client.get(ME).status_code == 200
            assert client.post(AUTH + "logout", json={}).status_code == 204
            assert client.get(ME).status_code == 401
            assert client.post(AUTH + "login", json=data).status_code == 200
            for address in [email, "missing@example.com"]:
                assert (
                    client.post(AUTH + "recovery", json={"email": address}).status_code
                    == 202
                )
            with override() as db:
                token = issue(db, email)
                assert token and issue(db, email) is None
                user = db.scalars(select(User).where(User.email == email)).one()
                assert (
                    user.password_hash.startswith("$argon2id$")
                    and user.reset_hash != token
                )
                with pytest.raises(HTTPException):
                    require_editor(user)
                user.role = "editor"
                assert require_editor(user) == user
                with pytest.raises(HTTPException):
                    require_admin(user)
                user.role = "admin"
                assert require_admin(user) == user
            reset = {"token": token, "password": "nova-senha-sintetica"}
            assert client.post(AUTH + "reset", json=reset).status_code == 204
            assert client.post(AUTH + "reset", json=reset).status_code == 400
            assert client.get(ME).status_code == 401
            assert client.post(AUTH + "login", json=data).status_code == 401
            data["password"] = reset["password"]
            assert client.post(AUTH + "login", json=data).status_code == 200
            with override() as db:
                record = db.scalars(
                    select(LoginSession).join(User).where(User.email == email)
                ).one()
                record.expires = datetime.now(UTC) - timedelta(seconds=1)
                db.commit()
            assert client.get(ME).status_code == 401
            assert client.post(AUTH + "login", json=data).status_code == 200
            assert client.post(AUTH + "login", json=data).status_code == 429
        finally:
            app.dependency_overrides.pop(session, None)
            transaction.rollback()
