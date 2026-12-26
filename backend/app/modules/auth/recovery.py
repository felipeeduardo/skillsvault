import sys

from sqlalchemy.orm import Session

from app.core.database import engine

from .service import issue

if __name__ == "__main__":
    if not sys.stdout.isatty() or engine.url.host not in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        sys.exit("Use um terminal local e o banco de desenvolvimento.")
    email = input("E-mail após verificar identidade: ").strip().lower()
    with Session(engine) as db:
        print(issue(db, email) or "Nenhuma solicitação disponível.")
