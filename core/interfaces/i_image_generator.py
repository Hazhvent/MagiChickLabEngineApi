from abc import ABC, abstractmethod
from typing import Any, List, Optional, Tuple

from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.overweight_stress_test_request import OverweightStressTestRequest
from core.dto.single_image_request import SingleImageRequest
from core.dto.style_stress_test_request import StyleStressTestRequest
from core.dto.update_image_request import UpdateImageRequest


class IImageGenerator(ABC):

    @abstractmethod
    async def generate(
        self,
        request: SingleImageRequest,
        model_path: str
    ) -> Tuple[GenerationTaskResponse, Any]:
        pass

    @abstractmethod
    async def update_image(
        self,
        request: UpdateImageRequest,
        model_path: str,
        init_image: Optional[Any] = None
    ) -> Tuple[GenerationTaskResponse, Any]:
        pass

    @abstractmethod
    async def generate_overweight_stress_test(
        self,
        request: OverweightStressTestRequest,
        model_path: str
    ) -> List[Tuple[GenerationTaskResponse, Any]]:
        pass

    @abstractmethod
    async def generate_style_stress_test(
        self,
        request: StyleStressTestRequest,
        model_name: str,
        model_path: str
    ) -> Tuple[GenerationTaskResponse, Any]:
        pass