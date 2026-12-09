from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

# Importamos los Middlewares y Handlers de Excepciones
from application.endpoints.task_handler import router as task_router
from application.pipeline.behaviors.protocol_handler import custom_protocol_exception_handler
from application.pipeline.behaviors.validation_handler import custom_validation_exception_handler
from application.pipeline.middlewares.global_exception_handler import GlobalExceptionMiddleware

# Importamos las constantes dinámicas del sistema
from core.constants.api.settings_constants import SettingsConstants

# --- Infraestructura y Orquestación (Inyección de Dependencias) ---
from infrastructure.engine_builder import EngineBuilder
from infrastructure.file_manager import FileManager
from infrastructure.image_generator import ImageGenerator
from infrastructure.model_registry import ModelRegistry
from infrastructure.prompt_processor import PromptProcessor
from infrastructure.recipe_manager import RecipeManager


def configure_api(app: FastAPI) -> None:

    # 1. --- Registro de Servicios Críticos (Inyección de Dependencias) ---
    file_manager = FileManager()
    prompt_processor = PromptProcessor()
    engine_builder = EngineBuilder()
    recipe_manager = RecipeManager(prompt_processor=prompt_processor)

    # 2. --- Ciclo de Vida (Lifespan Context) ---
    @asynccontextmanager
    async def lifespan(fastapi_app: FastAPI):
        model_registry = ModelRegistry(file_manager=file_manager)
        image_generator = ImageGenerator(
            engine_builder=engine_builder,
            recipe_manager=recipe_manager,
            file_manager=file_manager
        )

        # Registramos el generador y el registro al estado oficial de FastAPI
        fastapi_app.state.model_registry = model_registry
        fastapi_app.state.image_generator = image_generator

        # Captura dinámica de datos del entorno físico mediante infraestructura
        free_space = file_manager.get_free_disk_space()

        slash_prefix = str(SettingsConstants.LEADING_SLASH_PREFIX)
        base_url = str(SettingsConstants.SERVER_BASE_URL_TEMPLATE) % (
            SettingsConstants.SERVER_SCHEME,
            SettingsConstants.SERVER_HOST,
            SettingsConstants.SERVER_PORT,
        )
        raw_docs_path = str(SettingsConstants.DOCS_DEFAULT_PATH)
        docs_path = (
            raw_docs_path
            if raw_docs_path.startswith(slash_prefix)
            else str(SettingsConstants.SERVER_URL_JOIN_TEMPLATE) % (slash_prefix, raw_docs_path)
        )
        swagger_url = str(SettingsConstants.SERVER_URL_JOIN_TEMPLATE) % (base_url, docs_path)

        separator = str(SettingsConstants.FILENAME_SEPARATOR) * SettingsConstants.BANNER_SEPARATOR_REPEAT
        blank = str(SettingsConstants.SPACE_BLANK_PLACEHOLDER)
        log_template = str(SettingsConstants.LOG_MESSAGE_VALUE_TEMPLATE)
        start_msg = str(SettingsConstants.APP_START_MSG)
        disk_msg = str(SettingsConstants.DISK_SPACE_LOG_MSG) % free_space
        swagger_msg = str(SettingsConstants.SWAGGER_URL_LOG_MSG) % swagger_url

        # Inyección dinámica del banner sin hardcoding en consola
        print(blank)
        print(separator)
        print(log_template % (blank, start_msg))
        print(log_template % (blank, disk_msg))
        print(log_template % (blank, swagger_msg))
        print(separator)
        print(blank)

        yield  # La aplicación se mantiene en ejecución y escuchando peticiones

    # Vinculamos el manejador de ciclo de vida al enrutador principal de FastAPI
    app.router.lifespan_context = lifespan

    # 3. --- Middlewares y Behaviors ---
    app.add_middleware(GlobalExceptionMiddleware)
    app.add_exception_handler(StarletteHTTPException, custom_protocol_exception_handler)
    app.add_exception_handler(RequestValidationError, custom_validation_exception_handler)

    # 4. --- REGISTRO DE ENDPOINTS ---
    app.include_router(task_router)