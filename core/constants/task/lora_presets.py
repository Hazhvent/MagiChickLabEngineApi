from typing import Final, Dict, Any, List

from core.constants.api.settings_constants import SettingsConstants


class LoraPresets:

    # --- Nombres de Archivos Físicos (Identificadores de LoRAs) ---

    NUDE_FILE_NAME: Final[str] = "nude"
    WEIGHTTYPE_FILE_NAME: Final[str] = "weighttype"
    MATUREFEMALE_FILE_NAME: Final[str] = "maturefemale"
    HEELS_FILE_NAME: Final[str] = "heels"
    FULLBODY_FILE_NAME: Final[str] = "fullbody"
    SIMPLEBG_FILE_NAME: Final[str] = "simplebg"
    HANDS_FIXER_NAME: Final[str] = "handsfixer"
    RETRO_STYLE_FILE_NAME: Final[str] = "retrostyle"

    # --- Palabras Clave de Activación (Trigger Words) ---

    NUDE_TRIGGER_WORDS: Final[List[str]] = ["totally nude"]
    WEIGHTTYPE_TRIGGER_WORDS: Final[List[str]] = ["curvy", "chubby", "plump", "big belly"]
    MATUREFEMALE_TRIGGER_WORDS: Final[List[str]] = ["mature female", "thick arms", "thick lips, bimbo"]
    HEELS_TRIGGER_WORDS: Final[List[str]] = ["pl3as3rh33ls", "high heels", "clear platform heels"]
    FULLBODY_TRIGGER_WORDS: Final[List[str]] = ["full body"]
    SIMPLEBG_TRIGGER_WORDS: Final[List[str]] = ["simple bacground"]
    HANDS_FIXER_TRIGGER_WORDS: Final[List[str]] = ["hand", "perfect hand", "detailed hand"]
    RETRO_STYLE_TRIGGER_WORDS: Final[List[str]] = ["retro style", "retro artstyle", "1990s \\(style\\)"]

    # --- Pesos e Inferencia (Multiplicadores LoRA) ---

    FIXED_STRENGTH_LOW: Final[float] = 0.1
    FIXED_STRENGTH_HIGH: Final[float] = 1.0

    # --- Catálogo Centralizado de Pesos y Triggers ---

    # Usamos Dict[str, Any] dinámico debido a que las llaves se evalúan en tiempo de ejecución desde SettingsConstants

    FIXED_LORAS: Final[Dict[str, Dict[str, Any]]] = {

        NUDE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: NUDE_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_LOW
        },

        SIMPLEBG_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: SIMPLEBG_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_LOW
        },

        FULLBODY_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: FULLBODY_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_LOW
        },

        MATUREFEMALE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: MATUREFEMALE_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_HIGH
        },

        WEIGHTTYPE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: WEIGHTTYPE_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_HIGH
        },

        HEELS_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: HEELS_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_HIGH
        },

        HANDS_FIXER_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: HANDS_FIXER_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_HIGH
        },

        RETRO_STYLE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: RETRO_STYLE_TRIGGER_WORDS,
            SettingsConstants.LORA_STRENGTH: FIXED_STRENGTH_HIGH
        }

    }