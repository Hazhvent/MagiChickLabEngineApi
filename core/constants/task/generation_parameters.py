from typing import Final

# Ajustes optimizados para la arquitectura NVIDIA Ada Lovelace (RTX 4060 8GB VRAM)
# Configuración específica para modelos de Anime y Comic (SD 1.5).
class GenerationParameters:
    
    # Dimensiones para Portrait (Vertical)
    PORTRAIT_WIDTH: Final[int] = 768
    PORTRAIT_HEIGHT: Final[int] = 1344 

    # Dimensiones para Landscape (Horizontal)
    LANDSCAPE_WIDTH: Final[int] = 1344
    LANDSCAPE_HEIGHT: Final[int] = 768
      
    # Ajustes de generación de imagen
    DEFAULT_CFG_SCALE: Final[float] = 5.0 # nivel de fidelidad moderado para el prompt
    DEFAULT_STEPS: Final[int] = 15  # cantidad base para detalles normales
    DEFAULT_SEED: Final[int] = -1   # -1 = semilla aleatoria  
