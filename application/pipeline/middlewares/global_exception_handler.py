from typing import Awaitable, Callable

from fastapi import Request, Response
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Receive, Scope, Send

from core.exceptions.api_exception import ApiException
from core.exceptions.exceptions import InternalServerErrorException
from infrastructure.error_handling import ErrorHandling


class GlobalExceptionMiddleware:
    """Middleware ASGI para capturar errores de dominio y fallos inesperados sin pisar handlers de FastAPI."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.error_service = ErrorHandling()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        try:
            await self.app(scope, receive, send)
        except (RequestValidationError, StarletteHTTPException):
            raise
        except ApiException as api_ex:
            response = await self.error_service.write_error_response_async(api_ex)
            await response(scope, receive, send)
        except Exception as ex:
            self.error_service.log_error(ex)
            internal_ex = InternalServerErrorException()
            response = await self.error_service.write_error_response_async(internal_ex)
            await response(scope, receive, send)


async def global_exception_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    error_service = ErrorHandling()

    try:
        return await call_next(request)
    except (RequestValidationError, StarletteHTTPException):
        raise
    except ApiException as api_ex:
        return await error_service.write_error_response_async(api_ex)
    except Exception as ex:
        error_service.log_error(ex)
        internal_ex = InternalServerErrorException()
        return await error_service.write_error_response_async(internal_ex)