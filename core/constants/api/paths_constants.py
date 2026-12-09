from pathlib import Path
from typing import Final


class PathsConstants:
    # UBICACIÓN ACTUAL: MagiChickLabEngineAPI/core/constants/api/paths_constants.py
    # .parent                       -> es 'api'
    # .parent.parent                -> es 'constants'
    # .parent.parent.parent         -> es 'core'
    # .parent.parent.parent.parent  -> es 'MagiChickLabEngineAPI' (RAÍZ DEL PROYECTO)

    BASE_DIR: Final[Path] = Path(__file__).resolve().parent.parent.parent.parent

    # --- Rutas de Recursos (Assets) ---
    MODELS_PATH: Final[Path] = BASE_DIR / "assets" / "models"
    LORAS_PATH: Final[Path] = BASE_DIR / "assets" / "loras"

    # --- Rutas de Salida ---
    OUTPUT_PATH: Final[Path] = BASE_DIR / "outputs"