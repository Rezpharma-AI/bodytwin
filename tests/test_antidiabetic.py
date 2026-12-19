# tests\test_antidiabetic.py
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from antidiabetic import is_antidiabetic  # noqa: E402


@pytest.mark.parametrize("display", [
    "Metformin Hydrochloride 500 MG Oral Tablet",
    "Empagliflozin 10 MG Oral Tablet",
    "Sitagliptin 100 MG Oral Tablet",
    "Insulin glargine 100 UNT/ML Injectable Solution",
    "Pioglitazone 30 MG Oral Tablet",
])
def test_glucose_lowering_drugs_are_counted(display):
    assert is_antidiabetic(display) is True


@pytest.mark.parametrize("display", [
    "Lisinopril 10 MG Oral Tablet",
    "Atorvastatin 20 MG Oral Tablet",
    "",
    None,
])
def test_other_drugs_are_not_counted(display):
    assert is_antidiabetic(display) is False
