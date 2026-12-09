from dataclasses import dataclass

@dataclass(frozen=True)
class GenerationRecipe:  
    prompt: str             # Prompt final (Usuario + Quality Suffix)
    negative_prompt: str    # Prompt negativo (Negative Default)
    seed: int               # Semilla final procesada
    width: int              # Ancho resuelto según orientación
    height: int             # Alto resuelto según orientación
    steps: int              # Pasos de inferencia validados
    cfg_scale: float        # Escala de fidelidad validada