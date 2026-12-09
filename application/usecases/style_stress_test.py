from typing import List

from core.constants.api.settings_constants import SettingsConstants
from core.constants.messages.error_messages import ErrorMessages as EM
from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.style_stress_test_request import StyleStressTestRequest
from core.exceptions.exceptions import (
    InsufficientStorageException,
    NotFoundException,
)
from core.interfaces.i_file_manager import IFileManager
from core.interfaces.i_image_generator import IImageGenerator


class StyleStressTestUseCase:

    def __init__(self, generator: IImageGenerator, file_manager: IFileManager):
        """Inyecta el generador y el gestor de archivos abstrayendo la infraestructura."""
        self._generator = generator
        self._file_manager = file_manager

    async def execute(self, request: StyleStressTestRequest) -> List[GenerationTaskResponse]:
        """
        Orquesta la ejecución de pruebas de estrés de estilo recorriendo todos los modelos
        base disponibles con los mismos parámetros de entrada.
        Delega la captura de excepciones directamente al middleware global de la API.
        """
        # 1. Fail-Fast: Validación de cuota de disco total antes de encender la GPU
        remaining_space = self._file_manager.get_free_disk_space()
        if remaining_space < SettingsConstants.MIN_DISK_SPACE_REQUIRED_GB:
            raise InsufficientStorageException()

        # 2. Obtención de todos los modelos base registrados en el directorio de modelos
        available_models: List[str] = self._file_manager.get_available_models()
        if not available_models:
            error_msg = EM.MODEL_NOT_FOUND.format(model_name=SettingsConstants.SPACE_BLANK_PLACEHOLDER)
            raise NotFoundException(message=error_msg)

        final_responses: List[GenerationTaskResponse] = []

        # 3. Orquestación secuencial sobre la GPU recorriendo cada modelo disponible
        for model_name in available_models:
            model_path = self._file_manager.get_resource_path(model_name)
            if isinstance(model_path, bool) or not model_path:
                error_msg = EM.MODEL_NOT_FOUND.format(model_name=model_name)
                raise NotFoundException(message=error_msg)

            response, raw_image = await self._generator.generate_style_stress_test(
                request=request,
                model_name=model_name,
                model_path=str(model_path),
            )

            if raw_image is not None:
                # 4. Generación del nombre de archivo descriptivo
                unique_filename = self._file_manager.generate_unique_filename(
                    model_name=model_name,
                    has_overweight=request.has_overweight,
                    is_mature=request.is_mature,
                    created_at=response.created_at,
                    overweight_type=request.overweight_type,
                )

                # 5. Guardado físico e inyección de la ruta final
                response.image_path = self._file_manager.save_generated_image(
                    image=raw_image,
                    filename=unique_filename,
                )

            final_responses.append(response)

        return final_responses