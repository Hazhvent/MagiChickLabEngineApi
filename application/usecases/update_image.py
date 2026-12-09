from dataclasses import dataclass
from typing import Any

from core.constants.api.settings_constants import SettingsConstants
from core.constants.messages.error_messages import ErrorMessages as EM
from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.update_image_request import UpdateImageRequest
from core.exceptions.exceptions import (
    InsufficientStorageException,
    NotFoundException,
)
from core.interfaces.i_file_manager import IFileManager
from core.interfaces.i_image_generator import IImageGenerator


@dataclass
class UpdateImageCommand:
    request: UpdateImageRequest
    init_image: Any


class UpdateImageUseCase:

    def __init__(self, generator: IImageGenerator, file_manager: IFileManager):
        self._generator = generator
        self._file_manager = file_manager

    async def execute(self, command: UpdateImageCommand) -> GenerationTaskResponse:
        request = command.request
        init_image = command.init_image

        # 1. Fail-Fast: Validación de cuota de disco antes de encender la GPU
        remaining_space = self._file_manager.get_free_disk_space()
        if remaining_space < SettingsConstants.MIN_DISK_SPACE_REQUIRED_GB:
            raise InsufficientStorageException()

        # 2. Resolución de la ruta del modelo base SD 1.5
        model_path = self._file_manager.get_resource_path(request.model_name)
        if isinstance(model_path, bool) or not model_path:
            error_msg = EM.MODEL_NOT_FOUND.format(model_name=request.model_name)
            raise NotFoundException(message=error_msg)

        # 3. Inferencia Img2Img global sobre la imagen base recibida en memoria
        response, updated_image = await self._generator.update_image(
            request=request,
            model_path=str(model_path),
            init_image=init_image,
        )

        effective_weight_type = (
            request.overweight_type
            if request.has_overweight
            else SettingsConstants.SPACE_BLANK_PLACEHOLDER
        )
        response.overweight_type = effective_weight_type

        # 4. Generación del nombre de archivo descriptivo y limpio para persistencia
        unique_filename = self._file_manager.generate_unique_filename(
            model_name=request.model_name,
            has_overweight=request.has_overweight,
            is_mature=request.is_mature,
            created_at=response.created_at,
            overweight_type=effective_weight_type,
        )

        # 5. Guardado físico de la imagen resultante y actualización del DTO de respuesta
        if updated_image is not None:
            response.image_path = self._file_manager.save_generated_image(
                image=updated_image,
                filename=unique_filename,
            )

        return response