from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware
import structlog
import uuid

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.errors import (
    http_exception_handler,
    validation_exception_handler,
    unhandled_exception_handler,
)
from app.api.v1.api import api_router

setup_logging(settings.LOG_LEVEL)
log = structlog.get_logger()

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# CORS (prod + dev opcional)
allowed_origins = [
    "https://appp.diego-campos-proyectos.work",
    # deja esto solo si realmente usas Vite local contra la API remota:
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Error handlers (respuesta consistente)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    response = await call_next(request)

    # log estructurado
    log.info(
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
    )

    # opcional: devolver request id al cliente
    response.headers["X-Request-ID"] = request_id
    return response

app.include_router(api_router, prefix="/api/v1")
