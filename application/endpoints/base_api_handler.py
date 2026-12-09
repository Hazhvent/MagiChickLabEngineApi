from typing import Any, Generic
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder  # <-- El "traductor" oficial
from fastapi import status
from core.constants.api.settings_constants import SettingsConstants, TRequest, TResponse


# Entrada/Salida : TRequest/TResponse
class BaseApiHandler(Generic[TRequest, TResponse]):

    @staticmethod
    async def send_request(use_case: Any, request: TRequest) -> JSONResponse:

        # Ejecución del caso de uso (Generación de imagen en RTX 4060)
        result = await use_case.execute(request)
        to_dict_method = getattr(result, SettingsConstants.METHOD_TO_DICT, None)
        payload = to_dict_method() if callable(to_dict_method) else result

        # jsonable_encoder entra profundamente en el objeto payload,
        # convirtiendo cada estructura en un dict serializable.
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(payload)
        )