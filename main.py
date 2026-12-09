import logging
import logging as python_logging
import os
import warnings

import uvicorn
from fastapi import FastAPI

from application.configuration.api_configuration import configure_api
from core.constants.api.settings_constants import SettingsConstants

# =================================================================
# 🤫 BLOQUE DE SILENCIO MAESTRO 
# =================================================================
# Nivel de variables de entorno (SO)
os.environ[SettingsConstants.ENV_DIFFUSERS_VERBOSITY] = SettingsConstants.LOG_LEVEL_ERROR
os.environ[SettingsConstants.ENV_TRANSFORMERS_VERBOSITY] = SettingsConstants.LOG_LEVEL_ERROR
os.environ[SettingsConstants.ENV_TK_SILENCE] = SettingsConstants.ENV_VALUE_TRUE

# Alertas de Python
warnings.filterwarnings(
    SettingsConstants.FILTER_IGNORE,
    category=SettingsConstants.WARNING_USER
)
warnings.filterwarnings(
    SettingsConstants.FILTER_IGNORE,
    category=SettingsConstants.WARNING_FUTURE
)

# Loggers de librerías de IA
python_logging.getLogger(SettingsConstants.LIB_DIFFUSERS).setLevel(python_logging.ERROR)
python_logging.getLogger(SettingsConstants.LIB_TRANSFORMERS).setLevel(python_logging.ERROR)
python_logging.getLogger(SettingsConstants.LIB_PEFT).setLevel(python_logging.ERROR)

# Carga de modelos de Diffusers de forma nativa
from diffusers.utils import logging as diffusers_logging
diffusers_logging.set_verbosity_error()
# =================================================================

# Nivel de logging de la aplicación
logging.basicConfig(
    level=SettingsConstants.LOG_LEVEL.upper(),
    format=SettingsConstants.LOG_FORMAT
)
logger = logging.getLogger(SettingsConstants.LOGGER_NAME)


def create_app() -> FastAPI:
    # Vinculamos la identidad y los paths dinámicos desde las constantes del sistema
    app = FastAPI(
        title=SettingsConstants.APP_TITLE,
        description=SettingsConstants.APP_DESCRIPTION,
        version=SettingsConstants.APP_VERSION,
        docs_url=SettingsConstants.DOCS_DEFAULT_PATH,
        swagger_ui_parameters=SettingsConstants.SWAGGER_UI_PARAMS
        # 🗑️ redoc_url eliminado completamente
    )
    configure_api(app)
    return app


app = create_app()

if __name__ == "__main__":
    # Arranque directo del servidor. 
    # El lifespan inyectado se encargará de renderizar los logs del sistema limpiamente.
    uvicorn.run(
        SettingsConstants.APP_ENTRYPOINT,
        host=SettingsConstants.SERVER_HOST,
        port=SettingsConstants.SERVER_PORT,
        reload=SettingsConstants.RELOAD_ENABLED,
        log_level=SettingsConstants.LOG_LEVEL,
    )