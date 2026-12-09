from typing import Any
from fastapi import Request, Response
from core.exceptions.api_exception import ApiSubError
from core.exceptions.exceptions import (
    UnprocessableEntityException, 
    UnsupportedMediaTypeException, 
    BadRequestException
)
from core.constants.api.settings_constants import SettingsConstants
from infrastructure.error_handling import ErrorHandling 

async def custom_validation_exception_handler(_: Request, exc: Any) -> Response:
    error_service = ErrorHandling()
    errors = exc.errors()

    if errors:
        # Extraemos la ubicación y el campo del primer error detectado
        first_error = errors[0]
        loc = first_error.get(SettingsConstants.PYDANTIC_LOC_KEY, [])
        field = str(loc[SettingsConstants.LAST_ELEMENT_INDEX])

        # 1. Si el loc es 'body' -> 415 Unsupported Media Type
        if field == SettingsConstants.PYDANTIC_BODY_LOCATION:
            return await error_service.write_error_response_async(UnsupportedMediaTypeException())

        # 2. Si el campo es '407' -> 400 Bad Request 
        if field == SettingsConstants.PYDANTIC_JSON_DECODE_ERROR:
            return await error_service.write_error_response_async(BadRequestException())

    # 3. Si no es un error de protocolo, mapeamos sub_errors para el 422
    sub_errors = [
        ApiSubError(
            field=str(error[SettingsConstants.PYDANTIC_LOC_KEY][SettingsConstants.LAST_ELEMENT_INDEX]), 
            message=error[SettingsConstants.PYDANTIC_MSG_KEY]
        )
        for error in errors
    ]
    
    validation_exception = UnprocessableEntityException(sub_errors=sub_errors)   
    
    return await error_service.write_error_response_async(validation_exception)