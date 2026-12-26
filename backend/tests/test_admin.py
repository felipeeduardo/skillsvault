import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.main import app
from app.modules.admin.provision import provision
from app.modules.auth import api
from app.modules.auth.models import LoginSession, User
from app.modules.auth.service import digest
from app.modules.catalog import api as catalog
from app.modules.catalog.publish import REGISTRY

ADMIN = "/api/v1/admin"


def test_editorial_flow() -> None:
    with engine.connect() as conn:
        outer = conn.begin()

        def scoped() -> Iterator[Session]:
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                yield db

        app.dependency_overrides[api.session] = scoped
        app.dependency_overrides[catalog.session] = scoped
        try:
            client = TestClient(
                app,
                headers={
                    "origin": "http://localhost:3000",
                    "x-skillvault": "1",
                    "content-type": "application/json",
                },
            )
            assert client.get(ADMIN + "/skills").status_code == 401
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                for role in ["user", "editor", "admin"]:
                    user = User(
                        email=f"{uuid4().hex}@example.com",
                        role=role,
                        password_hash="unused",
                    )
                    db.add(user)
                    db.flush()
                    db.add(
                        LoginSession(
                            user_id=user.id,
                            digest=digest(role),
                            expires=datetime.now(UTC) + timedelta(hours=1),
                        )
                    )
                db.commit()
            client.cookies.set(api.COOKIE, "user")
            assert client.get(ADMIN + "/skills").status_code == 403
            root = REGISTRY / "organizar-notas"
            slug = "test-" + uuid4().hex
            files = {
                p.name: p.read_text().replace("organizar-notas", slug)
                for p in root.iterdir()
            }
            manifest = json.loads(files["skillvault.json"])
            manifest["parameters"] = [
                {"key": "tema", "type": "string", "label": "Tema", "required": True}
            ]
            files["skillvault.json"] = json.dumps(manifest)
            files["SKILL.md"] += "\nTema: {{tema}}"
            package = {"slug": slug, "files": files}
            assert client.post(ADMIN + "/skills", json=package).status_code == 403
            client.cookies.set(api.COOKIE, "editor")
            assert client.get(ADMIN + "/audit").status_code == 403
            response = client.post(ADMIN + "/skills", json=package)
            assert response.status_code == 201
            url = ADMIN + "/versions/" + response.json()["id"]
            public = "/api/v1/skills/" + slug
            assert client.get(public).status_code == 404
            assert client.get(url).json() == files
            assert client.post(url + "/review", json={}).status_code == 204
            assert client.post(url + "/publish", json={}).status_code == 403
            client.cookies.set(api.COOKIE, "admin")
            assert client.post(url + "/publish", json={}).status_code == 204
            assert client.get(public).status_code == 200
            assert client.post(ADMIN + "/skills", json=package).status_code == 409
            assert client.post(url + "/publish", json={}).status_code == 409
            download = public + "/versions/1.0.0/export?format=zip"
            original = client.get(download)
            assert original.status_code == 200
            preview = public + "/versions/1.0.0/preview"
            assert client.post(preview, json={}).status_code == 422
            result = client.post(preview, json={"values": {"tema": "Exemplo privado"}})
            assert result.json()["text"].endswith("Tema: Exemplo privado")
            context_url = "/api/v1/context/preview"
            source = {"slug": slug, "version": "1.0.0", "values": {"tema": "Encontro"}}
            context = {"objective": "Organizar", "skill": source}
            composed = client.post(context_url, json=context)
            assert composed.status_code == 200
            assert "Tema: Encontro" in composed.json()["text"]
            assert slug + " · v1.0.0" in composed.json()["text"]
            assert (
                client.post(
                    context_url, json={**context, "skill": {**source, "values": {}}}
                ).status_code
                == 422
            )
            assert (
                client.post(
                    context_url,
                    json={**context, "skill": {**source, "version": "0.9.0"}},
                ).status_code
                == 404
            )
            assert client.get(download).content == original.content
            assert "Exemplo privado" not in client.get(public).text
            assert client.post(url + "/revoke", json={}).status_code == 204
            assert client.post(context_url, json=context).status_code == 404
            assert client.get(download).status_code == 404
            assert client.get(public).status_code == 404
            assert client.post(url + "/publish", json={}).status_code == 409
            for number in ("1.1.0", "1.2.0"):
                package["files"] = {
                    k: v.replace("1.0.0", number) for k, v in files.items()
                }
                created = client.post(ADMIN + "/skills", json=package)
                assert created.status_code == 201
                next_url = ADMIN + "/versions/" + created.json()["id"]
                assert client.post(next_url + "/publish", json={}).status_code == 409
                assert client.post(next_url + "/review", json={}).status_code == 204
                assert client.post(next_url + "/publish", json={}).status_code == 204
                assert client.get(public).json()["manifest"]["version"] == number
            assert (
                client.get(public + "/versions/1.1.0/export?format=zip").status_code
                == 404
            )
            assert client.post(next_url + "/archive", json={}).status_code == 204
            assert client.get(public).status_code == 404
            events = client.get(ADMIN + "/audit").json()
            assert {"publish", "revoke", "draft", "review"} <= {
                e["action"] for e in events
            }
            assert "SKILL.md" not in json.dumps(events)
            with Session(conn, join_transaction_mode="create_savepoint") as db:
                email = db.scalars(
                    select(User.email)
                    .join(LoginSession)
                    .where(LoginSession.digest == digest("admin"))
                ).one()
                db.rollback()
                provision(db, email, "user")
            assert client.get(ADMIN + "/skills").status_code == 401
        finally:
            app.dependency_overrides.pop(api.session)
            app.dependency_overrides.pop(catalog.session)
            outer.rollback()
