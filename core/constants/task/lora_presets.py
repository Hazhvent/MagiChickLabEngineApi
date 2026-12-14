from typing import Dict, Final, List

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
    MATUREFEMALE_TRIGGER_WORDS: Final[List[str]] = ["mature female", "thick arms", "thick lips", "bimbo"]
    HEELS_TRIGGER_WORDS: Final[List[str]] = ["th0ngh33ls, nail polish, high heels, thong platform heels"]
    FULLBODY_TRIGGER_WORDS: Final[List[str]] = ["full body, standing"]
    SIMPLEBG_TRIGGER_WORDS: Final[List[str]] = ["simple background"]
    HANDS_FIXER_TRIGGER_WORDS: Final[List[str]] = ["perfect hand", "detailed hand"]
    RETRO_STYLE_TRIGGER_WORDS: Final[List[str]] = ["retro style", "retro artstyle", "1990s (style)"]

    # --- Catálogo Centralizado de Triggers ---

    FIXED_LORAS: Final[Dict[str, Dict[str, List[str]]]] = {

        NUDE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: NUDE_TRIGGER_WORDS,
        },

        SIMPLEBG_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: SIMPLEBG_TRIGGER_WORDS,
        },

        FULLBODY_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: FULLBODY_TRIGGER_WORDS,
        },

        MATUREFEMALE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: MATUREFEMALE_TRIGGER_WORDS,
        },

        WEIGHTTYPE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: WEIGHTTYPE_TRIGGER_WORDS,
        },

        HEELS_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: HEELS_TRIGGER_WORDS,
        },

        HANDS_FIXER_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: HANDS_FIXER_TRIGGER_WORDS,
        },

        RETRO_STYLE_FILE_NAME: {
            SettingsConstants.LORA_TRIGGER_KEY: RETRO_STYLE_TRIGGER_WORDS,
        }

    }