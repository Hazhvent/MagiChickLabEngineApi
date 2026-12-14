from typing import Final, List

from core.constants.api.settings_constants import SettingsConstants as SC
from core.constants.task.generation_parameters import GenerationParameters
from core.constants.task.lora_presets import LoraPresets


class ValidationConstants:
    # --- NOMBRES DE CAMPOS ---
    FIELD_INIT_IMAGE: Final[str] = "init_image"
    FIELD_MASK_IMAGE: Final[str] = "mask_image"
    FIELD_DENOISING_STRENGTH: Final[str] = "denoising_strength"
    FIELD_PROMPT: Final[str] = "prompt"
    FIELD_MODEL_NAME: Final[str] = "model_name"
    FIELD_OVERWEIGHT_TYPE: Final[str] = "overweight_type"
    FIELD_OVERWEIGHT_TYPE_PRESET_KEY: Final[str] = f"{LoraPresets.WEIGHTTYPE_FILE_NAME}_selected"
    FIELD_OVERWEIGHT_TYPE_OPTIONS: Final[List[str]] = ["curvy", "chubby", "plump", "big belly"]
    FIELD_LORA_NAME: Final[str] = "name"
    FIELD_LORA_STRENGTH: Final[str] = "strength"
    FIELD_REQUEST_LORA_STRENGTH: Final[str] = "lora_strength"
    FIELD_SEED: Final[str] = "seed"
    FIELD_STEPS: Final[str] = "steps_quantity"
    FIELD_CFG_SCALE: Final[str] = "cfg_scale"
    FIELD_IS_LANDSCAPE: Final[str] = "is_landscape"

    # --- EXTENSIONES PERMITIDAS ---
    ALLOWED_MODEL_EXTENSIONS: Final[List[str]] = [SC.MODEL_EXTENSION]
    ALLOWED_IMAGE_EXTENSIONS: Final[List[str]] = [SC.DEFAULT_IMG_EXTENSION]
    SAVE_IMAGE_EXTENSION: Final[str] = SC.DEFAULT_IMG_EXTENSION

    # --- PLANTILLAS DE CADENAS COMPUESTAS ---
    RESOURCE_WITH_EXT_TEMPLATE: Final[str] = f"{{name}}{SC.MODEL_EXTENSION}"
    RESOURCE_WITH_EXT_FORMAT: Final[str] = "{name}{ext}"
    OUTPUT_FILENAME_FORMAT: Final[str] = f"{{stem}}{SC.DEFAULT_IMG_EXTENSION}"

    # --- LÍMITES DE VALIDACIÓN ---
    MIN_PROMPT_LENGTH: Final[int] = 3
    MAX_PROMPT_LENGTH: Final[int] = 500

    # Aplica para nombres de modelos, loras e identificadores de weighttype
    MIN_RESOURCE_NAME_LENGTH: Final[int] = 3
    MAX_RESOURCE_NAME_LENGTH: Final[int] = 50

    # Límites para Img2Img / Reinterpretación global de imagen
    MIN_IMAGE_PATH_LENGTH: Final[int] = 3
    MAX_IMAGE_PATH_LENGTH: Final[int] = 500

    MIN_DENOISING_STRENGTH: Final[float] = 0.0
    MAX_DENOISING_STRENGTH: Final[float] = 1.0
    DEFAULT_DENOISING_STRENGTH: Final[float] = 0.55

    # --- LÍMITES Y VALORES DE FUERZA DE LORA ---
    MIN_LORA_STRENGTH: Final[float] = 0.1
    MAX_LORA_STRENGTH: Final[float] = 1.0

    MIN_STEPS: Final[int] = GenerationParameters.DEFAULT_STEPS
    MAX_STEPS: Final[int] = 40

    MIN_CFG_SCALE: Final[float] = GenerationParameters.DEFAULT_CFG_SCALE
    MAX_CFG_SCALE: Final[float] = 15.0

    MIN_SEED: Final[int] = GenerationParameters.DEFAULT_SEED