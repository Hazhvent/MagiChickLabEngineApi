# infrastructure/model_registry.py
from typing import Union
from core.interfaces.i_model_registry import IModelRegistry
from core.interfaces.i_file_manager import IFileManager

class ModelRegistry(IModelRegistry):
    def __init__(self, file_manager: IFileManager):
        self.file_manager = file_manager

    def get_active_model_path(self, model_name: str) -> Union[str, bool]:
        return self.file_manager.get_resource_path(model_name)