import gc
from typing import Any, Dict, List, Optional

import torch
from diffusers.pipelines.stable_diffusion.pipeline_stable_diffusion import StableDiffusionPipeline
from diffusers.pipelines.stable_diffusion.pipeline_stable_diffusion_img2img import StableDiffusionImg2ImgPipeline
from diffusers.schedulers.scheduling_dpmsolver_multistep import DPMSolverMultistepScheduler

from core.constants.api.settings_constants import SettingsConstants
from core.constants.api.validation_constants import ValidationConstants
from core.interfaces.i_engine_builder import IEngineBuilder


class EngineBuilder(IEngineBuilder):

    def build_text_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        """Construye el pipeline clásico para generación desde texto (Txt2Img)."""
        return self._build_pipeline(model_path, StableDiffusionPipeline, loras)

    def build_image_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        """
        Img2Img Global.
        Aplica transformaciones o estilos sobre toda la imagen de entrada (controlado por strength en inferencia).
        """
        return self._build_pipeline(model_path, StableDiffusionImg2ImgPipeline, loras)

    def release_pipeline(self, pipe: Any) -> None:
        """Revierte las modificaciones del pipeline actual y libera la GPU de forma segura."""
        if pipe is None:
            return

        for raw_method_name in (
            SettingsConstants.LORA_METHOD_UNFUSE,
            SettingsConstants.LORA_METHOD_UNLOAD,
        ):
            method_name = str(raw_method_name)
            if hasattr(pipe, method_name):
                try:
                    getattr(pipe, method_name)()
                except Exception:
                    pass

        try:
            pipe.to(SettingsConstants.CPU_CORES)
        except Exception:
            pass

        del pipe
        self.clear_gpu_memory()

    @staticmethod
    def clear_gpu_memory() -> None:
        """Libera memoria en RAM y VRAM reduciendo fragmentación y reseteando picos."""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()
            torch.cuda.reset_peak_memory_stats()

    @staticmethod
    def _configure_dpm_karras_scheduler(pipe: Any) -> Any:
        """Configura DPMSolverMultistepScheduler en modo DPM++ Karras para SD 1.5."""
        return DPMSolverMultistepScheduler.from_config(
            pipe.scheduler.config,
            use_karras_sigmas=True,
            algorithm_type=SettingsConstants.SCHEDULER_ALGORITHM,
            beta_schedule=SettingsConstants.SCHEDULER_BETA_SCHEDULE,
            prediction_type=SettingsConstants.SCHEDULER_PREDICTION_TYPE,
            steps_offset=SettingsConstants.SCHEDULER_STEPS_OFFSET,
            lower_order_final=True
        )

    def _build_pipeline(
        self,
        model_path: str,
        pipeline_class: Any,
        loras: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        """Motor privado que unifica, configura y optimiza cualquier pipeline SD 1.5 para la RTX 4060."""
        active_loras = loras or []

        # Limpieza preventiva para asegurar el bloque máximo de VRAM contigua libre
        self.clear_gpu_memory()

        pipe = pipeline_class.from_single_file(
            model_path,                     # Ruta física del archivo .safetensors en el SSD
            torch_dtype=torch.float16,      # Optimización Ada Lovelace (RTX 4060)
            use_safetensors=True,           # Fuerza el uso de tensores seguros
            safety_checker=None,            # Desactiva censuradores de contenido explícito
            feature_extractor=None,         # Evita descargar censuradores
            device_map=None,                # Habilita la carga manual de modelos en el GPU
            local_files_only=True           # Modo offline: usa solo archivos locales
        )

        # Scheduler DPM++ Karras para Txt2Img / Img2Img en SD 1.5
        pipe.scheduler = self._configure_dpm_karras_scheduler(pipe)

        # --- Inyección, Fusión y Descarga de Adaptadores (LoRAs) ---
        if active_loras:
            active_adapters: List[str] = []
            adapter_weights: List[float] = []

            for lora in active_loras:
                adapter_name = str(lora[SettingsConstants.LORA_NAME_KEY])
                strength = float(lora[ValidationConstants.FIELD_LORA_STRENGTH])

                pipe.load_lora_weights(
                    lora[SettingsConstants.LORA_PATH_KEY],
                    adapter_name=adapter_name
                )

                active_adapters.append(adapter_name)
                adapter_weights.append(strength)

            pipe.set_adapters(active_adapters, adapter_weights=adapter_weights)
            pipe.fuse_lora()
            # Descarga los envoltorios PEFT tras fusionar: 0 MB extra de VRAM y pasos más rápidos
            pipe.unload_lora_weights()

        # Reorganiza los tensores al formato nativo de NVIDIA para ganar velocidad (Tensor Cores)
        pipe.unet.to(memory_format=torch.channels_last)
        pipe.vae.to(memory_format=torch.channels_last)

        # Evita picos de VRAM al decodificar resoluciones altas (768x1344) en el VAE
        pipe.enable_vae_slicing()
        pipe.enable_vae_tiling()

        return pipe.to(SettingsConstants.GPU_CORES)