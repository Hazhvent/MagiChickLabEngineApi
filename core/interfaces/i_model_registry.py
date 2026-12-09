from abc import ABC, abstractmethod
from typing import Union

class IModelRegistry(ABC):
    @abstractmethod
    def get_active_model_path(self, model_name: str) -> Union[str, bool]:
        pass