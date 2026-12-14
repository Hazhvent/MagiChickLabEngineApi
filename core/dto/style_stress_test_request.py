from pydantic import BaseModel, Field

from core.constants.api.settings_constants import SettingsConstants as SC
from core.constants.api.validation_constants import ValidationConstants as VC
from core.dto.single_image_request import SingleImageRequest


class StyleStressTestRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=VC.MIN_PROMPT_LENGTH,
        max_length=VC.MAX_PROMPT_LENGTH,
    )
    seed: int = Field(default=VC.MIN_SEED, ge=VC.MIN_SEED)
    steps_quantity: int = Field(default=VC.MIN_STEPS, ge=VC.MIN_STEPS, le=VC.MAX_STEPS)
    cfg_scale: float = Field(default=VC.MIN_CFG_SCALE, ge=VC.MIN_CFG_SCALE, le=VC.MAX_CFG_SCALE)
    is_landscape: bool = Field(default=False)

    is_nude: bool = Field(default=False)
    nude_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    has_overweight: bool = Field(default=False)
    overweight_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    overweight_type: str = Field(default=SC.SPACE_BLANK_PLACEHOLDER)

    is_mature: bool = Field(default=False)
    mature_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    is_fullbody: bool = Field(default=False)
    fullbody_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    is_heels: bool = Field(default=False)
    heels_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    is_simplebg: bool = Field(default=False)
    simplebg_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    is_retro: bool = Field(default=False)
    retro_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    fix_hands: bool = Field(default=False)
    hands_fixer_strength: float = Field(
        default=VC.MIN_LORA_STRENGTH,
        ge=VC.MIN_LORA_STRENGTH,
        le=VC.MAX_LORA_STRENGTH,
    )

    # Reutiliza los validadores de SingleImageRequest
    _validate_prompt = SingleImageRequest.validate_prompt
    _validate_overweight_type = SingleImageRequest.validate_overweight_type
    _check_lora_strength_range = SingleImageRequest.check_lora_strength_range
    _check_steps_range = SingleImageRequest.check_steps_range
    _check_cfg_range = SingleImageRequest.check_cfg_range
    _check_seed_range = SingleImageRequest.check_seed_range