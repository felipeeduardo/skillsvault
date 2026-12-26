from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from app.modules.catalog.api import Database, current, verified_files
from app.modules.catalog.exports import prompt
from app.modules.catalog.registry import Manifest

from .example import BODY, FIELDS
from .parameters import Parameter, render

router = APIRouter()


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    values: dict[str, object] = Field(default_factory=dict, max_length=40)


class Preview(BaseModel):
    text: str


def preview(
    response: Response, body: str, fields: list[Parameter], data: Inputs
) -> Preview:
    response.headers["Cache-Control"] = "no-store"
    text, errors = render(body, fields, data.values)
    if errors:
        raise HTTPException(422, detail=errors, headers={"Cache-Control": "no-store"})
    return Preview(text=text)


@router.get("/builder/example")
def example() -> list[Parameter]:
    return FIELDS


@router.post("/builder/example/preview")
def example_preview(response: Response, data: Inputs) -> Preview:
    return preview(response, BODY, FIELDS, data)


@router.post("/skills/{slug}/versions/{version}/preview")
def skill_preview(
    db: Database, slug: str, version: str, data: Inputs, response: Response
) -> Preview:
    v, _ = current(db, slug)
    if v.version != version:
        raise HTTPException(404, "Versão indisponível.")
    files = verified_files(db, v, slug)
    manifest = Manifest.model_validate(v.manifest)
    result = preview(response, prompt(v.skill_md, {}), manifest.parameters, data)
    for name, content in sorted(files.items()):
        if name not in ("SKILL.md", "skillvault.json"):
            result.text += f"\n\n## {name}\n{content.decode()}"
    return result
