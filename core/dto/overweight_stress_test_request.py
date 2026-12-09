from pydantic import Field
from core.dto.single_image_request import SingleImageRequest


class OverweightStressTestRequest(SingleImageRequest):
    # En pruebas de estrés, el tipo de sobrepeso viene activado por defecto de base.
    has_overweight: bool = Field(default=True)