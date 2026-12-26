from fastapi import FastAPI

from app.modules.health import router

app = FastAPI(title="SkillVault")
app.include_router(router, prefix="/api/v1")
