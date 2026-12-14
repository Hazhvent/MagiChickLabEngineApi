from abc import ABC, abstractmethod
from typing import List


class IPromptProcessor(ABC):

    @abstractmethod
    def generate_single_prompt(
        self,
        user_prompt: str,
        is_nude: bool,
        has_overweight: bool,
        selected_weight_type: str,
        is_mature: bool,
        is_fullbody: bool,
        is_heels: bool,
        is_simplebg: bool,
        is_retro: bool = False,
        fix_hands: bool = False,
    ) -> str:
        pass

    @abstractmethod
    def generate_stress_test_prompts(
        self,
        user_prompt: str,
        is_nude: bool,
        has_overweight: bool,
        is_mature: bool,
        is_fullbody: bool,
        is_heels: bool,
        is_simplebg: bool,
        is_retro: bool = False,
        fix_hands: bool = False,
    ) -> List[str]:
        pass