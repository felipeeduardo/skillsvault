from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.database import engine
from app.main import app
from app.modules.admin.service import draft, transition
from app.modules.auth.api import COOKIE, session
from app.modules.auth.models import LoginSession, User
from app.modules.auth.service import digest
from app.modules.catalog.publish import REGISTRY

URL = "/api/v1/me/favorites"


def test_owner_isolation() -> None:
    with engine.connect() as conn:
        outer = conn.begin()

        def scoped() -> Iterator[Session]:
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                yield db

        app.dependency_overrides[session] = scoped
        try:
            slug = "private-" + uuid4().hex
            root = REGISTRY / "organizar-notas"
            files = {
                p.name: p.read_bytes().replace(b"organizar-notas", slug.encode())
                for p in root.iterdir()
            }
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                for token in ["alice", "bob"]:
                    user = User(
                        email=f"{uuid4().hex}@example.com", password_hash="unused"
                    )
                    db.add(user)
                    db.flush()
                    db.add(
                        LoginSession(
                            user_id=user.id,
                            digest=digest(token),
                            expires=datetime.now(UTC) + timedelta(hours=1),
                        )
                    )
                v = draft(db, slug, files, "Produtividade")
                vid = v.id
                sid = str(v.skill_id)
                db.commit()
            data = {"skill_id": sid}
            client = TestClient(
                app,
                headers={
                    "origin": "http://localhost:3000",
                    "x-skillvault": "1",
                    "content-type": "application/json",
                },
            )
            path = f"{URL}/{sid}"
            assert client.get(URL).status_code == 401
            assert client.post(URL, json=data).status_code == 401
            assert client.delete(path).status_code == 401
            client.cookies.set(COOKIE, "alice")
            assert client.post(URL, json=data).status_code == 404
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                transition(db, vid, "review")
                transition(db, vid, "publish")
                db.commit()
            assert (
                client.post(URL, json={**data, "user_id": str(uuid4())}).status_code
                == 422
            )
            for _ in range(2):
                assert client.post(URL, json=data).status_code == 204
            listing = client.get(URL)
            assert listing.headers["cache-control"] == "no-store"
            assert [x["skill_id"] for x in listing.json()] == [sid]
            assert client.get(URL + "?offset=1").json() == []
            assert (
                client.delete(
                    path, headers={"origin": "https://example.org"}
                ).status_code
                == 403
            )
            client.cookies.set(COOKIE, "bob")
            assert client.get(URL).json() == []
            assert client.delete(path).status_code == 204
            assert client.post(URL, json=data).status_code == 204
            assert client.delete(path).status_code == 204
            assert client.get(URL).json() == []
            client.cookies.set(COOKIE, "alice")
            assert client.get(URL + "?skill_id=" + sid).json() == listing.json()
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                v = draft(
                    db,
                    slug,
                    {k: b.replace(b"1.0.0", b"1.1.0") for k, b in files.items()},
                    "Produtividade",
                )
                transition(db, v.id, "review")
                transition(db, v.id, "publish")
                db.commit()
                assert client.get(URL).json()[0]["version"] == "1.1.0"
                transition(db, v.id, "revoke")
                db.commit()
            assert client.get(URL).json() == []
            assert client.post(URL, json=data).status_code == 404
            assert client.delete(path).status_code == 204
        finally:
            app.dependency_overrides.pop(session)
            outer.rollback()
