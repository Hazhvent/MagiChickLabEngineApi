from typing import Optional, List
from dataclasses import dataclass
from core.exceptions.http_errors_compendium import HttpErrorsCompendium

@dataclass(frozen=True)
class ApiSubError:
    field: str
    message: str

@dataclass(frozen=True)
class ApiError:
    status_code: int
    name: str
    detail: str
    sub_errors: Optional[List[ApiSubError]] = None

class ApiException(Exception):
    def __init__(self, status_code: int, detail: Optional[str] = None, sub_errors: Optional[List[ApiSubError]] = None):
        # Lógica del TryGetValue de C#: Si no existe, asume 500
        error_info = HttpErrorsCompendium.MAP.get(status_code, HttpErrorsCompendium.MAP[500])
        
        # Armado del objeto ErrorResponse 
        self.error_response = ApiError(
            status_code=status_code,
            name=error_info.name,
            detail=detail or error_info.detail,
            sub_errors=sub_errors
        )
        
        # Llamada al constructor base de Exception con el detalle
        super().__init__(self.error_response.detail)