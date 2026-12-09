from typing import Optional, List
from core.exceptions.api_exception import ApiException, ApiSubError

class BadRequestException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(400, detail=message)

class UnauthorizedException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(401, detail=message)

class NotFoundException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(404, detail=message)

class MethodNotAllowedException(ApiException):
    def __init__(self):
        super().__init__(405)

class UnsupportedMediaTypeException(ApiException):
    def __init__(self):
        super().__init__(415)

class UnprocessableEntityException(ApiException):
    def __init__(self, sub_errors: List[ApiSubError]):
        super().__init__(422, sub_errors=sub_errors)

class InternalServerErrorException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(500, detail=message)

class ServiceUnavailableException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(503, detail=message)

class InsufficientStorageException(ApiException):
    def __init__(self, message: Optional[str] = None):
        super().__init__(507, detail=message)