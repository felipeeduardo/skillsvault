import hashlib
import json
import re
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError
from ruamel.yaml.tokens import AliasToken, AnchorToken, TagToken

from app.modules.builder.parameters import Parameter, check_template

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Slug = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=64)
]


class Manifest(BaseModel):
    model_config = ConfigDict(strict=True)
    schema_version: Literal[1]
    slug: Slug
    title: Text
    version: str = Field(pattern=r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
    locale: Text
    category: Slug
    tags: list[Slug]
    type: Literal["instruction", "context", "tool", "workflow"]
    difficulty: Literal["beginner", "intermediate", "advanced"]
    author: Text
    license: Text
    provenance: Text
    parameters: list[Parameter] = Field(max_length=40)
    dependencies: list[dict[str, object]]
    permissions: list[Text]
    compatibility: list[dict[str, Text]]
    limitations: list[Text] = Field(min_length=1)
    usage_examples: list[Text] = Field(min_length=1)
    requires_confirmation: bool


class Header(BaseModel):
    name: Slug
    description: Text = Field(max_length=1024)
    compatibility: Text | None = Field(default=None, max_length=500)


def parse_header(markdown: str) -> Header:
    lines = markdown.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("Frontmatter ausente")
    end = lines.index("---", 1)
    raw = "\n".join(lines[1:end])
    if len(raw) > 16384 or not "".join(lines[end + 1 :]).strip():
        raise ValueError("Cabeçalho excessivo ou instruções ausentes")
    yaml = YAML(typ="safe", pure=True)
    try:
        if any(
            isinstance(t, (AliasToken, AnchorToken, TagToken))
            for t in yaml.scan(raw)  # pyright: ignore[reportUnknownMemberType]
        ):
            raise ValueError("YAML não permitido")
        return Header.model_validate(yaml.load(raw))  # pyright: ignore[reportUnknownMemberType]
    except (YAMLError, RecursionError) as exc:
        raise ValueError("YAML inválido") from exc


def validate_files(files: dict[str, bytes]) -> None:
    if len(files) > 50 or sum(map(len, files.values())) > 5 * 1024**2:
        raise ValueError("Pacote excessivo")
    if len({name.casefold() for name in files}) != len(files):
        raise ValueError("Nomes de arquivos ambíguos")
    for name, data in files.items():
        if name not in ("SKILL.md", "skillvault.json") and not re.fullmatch(
            r"(references|assets|examples)/([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+\.(md|txt|json)",
            name,
        ):
            raise ValueError("Caminho inválido")
        if not 0 < len(data) <= 1024**2 or b"\0" in data or len(name) > 255:
            raise ValueError("Arquivo inválido")
        data.decode("utf-8")


def checksum(files: dict[str, bytes]) -> str:
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Campo JSON duplicado")
    return result


def validate_package(slug: str, files: dict[str, bytes]) -> tuple[Manifest, Header]:
    validate_files(files)
    if not {"SKILL.md", "skillvault.json"} <= files.keys():
        raise ValueError("Pacote incompleto")
    try:
        manifest = Manifest.model_validate(
            json.loads(
                files["skillvault.json"].decode(), object_pairs_hook=unique_fields
            )
        )
    except RecursionError as exc:
        raise ValueError("Manifesto excessivamente aninhado") from exc
    markdown = files["SKILL.md"].decode()
    header = parse_header(markdown)
    lines = markdown.splitlines()
    end = lines.index("---", 1)
    if "{{" in "\n".join(lines[:end]):
        raise ValueError("Marcadores não permitidos no cabeçalho")
    check_template("\n".join(lines[end + 1 :]), manifest.parameters)
    if manifest.slug != slug or header.name != slug:
        raise ValueError("Identidade divergente")
    return manifest, header


def read_package(root: Path) -> tuple[Manifest, Header, dict[str, bytes]]:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Diretório inválido")
    files: dict[str, bytes] = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("Link simbólico")
        if path.is_dir():
            continue
        if not path.is_file() or path.stat().st_size > 1024**2:
            raise ValueError("Arquivo inválido")
        files[path.relative_to(root).as_posix()] = path.read_bytes()
        validate_files(files)
    manifest, header = validate_package(root.name, files)
    return manifest, header, files
