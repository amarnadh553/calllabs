import logging
import traceback
from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, Response
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from starlette.types import ASGIApp, Message, Receive, Scope, Send

log = logging.getLogger(__name__)


class ExceptionTracebackMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        response_started = False
        async def _send(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)
        try:
            await self.app(scope, receive, _send)
        except Exception as exc:
            self._record_exception_on_span(exc)
            log.exception(exc)
            request = Request(scope)
            response = self._error_response(request, exc)
            if not response_started:
                await response(scope, receive, send)

    @staticmethod
    def _record_exception_on_span(exc: Exception) -> None:
        span = trace.get_current_span()
        if span and span.is_recording():
            span.set_status(Status(StatusCode.ERROR, str(exc)))
            span.set_attribute("error.type", exc.__class__.__name__)
            span.set_attribute("error.message", str(exc))
            span.set_attribute("error.stacktrace", "".join(traceback.format_tb(exc.__traceback__)))
            span.record_exception(exc)

    @staticmethod
    def _error_response(request: Request, exc: Exception) -> Response:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=jsonable_encoder({"detail": str(exc)}))