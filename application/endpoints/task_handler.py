import io
from typing import Any

from fastapi import APIRouter, File, Form, Request, UploadFile
from PIL import Image

from application.endpoints.base_api_handler import BaseApiHandler
from application.usecases.generate_image import GenerateImageUseCase
from application.usecases.overweight_stress_test import OverweightStressTestUseCase
from application.usecases.style_stress_test import StyleStressTestUseCase
from application.usecases.update_image import UpdateImageCommand, UpdateImageUseCase
from core.constants.api.endpoint_routes import EndpointsRoutes
from core.constants.api.settings_constants import SettingsConstants
from core.constants.messages.error_messages import ErrorMessages as EM
from core.dto.overweight_stress_test_request import OverweightStressTestRequest
from core.dto.single_image_request import SingleImageRequest
from core.dto.style_stress_test_request import StyleStressTestRequest
from core.dto.update_image_request import UpdateImageRequest
from core.exceptions.exceptions import BadRequestException
from infrastructure.file_manager import FileManager

router = APIRouter(
    prefix=EndpointsRoutes.TASKS_GROUP_PREFIX,
    tags=[EndpointsRoutes.TASKS_TAG],
)


class TaskHandler(BaseApiHandler[Any, Any]):

    @router.post(
        EndpointsRoutes.GENERATE_SINGLE,
        description=SettingsConstants.ENDPOINT_DESC_GENERATE_SINGLE,
    )
    @staticmethod
    async def generate_task(request: Request, body: SingleImageRequest):
        # 1. Recuperamos el motor de la GPU activo desde el estado global de FastAPI
        generator_service = request.app.state.image_generator
        file_manager_service = FileManager()

        # 2. Inyectamos dependencias en el Caso de Uso
        use_case = GenerateImageUseCase(generator_service, file_manager_service)

        # 3. Resolvemos la petición delegando al manejador base
        return await TaskHandler.send_request(use_case, body)

    @router.post(
        EndpointsRoutes.UPDATE_IMAGE,
        description=SettingsConstants.ENDPOINT_DESC_UPDATE_IMAGE,
    )
    @staticmethod
    async def update_image_task(
        request: Request,
        image: UploadFile = File(...),
        payload: str = Form(...),
    ):
        body = UpdateImageRequest.model_validate_json(payload)

        if not image.filename:
            raise BadRequestException(message=EM.MISSING_IMAGE_FILE)

        raw_bytes = await image.read()
        with Image.open(io.BytesIO(raw_bytes)) as pil_img:
            init_image = pil_img.convert(SettingsConstants.IMAGE_MODE_RGB)

        generator_service = request.app.state.image_generator
        file_manager_service = FileManager()

        use_case = UpdateImageUseCase(
            generator=generator_service,
            file_manager=file_manager_service,
        )
        command = UpdateImageCommand(request=body, init_image=init_image)

        return await TaskHandler.send_request(use_case, command)

    @router.post(
        EndpointsRoutes.OVERWEIGHT_STRESS_TEST,
        description=SettingsConstants.ENDPOINT_DESC_OVERWEIGHT_STRESS_TEST,
    )
    @staticmethod
    async def overweight_stress_test_task(request: Request, body: OverweightStressTestRequest):
        # 1. Recuperamos los servicios inyectados en el estado de la aplicación
        generator_service = request.app.state.image_generator
        file_manager_service = FileManager()

        # 2. Construcción limpia del caso de uso inyectando la infraestructura
        use_case = OverweightStressTestUseCase(
            generator=generator_service,
            file_manager=file_manager_service,
        )

        # 3. Delegamos el lote completo al send_request para que maneje las excepciones y códigos HTTP de salida
        return await TaskHandler.send_request(use_case, body)

    @router.post(
        EndpointsRoutes.STYLE_STRESS_TEST,
        description=SettingsConstants.ENDPOINT_DESC_STYLE_STRESS_TEST,
    )
    @staticmethod
    async def style_stress_test_task(request: Request, body: StyleStressTestRequest):
        generator_service = request.app.state.image_generator
        file_manager_service = FileManager()

        use_case = StyleStressTestUseCase(
            generator=generator_service,
            file_manager=file_manager_service,
        )

        return await TaskHandler.send_request(use_case, body)