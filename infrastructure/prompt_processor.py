from typing import List, Set

from core.constants.api.settings_constants import SettingsConstants
from core.constants.task.lora_presets import LoraPresets
from core.constants.task.prompt_defaults import PromptDefaults
from core.interfaces.i_prompt_processor import IPromptProcessor


class PromptProcessor(IPromptProcessor):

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
        fix_hands: bool = False
    ) -> str:
        """Pipeline completo según los modificadores activos."""
        return self._build_ordered_prompt(
            user_prompt=user_prompt,
            is_nude=is_nude,
            has_overweight=has_overweight,
            selected_weight_type=selected_weight_type,
            is_mature=is_mature,
            is_fullbody=is_fullbody,
            is_heels=is_heels,
            is_simplebg=is_simplebg,
            is_retro=is_retro,
            fix_hands=fix_hands
        )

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
        fix_hands: bool = False
    ) -> List[str]:
        """Genera variantes de prompt para pruebas de estrés de los LoRAs."""
        stress_prompts: List[str] = []
        all_weight_types: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.WEIGHTTYPE_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]

        for weight_type in all_weight_types:
            prompt_variant: str = self._build_ordered_prompt(
                user_prompt=user_prompt,
                is_nude=is_nude,
                has_overweight=has_overweight,
                selected_weight_type=weight_type,
                is_mature=is_mature,
                is_fullbody=is_fullbody,
                is_heels=is_heels,
                is_simplebg=is_simplebg,
                is_retro=is_retro,
                fix_hands=fix_hands
            )
            stress_prompts.append(prompt_variant)

        return stress_prompts

    def _build_ordered_prompt(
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
        fix_hands: bool = False
    ) -> str:
        """Motor único de orquestación. Garantiza consistencia total en todos los flujos."""

        nude_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.NUDE_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]
        mature_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.MATUREFEMALE_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]
        fullbody_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.FULLBODY_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]
        heels_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.HEELS_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]
        simplebg_prompt: str = SettingsConstants.SIMPLE_BACKGROUND_PROMPT
        hands_fixer_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.HANDS_FIXER_NAME][SettingsConstants.LORA_TRIGGER_KEY]
        retro_style_tws: List[str] = LoraPresets.FIXED_LORAS[LoraPresets.RETRO_STYLE_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]

        reserved_words: Set[str] = {
            SettingsConstants.BODY_FEATURE_1.lower(),
            simplebg_prompt.lower()
        }
        for tw_group in (nude_tws, mature_tws, fullbody_tws, heels_tws, hands_fixer_tws, retro_style_tws):
            for tw in tw_group:
                reserved_words.add(tw.lower())
        for tw in LoraPresets.FIXED_LORAS[LoraPresets.WEIGHTTYPE_FILE_NAME][SettingsConstants.LORA_TRIGGER_KEY]:
            reserved_words.add(tw.lower())

        raw_tokens: List[str] = [t.strip() for t in user_prompt.split(SettingsConstants.PROMPT_SEPARATOR)]
        clean_user_tokens: List[str] = [t for t in raw_tokens if t and t.lower() not in reserved_words]

        prompt_segments: List[str] = []
        if is_nude:
            prompt_segments.extend(nude_tws)
        if has_overweight:
            prompt_segments.append(SettingsConstants.BODY_FEATURE_1)
        if selected_weight_type and selected_weight_type != SettingsConstants.SPACE_BLANK_PLACEHOLDER:
            prompt_segments.append(selected_weight_type)
        if is_mature:
            prompt_segments.extend(mature_tws)
        prompt_segments.extend(clean_user_tokens)
        if is_fullbody:
            prompt_segments.extend(fullbody_tws)
        if is_heels:
            prompt_segments.extend(heels_tws)
        if is_simplebg:
            prompt_segments.append(simplebg_prompt)
        if is_retro:
            prompt_segments.extend(retro_style_tws)
        if fix_hands:
            prompt_segments.extend(hands_fixer_tws)

        full_prompt: str = SettingsConstants.PROMPT_SEPARATOR.join(prompt_segments)
        return self._apply_quality_suffix(full_prompt)

    def _apply_quality_suffix(self, prompt: str) -> str:
        """
        Une el prompt base y el sufijo estético usando una lista filtrada
        para garantizar que el separador sea siempre consistente.
        """
        clean_base = prompt.strip().rstrip(SettingsConstants.PROMPT_SEPARATOR.strip())
        elements = [clean_base, PromptDefaults.QUALITY_SUFFIX.strip()]
        return SettingsConstants.PROMPT_SEPARATOR.join(filter(None, elements))