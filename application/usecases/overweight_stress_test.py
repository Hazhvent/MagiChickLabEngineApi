from typing import List

from core.constants.api.settings_constants import SettingsConstants
from core.constants.messages.error_messages import ErrorMessages as EM
from core.constants.task.lora_presets import LoraPresets
from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.overweight_stress_test_request import OverweightStressTestRequest
from core.exceptions.exceptions import (
    InsufficientStorageException,
    NotFoundException,
)
from core.interfaces.i_file_manager import IFileManager
from core.interfaces.i_image_generator import IImageGenerator


class OverweightStressTestUseCase:

    def __init__(self, generator: IImageGenerator, file_manager: IFileManager):
        """Inyecta el generador y el gestor de archivos abstrayendo la infraestructura."""
        self._generator = generator
        self._file_manager = file_manager

    async def execute(self, request: OverweightStressTestRequest) -> List[GenerationTaskResponse]:
        """
        Orquesta la ejecución completa de la ráfaga de pruebas de estrés.
        Delega la captura de excepciones directamente al middleware global de la API.
        """
        # 1. Fail-Fast: Validación de cuota de disco total antes de encender la GPU
        remaining_space = self._file_manager.get_free_disk_space()
        if remaining_space < SettingsConstants.MIN_DISK_SPACE_REQUIRED_GB:
            raise InsufficientStorageException()

        # 2. Resolución de la ruta física del modelo base SD 1.5
        model_path = self._file_manager.get_resource_path(request.model_name)
        if isinstance(model_path, bool) or not model_path:
            error_msg = EM.MODEL_NOT_FOUND.format(model_name=request.model_name)
            raise NotFoundException(message=error_msg)

        # 3. Recuperamos el set exacto de triggers desde tus presets
        weight_type_triggers: List[str] = LoraPresets.FIXED_LORAS[
            LoraPresets.WEIGHTTYPE_FILE_NAME
        ][SettingsConstants.LORA_TRIGGER_KEY]

        final_responses: List[GenerationTaskResponse] = []

        # 4. Orquestación de la ráfaga secuencial sobre la GPU
        for weight_type_trigger in weight_type_triggers:
            # Sincronizamos dinámicamente el trigger en el DTO mutable para esta iteración
            request.overweight_type = weight_type_trigger

            # Inferencia unitaria tradicional (Cualquier error aquí sube directo al middleware)
            response, raw_image = await self._generator.generate(request, str(model_path))

            if raw_image is not None:
                # 5. Generación del nombre de archivo descriptivo
                unique_filename = self._file_manager.generate_unique_filename(
                    model_name=request.model_name,
                    has_overweight=request.has_overweight,
                    is_mature=request.is_mature,
                    created_at=response.created_at,
                    overweight_type=weight_type_trigger,
                )

                # 6. Guardado físico en el SSD Kingston e inyección de la ruta final
                response.image_path = self._file_manager.save_generated_image(
                    image=raw_image,
                    filename=unique_filename,
                )

            final_responses.append(response)

        return final_responses