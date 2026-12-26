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

URL = "/api/v1/me/skills"


def test_private_copies() -> None:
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
                db.commit()
            client = TestClient(
                app,
                headers={
                    "origin": "http://localhost:3000",
                    "x-skillvault": "1",
                    "content-type": "application/json",
                },
            )
            data = {
                "slug": slug,
                "version": "1.0.0",
                "kind": "prompt",
                "name": "Meu resumo",
                "content": "Conteúdo privado",
            }
            assert client.post(URL, json=data).status_code == 401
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
            assert (
                client.post(URL, json={**data, "kind": "markdown"}).status_code == 422
            )
            assert (
                client.post(
                    URL, json={**data, "parameters": {"other": "x"}}
                ).status_code
                == 422
            )
            response = client.post(URL, json=data)
            assert response.status_code == 201
            item = response.json()
            path = URL + "/" + item["id"]
            export = path + "/export"
            assert item["revision"] == 1 and item["version"] == "1.0.0"
            assert "content" not in client.get(URL).json()[0]
            assert client.get(export).text == data["content"]
            change = {"revision": 1, "name": "Revisado", "content": "Texto atualizado"}
            client.cookies.set(COOKIE, "bob")
            assert client.get(URL).json() == []
            for r in [
                client.get(path),
                client.get(export),
                client.patch(path, json=change),
                client.delete(path + "?revision=1"),
            ]:
                assert r.status_code == 404 and "privado" not in r.text
            client.cookies.set(COOKIE, "alice")
            assert (
                client.patch(
                    path, json=change, headers={"origin": "https://example.org"}
                ).status_code
                == 403
            )
            assert client.patch(path, json=change).json()["revision"] == 2
            assert client.patch(path, json=change).status_code == 409
            assert client.delete(path + "?revision=1").status_code == 409
            assert client.get(export).text == change["content"]
            assert client.get(export).headers["cache-control"] == "no-store"
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                newer = draft(
                    db,
                    slug,
                    {k: b.replace(b"1.0.0", b"1.1.0") for k, b in files.items()},
                    "Produtividade",
                )
                transition(db, newer.id, "review")
                transition(db, newer.id, "publish")
                db.commit()
                assert client.get(path).json()["version"] == "1.0.0"
                assert client.get(export).status_code == 200
                transition(db, vid, "revoke")
                db.commit()
            assert client.get(export).status_code == 409
            assert client.get(path).json()["revoked"]
            assert client.delete(path + "?revision=2").status_code == 204
            assert client.get(path).status_code == 404
            assert client.get(URL).json() == []
        finally:
            app.dependency_overrides.pop(session)
            outer.rollback()
