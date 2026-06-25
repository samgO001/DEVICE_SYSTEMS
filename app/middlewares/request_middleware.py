import time
import uuid
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

# Set up middleware logger
logger = logging.getLogger("app.middleware")
logger.setLevel(logging.INFO)

# Make sure it prints to console if logging config isn't configured
if not logger.handlers:
    ch = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)


class RequestMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        # 1. Generate or propagate X-Request-ID
        request_id = request.headers.get("X-Request-ID")
        if not request_id:
            request_id = str(uuid.uuid4())
            
        request.state.request_id = request_id

        # 2. Measure response time
        start_time = time.time()

        # 3. Process request
        response: Response = await call_next(request)

        # 4. Calculate response time
        process_time = time.time() - start_time

        # 5. Inject response headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-App-Name"] = "device_systems"
        response.headers["X-Process-Time"] = f"{process_time:.6f}"

        # 6. Log request details
        logger.info(
            f"Method: {request.method} | Path: {request.url.path} | "
            f"Status: {response.status_code} | Process Time: {process_time:.6f}s | "
            f"Request ID: {request_id}"
        )

        return response
