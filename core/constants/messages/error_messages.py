from typing import Final


class ErrorMessages:

    # --- LOGS PARA EXCEPCIONES GLOBALES (CONSOLA) ---
    UNHANDLED_EXCEPTION_DANGER: Final[str] = "🚨 ¡Peligro! Excepción no controlada detectada!"
    UNHANDLED_EXCEPTION_TYPE: Final[str] = "🔍 Tipo: {ExceptionType}"
    UNHANDLED_EXCEPTION_MESSAGE: Final[str] = "📝 Mensaje: {Message}"
    UNHANDLED_EXCEPTION_STACKTRACE: Final[str] = "📂 StackTrace:\n{StackTrace}"

    # --- MENSAJES PARA VALIDACIÓN DE DTO Y ENTRADA (CLIENTE) ---
    INVALID_PROMPT: Final[str] = "El prompt debe tener entre {min} y {max} caracteres para ser válido."
    INVALID_INDEX_RANGE: Final[str] = "El índice de {field} debe estar entre {min} y {max}. Recibido: {value}"
    INVALID_LORA_LENGTH: Final[str] = "El nombre del LoRA debe tener entre {min} y {max} caracteres."
    INVALID_MODEL_EXTENSION: Final[str] = "El nombre del modelo debe incluir la extensión '{extension}'."
    INVALID_MODEL_CHARACTERS: Final[str] = "El nombre del modelo contiene caracteres no permitidos."
    INVALID_STEPS_RANGE: Final[str] = "Los pasos (steps) deben estar entre {min} y {max}. Recibido: {value}"
    INVALID_CFG_RANGE: Final[str] = "La escala CFG debe estar entre {min} y {max}. Recibido: {value}"
    INVALID_SEED_RANGE: Final[str] = "La semilla (seed) debe ser mayor o igual a {min}."
    INVALID_LORA_STRENGTH: Final[str] = "La fuerza del LoRA debe estar entre {min} y {max}. Recibido: {value}"
    INVALID_OVERWEIGHT_TYPE: Final[str] = "El tipo de sobrepeso proporcionado no es válido. Opciones permitidas: {options}. Recibido: {value}"
    INVALID_DENOISING_RANGE: Final[str] = "El denoising strength debe estar entre {min} y {max}. Recibido: {value}"
    INVALID_UPSCALE_DIMENSIONS: Final[str] = (
        "Las dimensiones de upscale ({width}x{height}) deben ser múltiplos de {step}."
    )
    REQUIRED_IMAGE_PATH: Final[str] = "La ruta del campo '{field}' es obligatoria y no puede ser nula."
    EMPTY_IMAGE_PATH: Final[str] = "La ruta del campo '{field}' no puede estar vacía ni contener solo espacios en blanco."
    INIT_IMAGE_NOT_FOUND: Final[str] = "La imagen original ('init_image') no existe en la ruta física especificada: {path}"
    MASK_IMAGE_NOT_FOUND: Final[str] = "La máscara de inpainting ('mask_image') no existe en la ruta física especificada: {path}"
    MODEL_NOT_FOUND: Final[str] = "El modelo base especificado no existe o no se encuentra en el almacenamiento: {model_name}"
    MISSING_IMAGE_FILE: Final[str] = "Debe adjuntar un archivo de imagen válido."
    INVALID_IMAGE_FILE: Final[str] = "El archivo subido no es una imagen válida."