from fastapi import FastAPI
from app.middleware.logging import LoggingMiddleware
from app.core.logging_config import setup_logging
from app.api.v1 import pool as pool_router

# Setup logging before app starts
setup_logging()

app = FastAPI(
    title="FastAPI + Postgres",
    version="1.0.0",
    description="API documentation for WH Tech project.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Register middleware
app.add_middleware(LoggingMiddleware)

# Register routes
app.include_router(pool_router.router, prefix="/api", tags=["Pools"])

@app.get("/", tags=["Health Check"])
async def root():
    return {"status": "ok"}
