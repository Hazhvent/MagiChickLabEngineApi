import shutil
from pathlib import Path
from core.constants.api.settings_constants import SettingsConstants as SC

class Helpers:
    @staticmethod
    def get_current_timestamp() -> str:
        from datetime import datetime
        return datetime.now().strftime(SC.FILE_TIMESTAMP_FORMAT)

    @staticmethod
    def bytes_to_gb(bytes_value: float) -> float:
        return round(
            bytes_value / SC.BYTES_TO_GB_DIVISOR, 
            SC.DISK_PRECISION
        )

    @staticmethod
    def get_free_space_gb(path: str) -> float:
        output_path = Path(path)
        
        # 1. Escaneo recursivo: Suma el tamaño de todos los archivos existentes en la carpeta de salida.
        occupied_bytes = sum(
            f.stat().st_size 
            for f in output_path.glob(SC.RECURSIVE_SEARCH_PATTERN) 
            if f.is_file()
        )
        
        # 2. Definición de Cuota: Convierte el límite de 10GB/50GB a bytes para operar con precisión.
        max_quota_bytes = SC.MAX_OUTPUT_FOLDER_SIZE_GB * SC.BYTES_TO_GB_DIVISOR
        
        # 3. Cálculo de margen: Resta lo ocupado del límite máximo permitido.
        remaining_quota_bytes = max_quota_bytes - occupied_bytes
        
        # 4. Validación de Hardware: Obtiene el espacio libre real que reporta el sistema operativo.
        _, _, physical_free_bytes = shutil.disk_usage(output_path.anchor)
        
        # 5. Seguridad: Selecciona el valor más restrictivo.
        available_bytes = max(0.0, min(remaining_quota_bytes, physical_free_bytes))
        
        return Helpers.bytes_to_gb(available_bytes)
