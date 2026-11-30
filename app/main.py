
import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exception_handlers import http_exception_handler
from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse

from app.config import get_settings
from app.routers import api_router, router, static_files, templates

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.database import ensure_db_and_tables

    # Production has no fixed-password demo users.
    settings = get_settings()
    if settings.env.lower() in {"production", "prod"}:
        if (
            len(settings.secret_key) < 32
            or settings.secret_key
            == "YouShouldChangeThisSecretKeyToSomethingLongAndRandom"
        ):
            raise RuntimeError(
                "Configure a private, strong production SECRET_KEY"
            )
        if settings.database_uri.startswith("sqlite"):
            raise RuntimeError(
                "Production requires a persistent PostgreSQL database"
            )
        ensure_db_and_tables()
        from app.production_bootstrap import bootstrap_users_from_environment
        bootstrap_users_from_environment()
    else:
        from app.seed import seed
        seed(reset=False)
    yield


app = FastAPI(
    middleware=[
        Middleware(SessionMiddleware, secret_key=get_settings().secret_key)
    ],
    lifespan=lifespan,
)

app.include_router(router)
app.include_router(api_router)
app.mount("/static", static_files, name="static")


@app.middleware("http")
async def recover_uninitialized_db(request: Request, call_next):
    """If a request hits a missing schema, create tables once and retry."""
    from app.database import recover_if_uninitialized

    try:
        return await call_next(request)
    except Exception as exc:  # noqa: BLE001 — catch then re-raise if not DB init
        if not recover_if_uninitialized(exc):
            raise
        logger.info("Retrying %s after database init", request.url.path)
        try:
            return await call_next(request)
        except Exception:
            # Schema exists now but the prior response may still need a refresh.
            if request.method.upper() == "GET":
                return RedirectResponse(
                    url=str(request.url),
                    status_code=303,
                )
            raise


@app.get("/health")
async def health():
    return {
        "ok": True,
        "status": "ok",
        "scenario": "student-accommodation",
        "version": "0.2.0",
    }


# 401 - User is not authenticated.
@app.exception_handler(status.HTTP_401_UNAUTHORIZED)
async def unauthorized_redirect_handler(
    request: Request,
    exc: HTTPException,
):
    if request.url.path.removeprefix(
        request.scope.get("root_path", "")
    ).startswith("/api/"):
        return await http_exception_handler(request, exc)

    return templates.TemplateResponse(
        request=request,
        name="401.html",
        status_code=exc.status_code,
    )


# 403 - User is authenticated but lacks permission.
@app.exception_handler(status.HTTP_403_FORBIDDEN)
async def forbidden_handler(
    request: Request,
    exc: HTTPException,
):
    if request.url.path.removeprefix(
        request.scope.get("root_path", "")
    ).startswith("/api/"):
        return await http_exception_handler(request, exc)

    return templates.TemplateResponse(
        request=request,
        name="403.html",
        status_code=exc.status_code,
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=get_settings().app_host,
        port=get_settings().app_port,
        reload=get_settings().env.lower() != "production",
    )
