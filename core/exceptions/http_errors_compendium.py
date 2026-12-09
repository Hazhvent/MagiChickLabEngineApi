from typing import Final, Dict
from dataclasses import dataclass

@dataclass(frozen=True)
class ErrorInfo:
    name: str
    detail: str

class HttpErrorsCompendium:
    MAP: Final[Dict[int, ErrorInfo]] = {
        400: ErrorInfo("Bad Request", "Error de sintaxis en el formato de solicitud."), #✅
        401: ErrorInfo("Unauthorized", "Error de Autenticación."), 
        404: ErrorInfo("Not Found", "El recurso solicitado no existe."), #✅
        405: ErrorInfo("Method Not Allowed", "El método HTTP para este recurso es incorrecto."), #✅
        415: ErrorInfo("Unsupported Media Type", "El formato de la solicitud no es compatible."), #✅
        422: ErrorInfo("Unprocessable Entity", "Error de validación en los parámetros de la imagen."), #✅
        500: ErrorInfo("Internal Server Error", "Error inesperado en el motor de IA."), #✅
        503: ErrorInfo("Service Unavailable", "La GPU está ocupada, intente mas tarde."),
        507: ErrorInfo("Insufficient Storage", "No se cuenta con mas espacio disponible.") #✅
    }