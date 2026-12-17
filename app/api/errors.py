from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from redis.exceptions import ConnectionError as RedisConnectionError

from app.services.errors import ServiceError

NUMBER_ERRORS = {"decimal_parsing", "decimal_type", "float_parsing", "float_type"}
INTEGER_ERRORS = {"int_parsing", "int_type", "int_from_float"}


def friendly_message(err: dict) -> str:
    """Turn Pydantic messages into something clearer for the user."""
    kind = err["type"]
    value = err.get("input")
    empty = value is None or (isinstance(value, str) and not value.strip())

    if kind == "missing" or (empty and (kind in NUMBER_ERRORS | INTEGER_ERRORS)):
        return "This field is required"
    if kind == "string_too_short" and err.get("ctx", {}).get("min_length") == 1:
        return "This field is required"
    if kind in NUMBER_ERRORS:
        return "Must be a number"
    if kind in INTEGER_ERRORS:
        return "Must be a whole number"
    if kind == "value_error" and "not a valid email address" in err["msg"]:
        return "Enter a valid email address"
    return err["msg"].removeprefix("Value error, ")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ServiceError)
    async def service_error(_: Request, exc: ServiceError) -> JSONResponse:
        content = {"detail": exc.message}
        if exc.code:
            content["code"] = exc.code
        return JSONResponse(status_code=exc.status_code, content=content, headers=exc.headers)

    @app.exception_handler(RedisConnectionError)
    async def redis_down(_: Request, __: RedisConnectionError) -> JSONResponse:
        # Sessions live in Redis: without it nobody can be authenticated.
        return JSONResponse(
            status_code=503, content={"detail": "Login service is unavailable, try again shortly"}
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = [str(part) for part in err["loc"]]
            field = (
                ".".join(loc[1:]) if loc and loc[0] in {"body", "query", "path"} else ".".join(loc)
            )
            errors.append({"field": field or None, "message": friendly_message(err)})
        return JSONResponse(
            status_code=422,
            content={"detail": "Some values are invalid", "errors": errors},
        )
