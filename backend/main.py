import json
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from database import migrate
from generated.apis.default_api import confirm_meeting, router
from problems import ApiProblem, field_error
from schedule.confirmation import collect_time_error


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    migrate()
    yield


class CalendarApp(FastAPI):
    def openapi(self) -> dict[str, Any]:
        if self.openapi_schema is None:
            contract = Path(__file__).resolve().parents[1] / "api" / "openapi.json"
            self.openapi_schema = json.loads(contract.read_text())
        return self.openapi_schema


app = CalendarApp(title="Календарь звонков", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(ApiProblem)
async def api_problem(request: Request, exc: ApiProblem) -> JSONResponse:
    return exc.response()


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        field_error(error["loc"], error["type"], error["msg"]) for error in exc.errors()
    ]
    if request.scope.get("endpoint") is confirm_meeting:
        collect_time_error(exc.body, errors)
    return ApiProblem("validation_failed", errors=errors).response()


@app.exception_handler(Exception)
async def internal_error(request: Request, exc: Exception) -> JSONResponse:
    return ApiProblem("internal_error").response()
