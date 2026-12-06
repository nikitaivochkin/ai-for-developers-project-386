from collections.abc import Mapping
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from generated.models import FieldErrorCode, Problem, ProblemCode, ValidationProblem


def _field_error(error: Any) -> dict[str, str]:
    location, *path = error["loc"]
    if error["type"] == "missing":
        code, detail = FieldErrorCode.required, "This field is required."
    elif path == ["durationMinutes"]:
        code, detail = (
            FieldErrorCode.invalid_duration,
            "Enter a whole number from 1 to 540.",
        )
    elif path in (["name"], ["description"]):
        code, detail = FieldErrorCode.invalid_text, "Enter non-blank text."
    else:
        code, detail = FieldErrorCode.invalid_value, "Enter a valid value."

    if location == "query":
        return {"in": "query", "name": str(path[0]), "code": code, "detail": detail}

    # A JSON parse offset is not a path inside the document.
    pointer = (
        ""
        if error["type"] == "json_invalid"
        else "".join(
            "/" + str(part).replace("~", "~0").replace("/", "~1") for part in path
        )
    )
    return {"in": "body", "pointer": pointer, "code": code, "detail": detail}


def _response(
    problem: Problem | ValidationProblem, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(
        problem.model_dump(mode="json", by_alias=True, exclude_none=True),
        status_code=problem.status,
        media_type="application/problem+json",
        headers=headers,
    )


async def validation_failed(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    code = ProblemCode.validation_failed
    return _response(
        ValidationProblem.model_validate(
            {
                "type": f"/problems/{code}",
                "code": code,
                "status": 422,
                "title": "Проверьте поля формы",
                "errors": [_field_error(error) for error in exc.errors()],
            }
        )
    )


async def internal_error(request: Request, exc: Exception) -> JSONResponse:
    code = ProblemCode.internal_error
    return _response(
        Problem(type=f"/problems/{code}", code=code, status=500, title="Ошибка сервера")
    )


async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    code, title = {
        400: (ProblemCode.bad_request, "Некорректный запрос"),
        404: (ProblemCode.not_found, "Ресурс не найден"),
        405: (ProblemCode.method_not_allowed, "Метод не поддерживается"),
    }.get(exc.status_code, (ProblemCode.http_error, "Ошибка запроса"))
    return _response(
        Problem(
            type=f"/problems/{code}", code=code, status=exc.status_code, title=title
        ),
        headers=exc.headers,
    )
