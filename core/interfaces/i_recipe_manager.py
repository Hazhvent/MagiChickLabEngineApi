from abc import ABC, abstractmethod
from typing import List
from core.dto.single_image_request import SingleImageRequest
from core.dto.update_image_request import UpdateImageRequest
from core.dto.generation_recipe import GenerationRecipe


class IRecipeManager(ABC):

    @abstractmethod
    def build_from_single(self, request: SingleImageRequest) -> GenerationRecipe:
        pass

    @abstractmethod
    def build_from_update(self, request: UpdateImageRequest) -> GenerationRecipe:
        pass

    @abstractmethod
    def build_stress_test_recipes(self, request: SingleImageRequest) -> List[GenerationRecipe]:
        pass