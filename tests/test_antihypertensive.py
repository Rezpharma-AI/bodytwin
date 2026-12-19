# tests\test_antihypertensive.py
"""Checks the antihypertensive attribution rule, including the Entresto exclusion.

Decision 2026-12-18 (pending clinical sign-off): sacubitril/valsartan is not
counted as an antihypertensive for this cohort.
"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from extract_clinical import is_antihypertensive  # noqa: E402


@pytest.mark.parametrize("display", [
    "Lisinopril 10 MG Oral Tablet",
    "Losartan potassium 50 MG Oral Tablet",
    "Amlodipine 5 MG Oral Tablet",
    "Metoprolol tartrate 25 MG Oral Tablet",
    "Hydrochlorothiazide 25 MG Oral Tablet",
    "Spironolactone 25 MG Oral Tablet",
])
def test_standard_antihypertensives_are_counted(display):
    assert is_antihypertensive(display) is True


@pytest.mark.parametrize("display", [
    "Sacubitril 49 MG / Valsartan 51 MG Oral Tablet",
    "sacubitril / valsartan",
    "ENTRESTO 97 mg",
])
def test_sacubitril_valsartan_is_excluded(display):
    assert is_antihypertensive(display) is False


@pytest.mark.parametrize("display", [
    "Furosemide 40 MG Oral Tablet",
    "Atorvastatin 20 MG Oral Tablet",
    "",
    None,
])
def test_unrelated_or_empty_names_are_not_counted(display):
    assert is_antihypertensive(display) is False


@pytest.mark.parametrize("display", [
    "dorzolamide 20 MG/ML / timolol 5 MG/ML Ophthalmic Solution",
])
def test_ophthalmic_products_are_excluded(display):
    assert is_antihypertensive(display) is False
