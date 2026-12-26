from io import BytesIO
from zipfile import ZipFile, ZipInfo


def archive_bytes(slug: str, files: dict[str, bytes]) -> bytes:
    out = BytesIO()
    with ZipFile(out, "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo(f"{slug}/{name}"), data)
    return out.getvalue()


def prompt(markdown: str, files: dict[str, bytes]) -> str:
    lines = markdown.splitlines()
    body = "\n".join(lines[lines.index("---", 1) + 1 :]).strip()
    for name, data in sorted(files.items()):
        if name not in ("SKILL.md", "skillvault.json"):
            body += f"\n\n## {name}\n{data.decode()}"
    return body
