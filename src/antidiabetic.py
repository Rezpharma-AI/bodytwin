"""Antidiabetic medication attribution for the Type 2 diabetes pipeline.

Keyword rule on Synthea display names, like the antihypertensive rule. For real
data, replace it with RxNorm ingredient or ATC A10 (blood glucose lowering drugs)
codes and verify against the real formulary.
"""
import re

ANTIDIAB_PATTERN = re.compile(
    r"metformin|gliflozin|gliptin|glipizide|glimepiride|glyburide|glibenclamide|"
    r"pioglitazone|insulin|semaglutide|liraglutide|dulaglutide|exenatide|tirzepatide",
    re.IGNORECASE,
)


def is_antidiabetic(display) -> bool:
    """True if the display name is a glucose-lowering drug."""
    return bool(ANTIDIAB_PATTERN.search(display or ""))
