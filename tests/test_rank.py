import json
from pathlib import Path

from four.phenotype.rank import rank_disease

DISEASES = json.loads(
    (Path(__file__).parent / "fixtures" / "fixtures.json").read_text(encoding="utf-8")
)["diseases"]


def rank(symptoms):
    return rank_disease({"case": {"symptoms": symptoms}, "diseases": DISEASES})


def test_exact_match():
    symptoms = ["S1", "S2", "S4", "S7"]
    assert rank(symptoms)[0] == ("Fictional Disease F", 1.0, symptoms, 4, 4)


def test_tie():
    first, second = rank(["S1", "S2", "S4"])[:2]
    assert {first[0], second[0]} == {"Fictional Disease A", "Fictional Disease F"}
    assert first[1] == second[1] == 0.75


def test_no_match():
    results = rank(["S99"])
    assert len(results) == len(DISEASES)
    assert all(row[1] == 0.0 for row in results)
