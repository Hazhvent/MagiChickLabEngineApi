from typing import Any, Final, Literal, Tuple, TypeVar

# --- Contratos Genéricos de Aplicación ---
TRequest = TypeVar("TRequest")
TResponse = TypeVar("TResponse")


class SettingsConstants:

    # --- Configuración de Identidad ---
    LOGGER_NAME: Final[str] = "MagiChickLabEngine"
    GPU_CORES: Final[str] = "cuda"
    CPU_CORES: Final[str] = "cpu"
    APP_TITLE: Final[str] = f"{LOGGER_NAME} API"
    APP_DESCRIPTION: Final[str] = "Motor de generación de personajes de diferentes estilos"
    APP_VERSION: Final[str] = "1.0.0"
    APP_ENTRYPOINT: Final[str] = "main:app"
    RELOAD_ENABLED: Final[bool] = False  # False por defecto para proteger los 8 GB de VRAM

    # --- Descripciones de Endpoints (Swagger / OpenAPI) ---
    ENDPOINT_DESC_GENERATE_SINGLE: Final[str] = (
        "Genera una imagen individual a partir del prompt, "
        "parámetros del modelo y banderas de configuración."
    )
    ENDPOINT_DESC_UPDATE_IMAGE: Final[str] = (
        "Actualiza una imagen existente a partir del prompt, "
        "parámetros del modelo y banderas de configuración."
    )
    ENDPOINT_DESC_OVERWEIGHT_STRESS_TEST: Final[str] = (
        "Genera un conjunto de imágenes de prueba para ver la evolución "
        "de los diferentes tipos de sobrepeso en un mismo modelo."
    )
    ENDPOINT_DESC_STYLE_STRESS_TEST: Final[str] = (
        "Genera un conjunto de imágenes de prueba para ver el comportamiento "
        "de un mismo prompt en todos los modelos disponibles."
    )
    SWAGGER_DEFAULT_MODELS_EXPAND_DEPTH: Final[int] = -1
    SWAGGER_UI_PARAMS: Final[dict[str, Any]] = {
        "defaultModelsExpandDepth": SWAGGER_DEFAULT_MODELS_EXPAND_DEPTH
    }

    # --- Mensajes y Configuración de Log ---
    APP_START_MSG: Final[str] = f"🖌️  {LOGGER_NAME} en línea 📡!"
    DISK_SPACE_LOG_MSG: Final[str] = "💾 Espacio disponible en disco: %s GBytes"
    LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_MESSAGE_VALUE_TEMPLATE: Final[str] = "%s %s"
    LOG_LEVEL_ERROR: Final[str] = "error"
    LOG_LEVEL_INFO: Final[str] = "info"
    LOG_LEVEL: Final[str] = LOG_LEVEL_INFO
    FILTER_IGNORE: Final[Literal["ignore"]] = "ignore"

    # Librerías a silenciar
    LIB_DIFFUSERS: Final[str] = "diffusers"
    LIB_TRANSFORMERS: Final[str] = "transformers"
    LIB_PEFT: Final[str] = "peft"

    # Variables de Entorno
    ENV_DIFFUSERS_VERBOSITY: Final[str] = "DIFFUSERS_VERBOSITY"
    ENV_TRANSFORMERS_VERBOSITY: Final[str] = "TRANSFORMERS_VERBOSITY"
    ENV_TK_SILENCE: Final[str] = "TK_SILENCE_DEPRECATION"
    ENV_VALUE_TRUE: Final[str] = "1"

    # Tipos de Advertencias (Warnings)
    WARNING_USER: Any = UserWarning
    WARNING_FUTURE: Any = FutureWarning

    # --- Configuración de Red ---
    SERVER_SCHEME: Final[str] = "http"
    SERVER_HOST: Final[str] = "127.0.0.1"
    SERVER_PORT: Final[int] = 8000
    SERVER_BASE_URL_TEMPLATE: Final[str] = "%s://%s:%s"
    SERVER_URL_JOIN_TEMPLATE: Final[str] = "%s%s"
    LEADING_SLASH_PREFIX: Final[str] = "/"
    BANNER_SEPARATOR_REPEAT: Final[int] = 70

    # Endpoints internos requeridos por el core de FastAPI
    DOCS_DEFAULT_PATH: Final[str] = "/docs"
    SWAGGER_URL_LOG_MSG: Final[str] = "📄 Swagger UI disponible en: %s"

    # --- Configuración del Motor de IA (Stable Diffusion 1.5) ---
    SCHEDULER_ALGORITHM: Final[str] = "dpmsolver++"
    SCHEDULER_BETA_SCHEDULE: Final[str] = "scaled_linear"
    SCHEDULER_PREDICTION_TYPE: Final[str] = "epsilon"
    SCHEDULER_STEPS_OFFSET: Final[int] = 1

    # --- Modos del Ciclo de Vida del Pipeline de IA ---
    PIPELINE_TYPE_TXT2IMG: Final[str] = "txt2img"
    PIPELINE_TYPE_IMG2IMG: Final[str] = "img2img"

    # --- Extensiones y Formatos ---
    SEARCH_PATTERN: Final[str] = "*.safetensors"
    MODEL_EXTENSION: Final[str] = ".safetensors"
    DEFAULT_IMG_EXTENSION: Final[str] = ".png"
    FILE_TIMESTAMP_FORMAT: Final[str] = "%Y%m%d%H%M%S"

    # --- Codificación y Formatos Estéticos ---
    DEFAULT_SAVE_FORMAT: Final[str] = "PNG"
    IMAGE_MODE_RGB: Final[str] = "RGB"
    TEXT_ENCODING_UTF8: Final[str] = "utf-8"

    # --- Atributos y Métodos de Imagen (PIL) y Servicios ---
    IMAGE_ATTR_SIZE: Final[str] = "size"
    IMAGE_ATTR_RESIZE: Final[str] = "resize"
    IMAGE_RESAMPLE_LANCZOS: Final[str] = "LANCZOS"
    FILE_MANAGER_METHOD_GET_RESOURCE_PATH: Final[str] = "get_resource_path"

    # --- Campos Opcionales de Dimensiones en Request ---
    FIELD_UPSCALE_WIDTH: Final[str] = "upscale_width"
    FIELD_UPSCALE_HEIGHT: Final[str] = "upscale_height"

    # --- Prefijos para Orientación y Nombres de Archivo ---
    PREFIX_LANDSCAPE: Final[str] = "h"
    PREFIX_PORTRAIT: Final[str] = "v"

    # --- Conversiones y Precisión ---
    BYTES_TO_GB_DIVISOR: Final[int] = 1024**3
    DISK_PRECISION: Final[int] = 2

    # --- Capacidad y Cuotas de Disco ---
    MAX_OUTPUT_FOLDER_SIZE_GB: Final[float] = 10.0
    MIN_DISK_SPACE_REQUIRED_GB: Final[float] = 0.001

    # --- Pydantic Error Mapping ---
    PYDANTIC_LOC_KEY: Final[str] = "loc"
    PYDANTIC_MSG_KEY: Final[str] = "msg"
    LAST_ELEMENT_INDEX: Final[int] = -1

    # --- Protocol Validation ---
    PYDANTIC_BODY_LOCATION: Final[str] = "body"
    PYDANTIC_JSON_DECODE_ERROR: Final[str] = "407"

    # --- Llaves para Diccionarios de Adaptadores (LoRAs) ---
    LORA_NAME_KEY: Final[str] = "name"
    LORA_PATH_KEY: Final[str] = "path"
    LORA_TRIGGER_KEY: Final[str] = "trigger"
    LORA_STRENGTH: Final[str] = "strength"

    # --- Campos de Fuerza Independientes por LoRA ---
    FIELD_NUDE_STRENGTH: Final[str] = "nude_strength"
    FIELD_OVERWEIGHT_STRENGTH: Final[str] = "overweight_strength"
    FIELD_MATURE_STRENGTH: Final[str] = "mature_strength"
    FIELD_FULLBODY_STRENGTH: Final[str] = "fullbody_strength"
    FIELD_HEELS_STRENGTH: Final[str] = "heels_strength"
    FIELD_SIMPLEBG_STRENGTH: Final[str] = "simplebg_strength"
    FIELD_RETRO_STRENGTH: Final[str] = "retro_strength"
    FIELD_HANDS_FIXER_STRENGTH: Final[str] = "hands_fixer_strength"

    LORA_STRENGTH_FIELDS: Final[Tuple[str, ...]] = (
        FIELD_NUDE_STRENGTH,
        FIELD_OVERWEIGHT_STRENGTH,
        FIELD_MATURE_STRENGTH,
        FIELD_FULLBODY_STRENGTH,
        FIELD_HEELS_STRENGTH,
        FIELD_SIMPLEBG_STRENGTH,
        FIELD_RETRO_STRENGTH,
        FIELD_HANDS_FIXER_STRENGTH,
    )

    # --- Métodos del Ciclo de Vida de Difusores (Cleaners) ---
    LORA_METHOD_UNFUSE: Final[str] = "unfuse_lora"
    LORA_METHOD_UNLOAD: Final[str] = "unload_lora_weights"

    # --- Palabras clave predeterminadas ---
    BODY_FEATURE_1: Final[str] = "overweight"
    BODY_FEATURE_2: Final[str] = "mature"
    SIMPLE_BACKGROUND_PROMPT: Final[str] = "white background"

    # --- Serialización y Respuestas ---
    METHOD_TO_DICT: Final[str] = "to_dict"

    # --- Caracteres Especiales ---
    SPACE_BLANK_PLACEHOLDER: Final[str] = ""
    FILENAME_SEPARATOR: Final[str] = "-"
    PROMPT_SEPARATOR: Final[str] = ", "
    RECURSIVE_SEARCH_PATTERN: Final[str] = "**/*"

    # --- Configuración de Upscale y Reescalado ---
    DEFAULT_UPSCALE_WIDTH: Final[int] = 1600
    DEFAULT_UPSCALE_HEIGHT: Final[int] = 896
    DEFAULT_UPSCALE_SIZE: Final[Tuple[int, int]] = (
        DEFAULT_UPSCALE_WIDTH,
        DEFAULT_UPSCALE_HEIGHT,
    )
    RESOLUTION_MULTIPLE_STEP: Final[int] = 64
    DEFAULT_UPSCALE_DENOISING_STRENGTH: Final[float] = 0.35
    UPSCALE_RESAMPLE_FILTER: Final[str] = "lanczos"
    PIPELINE_TYPE_UPSCALE: Final[str] = "upscale"