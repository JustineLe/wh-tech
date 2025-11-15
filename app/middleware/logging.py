import logging
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        logger.info(f"REQ → {request.method} {request.url}")

        response = await call_next(request)

        logger.info(f"RES ← {request.method} {request.url} - {response.status_code}")
        return response
