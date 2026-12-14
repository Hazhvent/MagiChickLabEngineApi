from dataclasses import replace
import time
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image
import torch

# Constantes, DTOs e Interfaces
from core.constants.api.settings_constants import SettingsConstants as SC
from core.constants.api.validation_constants import ValidationConstants as VC
from core.constants.task.lora_presets import LoraPresets
from core.dto.generation_task_response import GenerationTaskResponse
from core.dto.overweight_stress_test_request import OverweightStressTestRequest
from core.dto.single_image_request import SingleImageRequest
from core.dto.style_stress_test_request import StyleStressTestRequest
from core.dto.update_image_request import UpdateImageRequest
from core.interfaces.i_engine_builder import IEngineBuilder
from core.interfaces.i_file_manager import IFileManager
from core.interfaces.i_image_generator import IImageGenerator
from core.interfaces.i_recipe_manager import IRecipeManager
from core.utils.helpers import Helpers


class ImageGenerator(IImageGenerator):

    def __init__(
        self,
        engine_builder: IEngineBuilder,
        recipe_manager: IRecipeManager,
        file_manager: IFileManager
    ):
        """Inyecta los servicios requeridos y configura el seguimiento de estado en la GPU."""
        self._engine_builder = engine_builder
        self._recipe_manager = recipe_manager
        self._file_manager = file_manager

        self._pipe: Any = None
        self._current_model_path: str = SC.SPACE_BLANK_PLACEHOLDER
        self._current_loras: List[Dict[str, Any]] = []
        self._current_pipeline_type: str = SC.SPACE_BLANK_PLACEHOLDER

    async def generate(
        self,
        request: SingleImageRequest,
        model_path: str
    ) -> Tuple[GenerationTaskResponse, Any]:
        """Genera una imagen desde cero resolviendo y fusionando los LoRAs en el builder."""
        start_time = time.time()
        self._clear_cuda_cache()

        resolved_loras_config, adapter_names = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_TXT2IMG)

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
        """Adapta el reescalado (1600x896 o 896x1600) según la proporción de entrada y luego aplica Img2Img."""
        start_time = time.time()
        self._clear_cuda_cache()

        source_image = init_image if init_image is not None else self._load_init_image(request.init_image)
        recipe = self._recipe_manager.build_from_update(request)

        upscaled_size = self._resolve_adaptive_upscale_size(source_image)
        upscale_width, upscale_height = upscaled_size

        has_size = hasattr(source_image, SC.IMAGE_ATTR_SIZE)
        has_resize = hasattr(source_image, SC.IMAGE_ATTR_RESIZE)
        resample_filter = getattr(Image.Resampling, SC.IMAGE_RESAMPLE_LANCZOS)
        if has_size and has_resize and source_image.size != upscaled_size:
            source_image = source_image.resize(upscaled_size, resample_filter)

        recipe = replace(recipe, width=upscale_width, height=upscale_height)
        is_landscape = upscale_width >= upscale_height

        resolved_loras_config, adapter_names = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_IMG2IMG)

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
        self._clear_cuda_cache()
        return response_metadata, output.images[0]

    async def generate_overweight_stress_test(
        self,
        request: OverweightStressTestRequest,
        model_path: str
    ) -> List[Tuple[GenerationTaskResponse, Any]]:
        """
        Ejecuta secuencialmente una ráfaga de recetas de prueba de estrés con el tipo de sobrepeso activo de base.
        Resuelve y construye el motor una sola vez antes del bucle y limpia caché de CUDA en cada iteración.
        """
        recipes = self._recipe_manager.build_stress_test_recipes(request)
        all_weight_types: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.WEIGHTTYPE_FILE_NAME][SC.LORA_TRIGGER_KEY]
        results: List[Tuple[GenerationTaskResponse, Any]] = []

        resolved_loras_config, adapter_names = self._resolve_active_loras_for_overweight_stress(
            request=request,
            include_overweight=True
        )
        self._manage_engine_lifecycle(
            model_path=model_path,
            loras_config=resolved_loras_config,
            pipeline_type=SC.PIPELINE_TYPE_TXT2IMG
        )

        for index, recipe in enumerate(recipes):
            start_time = time.time()
            self._clear_cuda_cache()

            current_weight_type = (
                all_weight_types[index]
                if index < len(all_weight_types)
                else SC.SPACE_BLANK_PLACEHOLDER
            )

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

        resolved_loras_config, adapter_names = self._resolve_active_loras_from_modifiers(request)
        self._manage_engine_lifecycle(model_path, resolved_loras_config, pipeline_type=SC.PIPELINE_TYPE_TXT2IMG)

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

    def _resolve_adaptive_upscale_size(self, source_image: Any) -> Tuple[int, int]:
        """Retorna (896, 1600) si source_image es vertical y (1600, 896) si es horizontal."""
        if hasattr(source_image, SC.IMAGE_ATTR_SIZE):
            size = getattr(source_image, SC.IMAGE_ATTR_SIZE)
            if len(size) == 2 and int(size[0]) < int(size[1]):
                return (SC.DEFAULT_UPSCALE_HEIGHT, SC.DEFAULT_UPSCALE_WIDTH)
        return (SC.DEFAULT_UPSCALE_WIDTH, SC.DEFAULT_UPSCALE_HEIGHT)

    def _load_init_image(self, image_ref: str) -> Image.Image:
        """Carga y normaliza a RGB la imagen base desde ruta o gestor de archivos."""
        resolved_path = image_ref
        if hasattr(self._file_manager, SC.FILE_MANAGER_METHOD_GET_RESOURCE_PATH):
            get_resource_path = getattr(self._file_manager, SC.FILE_MANAGER_METHOD_GET_RESOURCE_PATH)
            candidate = get_resource_path(image_ref)
            if not isinstance(candidate, bool) and candidate:
                resolved_path = str(candidate)

        with Image.open(resolved_path) as img:
            return img.convert(SC.IMAGE_MODE_RGB)

    def _resolve_active_loras_for_overweight_stress(
        self,
        request: OverweightStressTestRequest,
        include_overweight: bool = True
    ) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Resuelve los LoRAs del overweight stress test con su fuerza independiente desde el request."""
        conditions = [
            (request.fix_hands, LoraPresets.HANDS_FIXER_NAME, request.hands_fixer_strength),
            (request.is_nude, LoraPresets.NUDE_FILE_NAME, request.nude_strength),
            (include_overweight or request.has_overweight, LoraPresets.WEIGHTTYPE_FILE_NAME, request.overweight_strength),
            (request.is_mature, LoraPresets.MATUREFEMALE_FILE_NAME, request.mature_strength),
            (request.is_fullbody, LoraPresets.FULLBODY_FILE_NAME, request.fullbody_strength),
            (request.is_heels, LoraPresets.HEELS_FILE_NAME, request.heels_strength),
            (request.is_simplebg, LoraPresets.SIMPLEBG_FILE_NAME, request.simplebg_strength),
            (request.is_retro, LoraPresets.RETRO_STYLE_FILE_NAME, request.retro_strength),
        ]
        return self._process_lora_conditions(conditions)

    def _resolve_active_loras_from_modifiers(self, request: Any) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Mapea los interruptores de estilo a archivos físicos de LoRA con su fuerza independiente."""
        conditions = [
            (request.fix_hands, LoraPresets.HANDS_FIXER_NAME, request.hands_fixer_strength),
            (request.is_nude, LoraPresets.NUDE_FILE_NAME, request.nude_strength),
            (request.has_overweight, LoraPresets.WEIGHTTYPE_FILE_NAME, request.overweight_strength),
            (request.is_mature, LoraPresets.MATUREFEMALE_FILE_NAME, request.mature_strength),
            (request.is_fullbody, LoraPresets.FULLBODY_FILE_NAME, request.fullbody_strength),
            (request.is_heels, LoraPresets.HEELS_FILE_NAME, request.heels_strength),
            (request.is_simplebg, LoraPresets.SIMPLEBG_FILE_NAME, request.simplebg_strength),
            (request.is_retro, LoraPresets.RETRO_STYLE_FILE_NAME, request.retro_strength),
        ]
        return self._process_lora_conditions(conditions)

    def _process_lora_conditions(
        self,
        conditions: List[Tuple[bool, str, float]]
    ) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Procesador común que unifica la extracción de rutas físicas y asigna la fuerza propia de cada LoRA."""
        loras_config: List[Dict[str, Any]] = []
        adapter_names: List[str] = []

        for is_active, lora_filename, lora_strength in conditions:
            if is_active:
                lora_path = self._file_manager.get_resource_path(lora_filename)
                if not isinstance(lora_path, bool) and lora_path:
                    loras_config.append({
                        SC.LORA_NAME_KEY: str(lora_filename),
                        SC.LORA_PATH_KEY: str(lora_path),
                        VC.FIELD_LORA_STRENGTH: float(lora_strength)
                    })
                    adapter_names.append(str(lora_filename))

        return loras_config, adapter_names

    def _manage_engine_lifecycle(self, model_path: str, loras_config: List[Dict[str, Any]], pipeline_type: str) -> None:
        """Controla la reconstrucción validando transiciones de modelos, LoRAs (incluyendo pesos) y tipos de pipeline."""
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