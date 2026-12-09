import time
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image
import torch

# Interfaces de Infraestructura
from core.constants.api.settings_constants import SettingsConstants as SC
from core.constants.task.generation_parameters import GenerationParameters as GP
from core.constants.task.lora_presets import LoraPresets
from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.overweight_stress_test_request import OverweightStressTestRequest
from core.dto.single_image_request import SingleImageRequest
from core.dto.style_stress_test_request import StyleStressTestRequest
from core.dto.update_image_request import UpdateImageRequest
from core.interfaces.i_engine_builder import IEngineBuilder
from core.interfaces.i_image_generator import IImageGenerator
from core.interfaces.i_recipe_manager import IRecipeManager
from core.utils.helpers import Helpers


class ImageGenerator(IImageGenerator):

    def __init__(self, engine_builder: IEngineBuilder, recipe_manager: IRecipeManager, file_manager: Any):
        """Inyecta los servicios requeridos y configura el seguimiento de memoria de la GPU."""
        self._engine_builder = engine_builder
        self._recipe_manager = recipe_manager
        self._file_manager = file_manager

        self._pipe: Any = None
        self._current_model_path: str = SC.SPACE_BLANK_PLACEHOLDER
        self._current_loras: List[Dict[str, str]] = []
        self._current_pipeline_type: str = SC.SPACE_BLANK_PLACEHOLDER

    async def generate(
        self,
        request: SingleImageRequest,
        model_path: str
    ) -> Tuple[GenerationTaskResponse, Any]:
        """Genera una imagen desde cero resolviendo los LoRAs de manera interna."""
        start_time = time.time()
        self._clear_cuda_cache()

        resolved_loras_config, adapter_names, adapter_weights = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_TXT2IMG)

        if adapter_names:
            self._pipe.set_adapters(adapter_names, adapter_weights=adapter_weights)

        recipe = self._recipe_manager.build_from_single(request)
        generator = torch.Generator(device=str(SC.GPU_CORES)).manual_seed(recipe.seed)

        with torch.inference_mode():
            output = self._pipe(
                prompt=recipe.prompt,
                negative_prompt=recipe.negative_prompt,
                num_inference_steps=recipe.steps,
                guidance_scale=recipe.cfg_scale,
                width=recipe.width,
                height=recipe.height,
                generator=generator
            )

        response_metadata = self._build_response_metadata(
            model_name=request.model_name,
            is_landscape=request.is_landscape,
            has_overweight=request.has_overweight,
            is_mature=request.is_mature,
            overweight_type=request.overweight_type,
            recipe=recipe,
            start_time=start_time,
            active_loras=adapter_names
        )
        return response_metadata, output.images[0]

    async def update_image(
        self,
        request: UpdateImageRequest,
        model_path: str,
        init_image: Optional[Any] = None
    ) -> Tuple[GenerationTaskResponse, Any]:
        """Aplica una transformación Img2Img global sobre la imagen base según el prompt y denoising_strength."""
        start_time = time.time()
        self._clear_cuda_cache()

        source_image = init_image if init_image is not None else self._load_init_image(request.init_image)
        is_landscape = request.is_landscape

        recipe = self._recipe_manager.build_from_update(request)
        target_size = (recipe.width, recipe.height)

        if hasattr(source_image, "size") and hasattr(source_image, "resize") and source_image.size != target_size:
            source_image = source_image.resize(target_size, Image.Resampling.LANCZOS)

        resolved_loras_config, adapter_names, adapter_weights = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_IMG2IMG)

        if adapter_names:
            self._pipe.set_adapters(adapter_names, adapter_weights=adapter_weights)

        generator = torch.Generator(device=str(SC.GPU_CORES)).manual_seed(recipe.seed)

        with torch.inference_mode():
            output = self._pipe(
                image=source_image,
                prompt=recipe.prompt,
                negative_prompt=recipe.negative_prompt,
                strength=request.denoising_strength,
                num_inference_steps=recipe.steps,
                guidance_scale=recipe.cfg_scale,
                generator=generator
            )

        response_metadata = self._build_response_metadata(
            model_name=request.model_name,
            is_landscape=is_landscape,
            has_overweight=request.has_overweight,
            is_mature=request.is_mature,
            overweight_type=request.overweight_type,
            recipe=recipe,
            start_time=start_time,
            active_loras=adapter_names
        )
        return response_metadata, output.images[0]

    async def generate_overweight_stress_test(
        self,
        request: OverweightStressTestRequest,
        model_path: str
    ) -> List[Tuple[GenerationTaskResponse, Any]]:
        """
        Ejecuta secuencialmente una ráfaga de recetas de prueba de estrés con el tipo de sobrepeso activo de base.
        Limpia y monitorea caché de CUDA en cada iteración para blindar los 8 GB de VRAM.
        """
        recipes = self._recipe_manager.build_stress_test_recipes(request)
        all_weight_types: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.WEIGHTTYPE_FILE_NAME][SC.LORA_TRIGGER_KEY]
        results: List[Tuple[GenerationTaskResponse, Any]] = []

        for index, recipe in enumerate(recipes):
            start_time = time.time()
            self._clear_cuda_cache()

            current_weight_type = (
                all_weight_types[index]
                if index < len(all_weight_types)
                else SC.SPACE_BLANK_PLACEHOLDER
            )

            resolved_loras_config, adapter_names, adapter_weights = self._resolve_active_loras_for_overweight_stress(
                request=request,
                include_overweight=True
            )

            self._manage_engine_lifecycle(
                model_path=model_path,
                loras_config=resolved_loras_config,
                pipeline_type=SC.PIPELINE_TYPE_TXT2IMG
            )

            if adapter_names:
                self._pipe.set_adapters(adapter_names, adapter_weights=adapter_weights)

            generator = torch.Generator(device=str(SC.GPU_CORES)).manual_seed(recipe.seed)

            with torch.inference_mode():
                output = self._pipe(
                    prompt=recipe.prompt,
                    negative_prompt=recipe.negative_prompt,
                    num_inference_steps=recipe.steps,
                    guidance_scale=recipe.cfg_scale,
                    width=recipe.width,
                    height=recipe.height,
                    generator=generator
                )

            response_metadata = self._build_response_metadata(
                model_name=request.model_name,
                is_landscape=request.is_landscape,
                has_overweight=True,
                is_mature=request.is_mature,
                overweight_type=current_weight_type,
                recipe=recipe,
                start_time=start_time,
                active_loras=adapter_names
            )

            results.append((response_metadata, output.images[0]))
            self._clear_cuda_cache()

        return results

    async def generate_style_stress_test(
        self,
        request: StyleStressTestRequest,
        model_name: str,
        model_path: str
    ) -> Tuple[GenerationTaskResponse, Any]:
        """Genera una imagen para un modelo base concreto dentro de una prueba de estrés de estilo."""
        start_time = time.time()
        self._clear_cuda_cache()

        resolved_loras_config, adapter_names, adapter_weights = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_TXT2IMG)

        if adapter_names:
            self._pipe.set_adapters(adapter_names, adapter_weights=adapter_weights)

        recipe = self._recipe_manager.build_from_single(request)
        generator = torch.Generator(device=str(SC.GPU_CORES)).manual_seed(recipe.seed)

        with torch.inference_mode():
            output = self._pipe(
                prompt=recipe.prompt,
                negative_prompt=recipe.negative_prompt,
                num_inference_steps=recipe.steps,
                guidance_scale=recipe.cfg_scale,
                width=recipe.width,
                height=recipe.height,
                generator=generator
            )

        response_metadata = self._build_response_metadata(
            model_name=model_name,
            is_landscape=request.is_landscape,
            has_overweight=request.has_overweight,
            is_mature=request.is_mature,
            overweight_type=request.overweight_type,
            recipe=recipe,
            start_time=start_time,
            active_loras=adapter_names
        )
        self._clear_cuda_cache()
        return response_metadata, output.images[0]

    # ==========================================
    # MÉTODOS PRIVADOS INTERNOS
    # ==========================================

    def _clear_cuda_cache(self) -> None:
        self._engine_builder.clear_gpu_memory()

    def _load_init_image(self, image_ref: str) -> Image.Image:
        """Carga y normaliza a RGB la imagen base desde ruta o gestor de archivos."""
        resolved_path = image_ref
        if hasattr(self._file_manager, "get_resource_path"):
            candidate = self._file_manager.get_resource_path(image_ref)
            if not isinstance(candidate, bool) and candidate:
                resolved_path = str(candidate)

        with Image.open(resolved_path) as img:
            return img.convert(SC.IMAGE_MODE_RGB)

    def _resolve_active_loras_for_overweight_stress(
        self,
        request: OverweightStressTestRequest,
        include_overweight: bool = True
    ) -> Tuple[List[Dict[str, str]], List[str], List[float]]:
        """Resuelve los LoRAs del overweight stress test garantizando que el tipo de sobrepeso y handsFixer vayan incluidos por defecto."""
        conditions = [
            (True, LoraPresets.HANDS_FIXER_NAME),
            (request.is_nude, LoraPresets.NUDE_FILE_NAME),
            (include_overweight or request.has_overweight, LoraPresets.WEIGHTTYPE_FILE_NAME),
            (request.is_mature, LoraPresets.MATUREFEMALE_FILE_NAME),
            (request.is_fullbody, LoraPresets.FULLBODY_FILE_NAME),
            (request.is_heels, LoraPresets.HEELS_FILE_NAME),
            (request.is_simplebg, LoraPresets.SIMPLEBG_FILE_NAME),
            (request.is_retro, LoraPresets.RETRO_STYLE_FILE_NAME)
        ]
        return self._process_lora_conditions(conditions)

    def _resolve_active_loras_from_modifiers(self, request: Any) -> Tuple[List[Dict[str, str]], List[str], List[float]]:
        """Mapea los interruptores de estilo a archivos físicos de LoRA con handsFixer activo por defecto."""
        conditions = [
            (True, LoraPresets.HANDS_FIXER_NAME),
            (request.is_nude, LoraPresets.NUDE_FILE_NAME),
            (request.has_overweight, LoraPresets.WEIGHTTYPE_FILE_NAME),
            (request.is_mature, LoraPresets.MATUREFEMALE_FILE_NAME),
            (request.is_fullbody, LoraPresets.FULLBODY_FILE_NAME),
            (request.is_heels, LoraPresets.HEELS_FILE_NAME),
            (request.is_simplebg, LoraPresets.SIMPLEBG_FILE_NAME),
            (request.is_retro, LoraPresets.RETRO_STYLE_FILE_NAME)
        ]
        return self._process_lora_conditions(conditions)

    def _process_lora_conditions(self, conditions: List[Tuple[bool, str]]) -> Tuple[List[Dict[str, str]], List[str], List[float]]:
        """Procesador común que unifica la extracción de rutas físicas y pesos para evitar duplicidad de código."""
        loras_config: List[Dict[str, str]] = []
        adapter_names: List[str] = []
        adapter_weights: List[float] = []

        for is_active, lora_filename in conditions:
            if is_active:
                lora_path = self._file_manager.get_resource_path(lora_filename)
                if not isinstance(lora_path, bool) and lora_path:
                    loras_config.append({
                        SC.LORA_NAME_KEY: str(lora_filename),
                        SC.LORA_PATH_KEY: str(lora_path)
                    })

                    preset_strength = LoraPresets.FIXED_LORAS[lora_filename][SC.LORA_STRENGTH]
                    adapter_names.append(str(lora_filename))
                    adapter_weights.append(preset_strength)

        return loras_config, adapter_names, adapter_weights

    def _manage_engine_lifecycle(self, model_path: str, loras_config: List[Dict[str, str]], pipeline_type: str) -> None:
        """Controla la reconstrucción validando transiciones de modelos y tipos de pipeline sin hardcoding."""
        should_rebuild = (
            self._pipe is None
            or self._current_model_path != model_path
            or self._current_loras != loras_config
            or self._current_pipeline_type != pipeline_type
        )

        if should_rebuild:
            if self._pipe is not None:
                self._engine_builder.release_pipeline(self._pipe)
                self._pipe = None

            if pipeline_type == SC.PIPELINE_TYPE_IMG2IMG:
                self._pipe = self._engine_builder.build_image_to_image(model_path, loras_config)
            else:
                self._pipe = self._engine_builder.build_text_to_image(model_path, loras_config)

            self._current_model_path = model_path
            self._current_loras = loras_config
            self._current_pipeline_type = pipeline_type

    def _build_response_metadata(
        self,
        model_name: str,
        is_landscape: bool,
        has_overweight: bool,
        is_mature: bool,
        overweight_type: str,
        recipe: Any,
        start_time: float,
        active_loras: List[str]
    ) -> GenerationTaskResponse:
        orientation = SC.PREFIX_LANDSCAPE if is_landscape else SC.PREFIX_PORTRAIT
        vram_peak = torch.cuda.max_memory_allocated() if torch.cuda.is_available() else 0

        return GenerationTaskResponse(
            used_model_name=model_name,
            orientation=orientation,
            used_seed=recipe.seed,
            used_steps=recipe.steps,
            used_cfg_scale=recipe.cfg_scale,
            execution_time=round(time.time() - start_time, SC.DISK_PRECISION),
            created_at=Helpers.get_current_timestamp(),
            vram_usage=round(Helpers.bytes_to_gb(vram_peak), SC.DISK_PRECISION),
            image_path=SC.SPACE_BLANK_PLACEHOLDER,
            used_loras=active_loras,
            has_overweight=has_overweight,
            is_mature=is_mature,
            overweight_type=overweight_type
        )