"""Cheap, dependency-free features extracted from a prompt.

These features are deliberately simple so they run in microseconds. They feed
the rule-based router and will later be the input of a trained difficulty
classifier. English and Turkish keywords are both supported.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

_CODE_FENCE = re.compile(r"```")
_CODE_HINT = re.compile(
    r"\b(def|class|function|import|return|SELECT|INSERT|stack ?trace|traceback|"
    r"exception|compile|refactor|debug|bug|regex|api|sql|python|javascript|typescript|"
    r"rust|java|c\+\+|kod|hata ayıkla|derle)\b",
    re.IGNORECASE,
)
_MATH_HINT = re.compile(
    r"(\d+\s*[\+\-\*/\^=]\s*\d+|\bintegral\b|\bderivative\b|\bprove\b|\bproof\b|"
    r"\btheorem\b|\bequation\b|\bmatrix\b|\bprobability\b|\bispatla\b|\bdenklem\b|"
    r"\btürev\b|\bolasılık\b|\bmatris\b)",
    re.IGNORECASE,
)
_REASONING_HINT = re.compile(
    r"\b(why|explain|analy[sz]e|compare|trade-?offs?|design|architect|plan|strategy|"
    r"evaluate|optimi[sz]e|step by step|reason|neden|açıkla|analiz|karşılaştır|"
    r"tasarla|planla|değerlendir|optimize et|adım adım)\b",
    re.IGNORECASE,
)
_MULTI_STEP = re.compile(r"(^\s*(\d+[\.\)]|[-*•])\s+)", re.MULTILINE)
_SIMPLE_HINT = re.compile(
    r"^\s*(hi|hello|hey|thanks|thank you|merhaba|selam|teşekkürler|what is|what's|"
    r"who is|translate|çevir|nedir|kimdir)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class PromptFeatures:
    char_length: int
    approx_tokens: int
    line_count: int
    question_count: int
    has_code: bool
    has_math: bool
    reasoning_markers: int
    list_items: int
    looks_simple: bool

    def as_dict(self) -> dict:
        return asdict(self)


def extract_features(prompt: str) -> PromptFeatures:
    text = prompt or ""
    return PromptFeatures(
        char_length=len(text),
        approx_tokens=max(1, len(text) // 4) if text else 0,
        line_count=text.count("\n") + 1 if text else 0,
        question_count=text.count("?"),
        has_code=bool(_CODE_FENCE.search(text) or _CODE_HINT.search(text)),
        has_math=bool(_MATH_HINT.search(text)),
        reasoning_markers=len(_REASONING_HINT.findall(text)),
        list_items=len(_MULTI_STEP.findall(text)),
        looks_simple=bool(_SIMPLE_HINT.search(text)) and len(text) < 120,
    )
