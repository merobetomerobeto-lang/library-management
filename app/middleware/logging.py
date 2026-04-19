import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logger import logger


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        logger.info(f"→ {request.method} {request.url.path} | client={request.client.host if request.client else 'unknown'}")

        try:
            response = await call_next(request)
        except Exception as exc:
            logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}")
            raise

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"← {request.method} {request.url.path} | status={response.status_code} | {duration_ms:.1f}ms"
        )
        response.headers["X-Response-Time"] = f"{duration_ms:.1f}ms"
        return response
