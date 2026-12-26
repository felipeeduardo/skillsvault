from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import check_database

router = APIRouter(prefix="/health", tags=["health"])


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Unavailable(BaseModel):
    code: Literal["not_ready"] = "not_ready"
    message: str = "Serviço temporariamente indisponível."
    request_id: UUID


@router.get("/live")
def live() -> Health:
    return Health()


@router.get("/ready", response_model=Health, responses={503: {"model": Unavailable}})
def ready() -> Health | JSONResponse:
    try:
        check_database()
    except SQLAlchemyError:
        error = Unavailable(request_id=uuid4())
        return JSONResponse(error.model_dump(mode="json"), status_code=503)
    return Health()
