from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from database import migrate
from generated.apis.default_api import router
from problems import ApiProblem, field_error


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    migrate()
    yield


app = FastAPI(title="Календарь звонков", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(ApiProblem)
async def api_problem(request: Request, exc: ApiProblem) -> JSONResponse:
    return exc.response()


@app.exception_handler(RequestValidationError)
async def invalid_request(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        field_error(error["loc"], error["type"], error["msg"]) for error in exc.errors()
    ]
    return ApiProblem("validation_failed", errors=errors).response()


@app.exception_handler(Exception)
async def internal_error(request: Request, exc: Exception) -> JSONResponse:
    return ApiProblem("internal_error").response()
