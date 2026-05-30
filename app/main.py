"""
Vladimir's Cabin — Travel Accounting Mini Program Backend
FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, users
from app.utils.exceptions import AppException
from app.utils.response import error_response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup / shutdown events."""
    # Startup: create tables (use Alembic migrations in production)
    # from app.core.database import engine, Base
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    from app.core.database import engine
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS — allow WeChat Mini Program requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return error_response(
        message=exc.detail,
        error_code=exc.error_code,
        status_code=exc.status_code,
    )


# Register routers
app.include_router(auth.router)
app.include_router(users.router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}
