from pydantic import BaseModel, Field, field_validator
from core.constants.api.validation_constants import ValidationConstants as VC
from core.constants.messages.error_messages import ErrorMessages as EM
from core.constants.api.settings_constants import SettingsConstants as SC


class UpdateImageRequest(BaseModel):

    # --- Prompt y Modelo ---
    prompt: str = Field(
        ...,
        min_length=VC.MIN_PROMPT_LENGTH,
        max_length=VC.MAX_PROMPT_LENGTH
    )

    model_name: str = Field(
        ...,
        min_length=VC.MIN_RESOURCE_NAME_LENGTH,
        max_length=VC.MAX_RESOURCE_NAME_LENGTH
    )

    # --- Control de Alteración Global (Img2Img) ---
    denoising_strength: float = Field(
        default=VC.DEFAULT_DENOISING_STRENGTH,
        ge=VC.MIN_DENOISING_STRENGTH,
        le=VC.MAX_DENOISING_STRENGTH
    )

    # --- Parámetros Técnicos ---
    seed: int = Field(
        default=VC.MIN_SEED,
        ge=VC.MIN_SEED
    )

    steps_quantity: int = Field(
        default=VC.MIN_STEPS,
        ge=VC.MIN_STEPS,
        le=VC.MAX_STEPS
    )

    cfg_scale: float = Field(
        default=VC.MIN_CFG_SCALE,
        ge=VC.MIN_CFG_SCALE,
        le=VC.MAX_CFG_SCALE
    )

    # --- Modificadores Booleanos (Estilo) ---
    is_landscape: bool = Field(default=False)
    is_nude: bool = Field(default=False)
    has_overweight: bool = Field(default=False)
    overweight_type: str = Field(default=SC.SPACE_BLANK_PLACEHOLDER)
    is_mature: bool = Field(default=False)
    is_fullbody: bool = Field(default=False)
    is_heels: bool = Field(default=False)
    is_simplebg: bool = Field(default=False)
    is_retro: bool = Field(default=False)

    # --- Validadores ---

    @field_validator(VC.FIELD_PROMPT)
    @classmethod
    def validate_prompt(cls, v: str) -> str:
        clean_value = v.strip()
        if not (VC.MIN_PROMPT_LENGTH <= len(clean_value) <= VC.MAX_PROMPT_LENGTH):
            raise ValueError(
                EM.INVALID_PROMPT.format(
                    min=VC.MIN_PROMPT_LENGTH,
                    max=VC.MAX_PROMPT_LENGTH
                )
            )
        return clean_value

    @field_validator(VC.FIELD_MODEL_NAME)
    @classmethod
    def validate_model_name(cls, v: str) -> str:
        clean_value = v.strip()
        if not (VC.MIN_RESOURCE_NAME_LENGTH <= len(clean_value) <= VC.MAX_RESOURCE_NAME_LENGTH):
            raise ValueError(
                EM.INVALID_LORA_LENGTH.format(
                    min=VC.MIN_RESOURCE_NAME_LENGTH,
                    max=VC.MAX_RESOURCE_NAME_LENGTH
                )
            )
        return clean_value

    @field_validator(VC.FIELD_OVERWEIGHT_TYPE)
    @classmethod
    def validate_overweight_type(cls, v: str) -> str:
        if not v:
            return v

        clean_value = v.strip().lower()
        if clean_value not in VC.FIELD_OVERWEIGHT_TYPE_OPTIONS:
            raise ValueError(
                EM.INVALID_OVERWEIGHT_TYPE.format(
                    options=SC.PROMPT_SEPARATOR.join(VC.FIELD_OVERWEIGHT_TYPE_OPTIONS),
                    value=v
                )
            )
        return clean_value