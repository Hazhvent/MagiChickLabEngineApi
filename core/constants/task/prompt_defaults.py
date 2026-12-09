from typing import Final


class PromptDefaults:

    # NEGATIVO: Máxima eficiencia de tokens. Cubre anatomía y textos falsos.
    NEGATIVE_DEFAULT: Final[str] = (
        "(EasyNegative:1.1), (missing limbs:1.5), (extra limbs:1.5), "
        "(bad feet:1.4), (bad hands:1.4), (signature:1.3), (watermark:1.3)"
    )

    # SUFIJO: Prioridad en rostro y belleza estética.
    QUALITY_SUFFIX: Final[str] = (
        "(masterpiece:1.4), (beauty face:1.3), (detailed eyes:1.3)"
    )