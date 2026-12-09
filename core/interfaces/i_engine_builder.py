from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class IEngineBuilder(ABC):

    @abstractmethod
    def build_text_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, str]]] = None
    ) -> Any:
        pass

    @abstractmethod
    def build_image_to_image(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, str]]] = None
    ) -> Any:
        pass

    @abstractmethod
    def build_image_to_video(
        self,
        model_path: str,
        loras: Optional[List[Dict[str, str]]] = None,
        shift: float = 10.0
    ) -> Any:
        pass

    @abstractmethod
    def release_pipeline(self, pipe: Any) -> None:
        pass

    @staticmethod
    @abstractmethod
    def clear_gpu_memory() -> None:
        pass