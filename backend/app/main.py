from fastapi import FastAPI, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.modules.admin.api import router as admin_router
from app.modules.auth.api import router as auth_router
from app.modules.builder.api import router as builder_router
from app.modules.builder.editor import router as editor_router
from app.modules.catalog.api import router as catalog_router
from app.modules.context.api import router as context_router
from app.modules.health import router
from app.modules.workspace.api import router as workspace_router
from app.modules.workspace.copies import router as copies_router

app = FastAPI(title="SkillVault")
app.include_router(router, prefix="/api/v1")
app.include_router(catalog_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(workspace_router, prefix="/api/v1")
app.include_router(copies_router, prefix="/api/v1")
app.include_router(builder_router, prefix="/api/v1")
app.include_router(editor_router, prefix="/api/v1")
app.include_router(context_router, prefix="/api/v1")


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> Response:
    if request.url.path.endswith("/preview") or request.url.path.startswith(
        ("/api/v1/auth/", "/api/v1/admin/", "/api/v1/me/skills")
    ):
        return JSONResponse(
            {"detail": "Confira os dados informados."},
            status_code=422,
            headers={"Cache-Control": "no-store"},
        )
    return await request_validation_exception_handler(request, exc)


app.include_router(admin_router, prefix="/api/v1")
