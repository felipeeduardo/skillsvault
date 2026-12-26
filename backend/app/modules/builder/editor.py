from fastapi import APIRouter, HTTPException, Response
from markdown_it import MarkdownIt
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.modules.catalog.registry import parse_header

router = APIRouter()
NO_STORE = {"Cache-Control": "no-store"}


class Document(BaseModel):
    model_config = ConfigDict(extra="forbid")
    markdown: str = Field(max_length=1048576)


class Rendered(BaseModel):
    name: str
    description: str
    html: str


def invalid(message: str, line: int | None = None) -> HTTPException:
    return HTTPException(
        422, detail={"message": message, "line": line}, headers=NO_STORE
    )


@router.post("/editor/preview")
def render_document(document: Document, response: Response) -> Rendered:
    response.headers.update(NO_STORE)
    source = document.markdown
    if len(source.encode()) > 1048576 or "\0" in source:
        raise invalid("Use texto UTF-8 sem caracteres nulos, com até 1 MiB.")
    lines = source.splitlines()
    if not lines or lines[0] != "---":
        raise invalid("Comece o cabeçalho YAML com --- na primeira linha.", 1)
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise invalid("Feche o cabeçalho YAML com --- em uma linha separada.") from None
    if "{{" in "\n".join(lines[1:end]):
        raise invalid("Use marcadores apenas no corpo da skill.")
    body = "\n".join(lines[end + 1 :]).strip()
    if not body:
        raise invalid("Escreva as instruções após o cabeçalho.", end + 2)
    try:
        header = parse_header(source)
    except ValidationError as error:
        field = next(iter(error.errors()[0]["loc"]), None)
        messages = {
            "name": "Use name com até 64 letras minúsculas, números e hífens simples.",
            "description": "Preencha description com até 1024 caracteres.",
            "compatibility": "Confira compatibility (até 500 caracteres).",
        }
        raise invalid(
            messages.get(str(field), "Informe name e description em um mapa YAML.")
        ) from None
    except ValueError as error:
        mark = getattr(error.__cause__, "problem_mark", None)
        line = int(mark.line) + 2 if mark is not None else None
        raise invalid(
            "Confira a sintaxe YAML, chaves repetidas e o limite de 16.384 caracteres. Tags, âncoras e aliases não são permitidos.",
            line,
        ) from None
    parser = (
        MarkdownIt("commonmark", {"html": False, "maxNesting": 20})
        .disable(["link", "image", "autolink"])
        .enable("table")
    )
    return Rendered(
        name=header.name, description=header.description, html=parser.render(body)
    )
