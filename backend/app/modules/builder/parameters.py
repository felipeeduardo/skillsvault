import re
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

TOKEN = re.compile(r"\{\{([a-z][a-z0-9_]{0,63})\}\}")
Value = str | int | bool


class Parameter(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    key: str = Field(pattern=r"^[a-z][a-z0-9_]{0,63}$")
    label: str = Field(min_length=1, max_length=120)
    type: Literal["string", "enum", "integer", "boolean"]
    required: bool = False
    default: Value | None = None
    choices: list[str] = Field(default_factory=list, max_length=50)
    max_length: int | None = Field(default=None, ge=1, le=4000)
    minimum: int | None = Field(default=None, ge=-2147483648, le=2147483647)
    maximum: int | None = Field(default=None, ge=-2147483648, le=2147483647)

    def error(self, value: object) -> str | None:
        if value is None or (isinstance(value, str) and not value.strip()):
            return "Preencha este campo." if self.required else None
        if self.type == "string":
            if (
                not isinstance(value, str)
                or len(value) > (self.max_length or 4000)
                or "\0" in value
            ):
                return f"Use texto com até {self.max_length or 4000} caracteres."
        elif self.type == "enum":
            if not isinstance(value, str) or value not in self.choices:
                return "Escolha uma das opções disponíveis."
        elif self.type == "boolean":
            if type(value) is not bool:
                return "Escolha Sim ou Não."
        else:
            low = self.minimum if self.minimum is not None else -2147483648
            high = self.maximum if self.maximum is not None else 2147483647
            if type(value) is not int or not low <= value <= high:
                return f"Informe um número inteiro entre {low} e {high}."
        return None

    @model_validator(mode="after")
    def check(self) -> Self:
        if not self.label.strip() or self.key in {"constructor", "prototype"}:
            raise ValueError("Campo inválido")
        if (
            bool(self.choices) != (self.type == "enum")
            or len(set(self.choices)) != len(self.choices)
            or any(not v.strip() or len(v) > 120 for v in self.choices)
        ):
            raise ValueError("Opções inválidas")
        if self.type != "string" and self.max_length is not None:
            raise ValueError("Tamanho apenas para texto")
        if self.type != "integer" and (
            self.minimum is not None or self.maximum is not None
        ):
            raise ValueError("Limites apenas para inteiros")
        if (
            self.minimum is not None
            and self.maximum is not None
            and self.minimum > self.maximum
        ):
            raise ValueError("Intervalo inválido")
        if self.default is not None and (
            self.error(self.default)
            or (isinstance(self.default, str) and not self.default.strip())
        ):
            raise ValueError("Valor padrão inválido")
        return self


def check_template(body: str, fields: list[Parameter]) -> None:
    keys = {field.key for field in fields}
    matches = TOKEN.findall(body)
    rest = TOKEN.sub("", body)
    if (
        len(keys) != len(fields)
        or set(matches) != keys
        or len(matches) > 100
        or "{{" in rest
        or "}}" in rest
    ):
        raise ValueError(
            "Confira as variáveis declaradas e os marcadores no corpo da skill."
        )


def render(
    body: str, fields: list[Parameter], values: dict[str, object]
) -> tuple[str, dict[str, str]]:
    check_template(body, fields)
    errors: dict[str, str] = {}
    if values.keys() - {f.key for f in fields}:
        errors["_form"] = "Há campos que não pertencem a esta versão."
    replacements: dict[str, str] = {}
    for field in fields:
        value = values.get(field.key, field.default)
        if message := field.error(value):
            errors[field.key] = message
        elif value is None or (isinstance(value, str) and not value.strip()):
            replacements[field.key] = "não informado"
        elif isinstance(value, bool):
            replacements[field.key] = "sim" if value else "não"
        else:
            replacements[field.key] = str(value)
    if errors:
        return "", errors
    return TOKEN.sub(lambda match: replacements[match[1]], body), {}
