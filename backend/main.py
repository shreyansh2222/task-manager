import logging
from json import JSONDecodeError

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi import HTTPException as FastAPIHTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import settings
from backend.database import init_db
from backend.routes.task_routes import router as task_router

logger = logging.getLogger("task-manager")


def _json_error(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"success": False, "error": message},
    )


def _first_validation_message(exc: RequestValidationError) -> str:
    errors = exc.errors()
    if not errors:
        return "Validation error"
    first = errors[0]
    return first.get("msg") or "Validation error"


def _is_json_body_error(exc: RequestValidationError) -> bool:
    """
    FastAPI wraps body parsing issues (including invalid JSON) as validation errors.
    We map these to 400 instead of 422 for the "Invalid JSON body" requirement.
    """
    json_types = {
        "json_invalid",
        "value_error.jsondecode",
        "type_error.json",
    }
    for e in exc.errors():
        if e.get("type") in json_types:
            return True
    # Fallback: sometimes message contains JSON hints.
    msg = str(exc)
    return "JSON" in msg and ("decode" in msg or "invalid" in msg)


app = FastAPI(title="Task Manager API", version="1.0.0")

if settings.cors_allow_all_origins:
    # Development convenience: allow all origins.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(task_router)


@app.on_event("startup")
async def _startup() -> None:
    try:
        await init_db()
    except SQLAlchemyError:
        logger.exception("Database initialization failure")
        # If DB can't initialize, we fail fast.
        raise


@app.exception_handler(FastAPIHTTPException)
async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    return _json_error(exc.status_code, exc.detail or "Request failed")


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    if _is_json_body_error(exc):
        return _json_error(status.HTTP_400_BAD_REQUEST, "Invalid JSON body")
    return _json_error(status.HTTP_422_UNPROCESSABLE_ENTITY, _first_validation_message(exc))


@app.exception_handler(JSONDecodeError)
async def json_decode_exception_handler(request: Request, exc: JSONDecodeError):
    return _json_error(status.HTTP_400_BAD_REQUEST, "Invalid JSON body")


@app.exception_handler(SQLAlchemyError)
async def sql_alchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    # Do not leak internals; still provide a useful message.
    return _json_error(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database connection failure")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server error")
    return _json_error(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error")

