"""FastAPI middleware — propagate correlation + session headers into audit logs."""

from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from darkai_common.correlation import new_correlation_id, set_correlation_id, set_session_id


class ForensicsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        cid = request.headers.get("x-correlation-id") or new_correlation_id()
        sid = request.headers.get("x-session-id")
        set_correlation_id(cid)
        set_session_id(sid)
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = cid
        if sid:
            response.headers["X-Session-ID"] = sid
        return response
