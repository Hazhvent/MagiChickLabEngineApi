from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class IEngineBuilder(ABC):

    @abstractmethod
    def build_text_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        pass

    @abstractmethod
    def build_image_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        pass

    @abstractmethod
    def release_pipeline(self, pipe: Any) -> None:
        pass

    @staticmethod
    @abstractmethod
    def clear_gpu_memory() -> None:
        pass