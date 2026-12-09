from abc import ABC, abstractmethod
from typing import Any, List, Union


class IFileManager(ABC):

    @abstractmethod
    def __init__(self) -> None:
        pass

    # --- Métodos de Listado (Escaneo de Assets) ---

    @abstractmethod
    def get_available_models(self) -> List[str]:
        pass

    @abstractmethod
    def get_available_loras(self) -> List[str]:
        pass

    # --- Gestión de Rutas y Resolución ---

    @abstractmethod
    def get_resource_path(self, resource_name: str) -> Union[str, bool]:
        pass

    @abstractmethod
    def generate_unique_filename(
        self,
        model_name: str,
        has_overweight: bool,
        is_mature: bool,
        created_at: str,
        overweight_type: str = "",
    ) -> str:
        """Crea un nombre descriptivo ejemplo: "design01-overweight-mature-plump-20260707213551.png"."""
        pass

    # --- Operaciones de Hardware y Persistencia ---

    @abstractmethod
    def get_free_disk_space(self) -> float:
        pass

    @abstractmethod
    def save_generated_image(self, image: Any, filename: str) -> str:
        pass