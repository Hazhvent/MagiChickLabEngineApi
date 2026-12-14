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

    # --- Modificadores y Fuerzas Independientes por LoRA ---
    is_landscape: bool = Field(default=False)

    is_nude: bool = Field(default=False)
    nude_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    has_overweight: bool = Field(default=False)
    overweight_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    overweight_type: str = Field(default=SC.SPACE_BLANK_PLACEHOLDER)

    is_mature: bool = Field(default=False)
    mature_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    is_fullbody: bool = Field(default=False)
    fullbody_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    is_heels: bool = Field(default=False)
    heels_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    is_simplebg: bool = Field(default=False)
    simplebg_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    is_retro: bool = Field(default=False)
    retro_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

    fix_hands: bool = Field(default=False)
    hands_fixer_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH
    )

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

    @field_validator(*SC.LORA_STRENGTH_FIELDS)
    @classmethod
    def check_lora_strength_range(cls, v: float) -> float:
        if not (VC.MIN_LORA_STRENGTH <= v <= VC.MAX_LORA_STRENGTH):
            raise ValueError(
                EM.INVALID_CFG_RANGE.format(
                    min=VC.MIN_LORA_STRENGTH,
                    max=VC.MAX_LORA_STRENGTH,
                    value=v
                )
            )
        return v

    @field_validator(VC.FIELD_STEPS)
    @classmethod
    def check_steps_range(cls, v: int) -> int:
        if not (VC.MIN_STEPS <= v <= VC.MAX_STEPS):
            raise ValueError(
                EM.INVALID_STEPS_RANGE.format(
                    min=VC.MIN_STEPS,
                    max=VC.MAX_STEPS,
                    value=v
                )
            )
        return v

    @field_validator(VC.FIELD_CFG_SCALE)
    @classmethod
    def check_cfg_range(cls, v: float) -> float:
        if not (VC.MIN_CFG_SCALE <= v <= VC.MAX_CFG_SCALE):
            raise ValueError(
                EM.INVALID_CFG_RANGE.format(
                    min=VC.MIN_CFG_SCALE,
                    max=VC.MAX_CFG_SCALE,
                    value=v
                )
            )
        return v

    @field_validator(VC.FIELD_SEED)
    @classmethod
    def check_seed_range(cls, v: int) -> int:
        if v < VC.MIN_SEED:
            raise ValueError(
                EM.INVALID_SEED_RANGE.format(min=VC.MIN_SEED)
            )
        return v