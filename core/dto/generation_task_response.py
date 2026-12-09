from dataclasses import asdict, dataclass
from typing import Any, Dict, List

from core.constants.api.settings_constants import SettingsConstants
from core.constants.api.validation_constants import ValidationConstants as VC


@dataclass
class GenerationTaskResponse:
    used_model_name: str  # Modelo base SD 1.5 utilizado
    orientation: str      # Orientación del render: 'v' o 'h'
    used_seed: int        # Semilla final para reproducibilidad
    used_steps: int       # Pasos de inferencia ejecutados
    used_cfg_scale: float # Escala de guía del prompt (CFG)
    execution_time: float # Tiempo de generación en segundos
    created_at: str       # Fecha y hora de creación
    vram_usage: float     # Pico de VRAM consumido en GB
    image_path: str       # Ruta del archivo final en disco
    used_loras: List[str] # Lista de LoRAs aplicados
    has_overweight: bool = False  # Configuración corporal 1
    is_mature: bool = False       # Configuración corporal 2
    overweight_type: str = ""     # Tipo de sobrepeso seleccionado

    def _has_weight_types(self) -> bool:
        return bool(
            self.has_overweight
            and self.overweight_type
            and self.overweight_type.strip()
            and self.overweight_type != SettingsConstants.SPACE_BLANK_PLACEHOLDER
        )

    def to_dict(self) -> Dict[str, Any]:
        include_weight_types = self._has_weight_types()
        return {
            key: value
            for key, value in asdict(self).items()
            if key != VC.FIELD_OVERWEIGHT_TYPE or include_weight_types
        }