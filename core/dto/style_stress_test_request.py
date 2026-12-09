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
    has_overweight: bool = Field(default=False)
    overweight_type: str = Field(default=SC.SPACE_BLANK_PLACEHOLDER)
    is_mature: bool = Field(default=False)
    is_fullbody: bool = Field(default=False)
    is_heels: bool = Field(default=False)
    is_simplebg: bool = Field(default=False)
    is_retro: bool = Field(default=False)

    # Reutiliza los validadores de prompt y overweight_type de SingleImageRequest
    _validate_prompt = SingleImageRequest.validate_prompt
    _validate_overweight_type = SingleImageRequest.validate_overweight_type