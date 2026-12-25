from prompt_engine.strategies.basic_prompt import EnBasicStrategy
from prompt_engine.strategies.native_prompt import NativeBasicStrategy
from prompt_engine.strategies.english_prompt import EnglishPromptStrategy
from prompt_engine.strategies.translate_en_prompt import TranslateEnStrategy
from prompt_engine.strategies.few_shot_prompt import FewShotStrategy
from prompt_engine.strategies.cot_prompt import ChainOfThoughtStrategy
from prompt_engine.strategies.cross_lingual_prompt import CrossLingualStrategy
from prompt_engine.strategies.semantic_alignment import SemanticAlignmentStrategy
from prompt_engine.strategies.dictionary_prompt import DictionaryPromptStrategy
from prompt_engine.strategies.decomposed_prompt import DecomposedPromptStrategy
from prompt_engine.strategies.post_edit_prompt import PostEditPromptStrategy


class ZeroShotWrapperStrategy:
    code = "zero_shot"
    name = "Zero-Shot Task Prompting"

    def render(self, task: str, language: str, text: str, **kwargs) -> str:
        return (
            f"ZERO-SHOT MULTILINGUAL INSTRUCTION\n"
            f"Task: {task} | Language: {language}\n"
            f"Input: {text}\n"
            f"Respond directly without requiring demonstration examples."
        )


STRATEGY_CLASSES = {
    "en_basic": EnBasicStrategy(),
    "native_basic": NativeBasicStrategy(),
    "english_prompt": EnglishPromptStrategy(),
    "translate_en": TranslateEnStrategy(),
    "zero_shot": ZeroShotWrapperStrategy(),
    "few_shot": FewShotStrategy(),
    "cot_prompt": ChainOfThoughtStrategy(),
    "cross_lingual": CrossLingualStrategy(),
    "semantic_alignment": SemanticAlignmentStrategy(),
    "dictionary_prompt": DictionaryPromptStrategy(),
    "decomposed_prompt": DecomposedPromptStrategy(),
    "post_edit_prompt": PostEditPromptStrategy(),
}


def get_strategy(strategy_code: str):
    return STRATEGY_CLASSES.get(strategy_code, STRATEGY_CLASSES["en_basic"])


def list_registered_strategies() -> list[dict]:
    return [{"code": k, "name": v.name} for k, v in STRATEGY_CLASSES.items()]
