from typing import Any
from fastapi import Request, Response
from core.exceptions.api_exception import ApiException
from core.exceptions.http_errors_compendium import HttpErrorsCompendium
from infrastructure.error_handling import ErrorHandling

async def custom_protocol_exception_handler(_: Request, exc: Any) -> Response:
    # if (HttpErrorsCompendium.Map.ContainsKey(statusCode))
    if exc.status_code in HttpErrorsCompendium.MAP:
        error_service = ErrorHandling()
        
        # ApiException apiEx = new ApiException(statusCode);
        api_exception = ApiException(exc.status_code)
        
        # await errorResponseWriter.WriteErrorResponseAsync(...)
        return await error_service.write_error_response_async(api_exception)
    
    # Si no está en el mapa, lanzamos para que siga el flujo
    raise exc