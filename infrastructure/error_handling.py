import logging
from fastapi.responses import JSONResponse
from fastapi import Response
from core.exceptions.api_exception import ApiException
from core.interfaces.i_error_handling_service import IErrorHandlingService
from core.constants.messages.error_messages import ErrorMessages
from core.constants.api.settings_constants import SettingsConstants
from fastapi.encoders import jsonable_encoder

class ErrorHandling(IErrorHandlingService):
    def __init__(self) -> None:
        self.logger = logging.getLogger(SettingsConstants.LOGGER_NAME)

    def log_error(self, error: Exception) -> None:
        self.logger.error(ErrorMessages.UNHANDLED_EXCEPTION_DANGER)
        self.logger.error(ErrorMessages.UNHANDLED_EXCEPTION_TYPE.format(ExceptionType=type(error).__name__))
        self.logger.error(ErrorMessages.UNHANDLED_EXCEPTION_MESSAGE.format(Message=str(error)))
        self.logger.error(ErrorMessages.UNHANDLED_EXCEPTION_STACKTRACE.format(StackTrace=SettingsConstants.SPACE_BLANK_PLACEHOLDER), exc_info=True)

    async def write_error_response_async(self, exception: ApiException) -> Response:
        error_payload = jsonable_encoder(
            exception.error_response, 
            exclude_none=True
        )
                
        return JSONResponse(
            status_code=exception.error_response.status_code,
            content=error_payload
        )