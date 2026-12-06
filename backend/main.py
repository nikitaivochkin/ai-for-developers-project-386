import json
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from database import migrate
from generated.routes import router
from problems import http_error, internal_error, validation_failed


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    migrate()
    yield


app = FastAPI(title="Календарь звонков", lifespan=lifespan)
app.exception_handler(RequestValidationError)(validation_failed)
app.exception_handler(HTTPException)(http_error)
app.exception_handler(Exception)(internal_error)
app.include_router(router)


@cache
def contract_schema() -> dict[str, Any]:
    schema = Path(__file__).resolve().parents[1] / "contract/openapi.json"
    return json.loads(schema.read_text(encoding="utf-8"))


app.openapi = contract_schema
