from typing import List

import torch

from core.constants.api.settings_constants import SettingsConstants
from core.constants.task.generation_parameters import GenerationParameters
from core.constants.task.prompt_defaults import PromptDefaults
from core.dto.generation_recipe import GenerationRecipe
from core.dto.single_image_request import SingleImageRequest
from core.dto.update_image_request import UpdateImageRequest
from core.interfaces.i_prompt_processor import IPromptProcessor
from core.interfaces.i_recipe_manager import IRecipeManager


class RecipeManager(IRecipeManager):

    def __init__(self, prompt_processor: IPromptProcessor):
        self._prompt_processor = prompt_processor

    def build_from_single(self, request: SingleImageRequest) -> GenerationRecipe:
        return self._build_single_flow_recipe(request, is_landscape=request.is_landscape)

    def build_from_update(self, request: UpdateImageRequest) -> GenerationRecipe:
        """Construye la receta para upscale (1600x896 por defecto) + Img2Img global."""
        steps, cfg = self._resolve_numeric_parameters(request.steps_quantity, request.cfg_scale)

        full_prompt = self._prompt_processor.generate_single_prompt(
            user_prompt=request.prompt,
            is_nude=request.is_nude,
            has_overweight=request.has_overweight,
            selected_weight_type=(
                request.overweight_type
                if request.has_overweight
                else SettingsConstants.SPACE_BLANK_PLACEHOLDER
            ),
            is_mature=request.is_mature,
            is_fullbody=request.is_fullbody,
            is_heels=request.is_heels,
            is_simplebg=request.is_simplebg,
            is_retro=request.is_retro,
            fix_hands=request.fix_hands
        )

        return GenerationRecipe(
            prompt=full_prompt,
            negative_prompt=self._get_default_negative(),
            seed=self._resolve_seed(request.seed),
            width=SettingsConstants.DEFAULT_UPSCALE_WIDTH,
            height=SettingsConstants.DEFAULT_UPSCALE_HEIGHT,
            steps=steps,
            cfg_scale=cfg
        )

    def build_stress_test_recipes(self, request: SingleImageRequest) -> List[GenerationRecipe]:
        """
        Mapea las N variantes del procesador de prompts a un lote secuencial de recetas
        con semilla e hiperparámetros congelados para aislar el impacto de cada LoRA weighttype.
        En stress test, has_overweight se asume activo por defecto.
        """
        width, height = self._resolve_geometry(request.is_landscape)
        steps, cfg = self._resolve_numeric_parameters(request.steps_quantity, request.cfg_scale)
        fixed_seed = self._resolve_seed(request.seed)
        effective_has_overweight = True

        raw_prompts = self._prompt_processor.generate_stress_test_prompts(
            user_prompt=request.prompt,
            is_nude=request.is_nude,
            has_overweight=effective_has_overweight,
            is_mature=request.is_mature,
            is_fullbody=request.is_fullbody,
            is_heels=request.is_heels,
            is_simplebg=request.is_simplebg,
            is_retro=request.is_retro,
            fix_hands=request.fix_hands
        )

        return [
            GenerationRecipe(
                prompt=prompt_variant,
                negative_prompt=self._get_default_negative(),
                seed=fixed_seed,
                width=width,
                height=height,
                steps=steps,
                cfg_scale=cfg
            )
            for prompt_variant in raw_prompts
        ]

    # --- Pilares Lógicos (Privados) ---

    def _build_single_flow_recipe(
        self,
        request: SingleImageRequest | UpdateImageRequest,
        is_landscape: bool,
    ) -> GenerationRecipe:
        width, height = self._resolve_geometry(is_landscape)
        steps, cfg = self._resolve_numeric_parameters(request.steps_quantity, request.cfg_scale)

        full_prompt = self._prompt_processor.generate_single_prompt(
            user_prompt=request.prompt,
            is_nude=request.is_nude,
            has_overweight=request.has_overweight,
            selected_weight_type=(
                request.overweight_type
                if request.has_overweight
                else SettingsConstants.SPACE_BLANK_PLACEHOLDER
            ),
            is_mature=request.is_mature,
            is_fullbody=request.is_fullbody,
            is_heels=request.is_heels,
            is_simplebg=request.is_simplebg,
            is_retro=request.is_retro,
            fix_hands=request.fix_hands
        )

        return GenerationRecipe(
            prompt=full_prompt,
            negative_prompt=self._get_default_negative(),
            seed=self._resolve_seed(request.seed),
            width=width,
            height=height,
            steps=steps,
            cfg_scale=cfg
        )

    def _resolve_geometry(self, is_landscape: bool) -> tuple[int, int]:
        return (
            (GenerationParameters.LANDSCAPE_WIDTH, GenerationParameters.LANDSCAPE_HEIGHT)
            if is_landscape
            else (GenerationParameters.PORTRAIT_WIDTH, GenerationParameters.PORTRAIT_HEIGHT)
        )

    def _resolve_numeric_parameters(self, steps: int, cfg: float) -> tuple[int, float]:
        return (
            steps if steps > 0 else GenerationParameters.DEFAULT_STEPS,
            cfg if cfg > 0 else GenerationParameters.DEFAULT_CFG_SCALE
        )

    def _resolve_seed(self, seed: int) -> int:
        return seed if seed != -1 else int(torch.randint(0, 2**32, (1,)).item())

    def _get_default_negative(self) -> str:
        return PromptDefaults.NEGATIVE_DEFAULT.strip()