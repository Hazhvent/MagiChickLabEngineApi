from typing import Protocol
from fastapi import Response
from core.exceptions.api_exception import ApiException

class IErrorHandlingService(Protocol):
  
    async def write_error_response_async(self, exception: ApiException) -> Response:
        ...

    def log_error(self, error: Exception) -> None:
        ...