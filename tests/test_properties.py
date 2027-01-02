"""Jaccard properties for nonempty unions, including repeated findings."""
from hypothesis import given, settings
from hypothesis import strategies as st

from four.phenotype.rank import rank_disease

terms = st.lists(st.integers(1, 25).map(lambda n: f"HP:{n:07d}"), min_size=1, max_size=30)


def similarity(left, right):
    rows = rank_disease({"case": {"symptoms": left},
                         "diseases": [{"name": "reference", "symptoms": right}]})
    return rows[0][1]


@settings(derandomize=True, max_examples=100)
@given(terms, terms)
def test_symmetry_and_bounds(left, right):
    value = similarity(left, right)
    assert 0 <= value <= 1
    assert value == similarity(right, left)


@settings(derandomize=True, max_examples=100)
@given(terms)
def test_identity_and_disjointness(items):
    assert similarity(items, items) == 1
    assert similarity(items, ["HP:9999999"]) == 0
    assert similarity([], items) == 0


@settings(derandomize=True, max_examples=100)
@given(terms, terms)
def test_repetition_and_order_leave_score_unchanged(left, right):
    assert similarity(left, right) == similarity(left[::-1] + left, right + right)


@settings(derandomize=True, max_examples=100)
@given(terms, st.lists(terms, min_size=1, max_size=6))
def test_ranking_matches_set_definition(query, profiles):
    diseases = [{"name": str(i), "symptoms": profile} for i, profile in enumerate(profiles)]
    ranked = rank_disease({"case": {"symptoms": query}, "diseases": diseases})
    expected = [(str(i), len(set(query) & set(p)) / len(set(query) | set(p)))
                for i, p in enumerate(profiles)]
    assert [(r[0], r[1]) for r in ranked] == sorted(expected, key=lambda x: -x[1])
