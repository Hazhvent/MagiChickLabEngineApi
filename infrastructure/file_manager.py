from typing import Any, List, Union

from core.constants.api.paths_constants import PathsConstants
from core.constants.api.settings_constants import SettingsConstants as SC
from core.constants.api.validation_constants import ValidationConstants as VC
from core.interfaces.i_file_manager import IFileManager
from core.utils.helpers import Helpers


class FileManager(IFileManager):

    def __init__(self) -> None:
        targets = [
            PathsConstants.MODELS_PATH,
            PathsConstants.LORAS_PATH,
            PathsConstants.OUTPUT_PATH,
        ]
        for path in targets:
            path.mkdir(parents=True, exist_ok=True)

    # --- Helpers de Validación y Composición de Nombres ---

    def _has_allowed_extension(self, name: str, allowed_extensions: List[str]) -> bool:
        lower_name = name.strip().lower()
        return any(lower_name.endswith(ext.lower()) for ext in allowed_extensions)

    def _normalize_resource_filename(self, resource_name: str) -> str:
        clean_name = resource_name.strip()
        if self._has_allowed_extension(clean_name, VC.ALLOWED_MODEL_EXTENSIONS):
            return clean_name

        return VC.RESOURCE_WITH_EXT_FORMAT.format(
            name=clean_name,
            ext=SC.MODEL_EXTENSION,
        )

    def _strip_resource_extension(self, resource_name: str) -> str:
        clean_name = resource_name.strip()
        lower_name = clean_name.lower()

        for ext in VC.ALLOWED_MODEL_EXTENSIONS:
            lower_ext = ext.lower()
            if lower_name.endswith(lower_ext):
                return clean_name[: -len(ext)]

        return clean_name

    def _ensure_png_filename(self, filename: str) -> str:
        clean_name = filename.strip()
        if self._has_allowed_extension(clean_name, VC.ALLOWED_IMAGE_EXTENSIONS):
            return clean_name

        return VC.OUTPUT_FILENAME_FORMAT.format(stem=clean_name)

    # --- Métodos de Listado (Escaneo de Assets) ---

    def get_available_models(self) -> List[str]:
        return sorted([
            f.name for f in PathsConstants.MODELS_PATH.glob(SC.SEARCH_PATTERN)
        ])

    def get_available_loras(self) -> List[str]:
        return sorted([
            f.name for f in PathsConstants.LORAS_PATH.rglob(SC.SEARCH_PATTERN)
        ])

    # --- Gestión de Recursos Polimórfica ---

    def get_resource_path(self, resource_name: str) -> Union[str, bool]:
        target_name = self._normalize_resource_filename(resource_name)
        search_map = [
            PathsConstants.MODELS_PATH,
            PathsConstants.LORAS_PATH,
        ]

        for base_path in search_map:
            for file_path in base_path.rglob(target_name):
                if file_path.is_file():
                    return str(file_path.resolve())

        return False

    def generate_unique_filename(
        self,
        model_name: str,
        has_overweight: bool,
        is_mature: bool,
        created_at: str,
        overweight_type: str = "",
    ) -> str:
        parts = [self._strip_resource_extension(model_name)]

        if has_overweight:
            parts.append(SC.BODY_FEATURE_1)

        if is_mature:
            parts.append(SC.BODY_FEATURE_2)

        if has_overweight and overweight_type and overweight_type.strip():
            parts.append(self._strip_resource_extension(overweight_type))

        parts.append(created_at.strip())

        filename = SC.FILENAME_SEPARATOR.join(parts)
        return self._ensure_png_filename(filename)

    # --- Operaciones de Sistema y Disco ---

    def get_free_disk_space(self) -> float:
        return Helpers.get_free_space_gb(str(PathsConstants.OUTPUT_PATH))

    def save_generated_image(self, image: Any, filename: str, metadata: Any = None) -> str:
        safe_filename = self._ensure_png_filename(filename)
        output_file = PathsConstants.OUTPUT_PATH / safe_filename

        if metadata:
            from PIL.PngImagePlugin import PngInfo

            info = PngInfo()
            for key, value in metadata.items():
                info.add_text(key, str(value))

            image.save(output_file, SC.DEFAULT_SAVE_FORMAT, pnginfo=info)
        else:
            image.save(output_file, SC.DEFAULT_SAVE_FORMAT)

        return str(output_file.resolve())