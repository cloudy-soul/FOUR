import json

from rank import rank_disease

with open("fixtures.json", encoding="utf-8") as file:
    diseases = json.load(file)["diseases"]

test_data = {
    "case": {"symptoms": ["S1", "S2", "S4", "S7"]},
    "diseases": diseases,
}

results = rank_disease(test_data)
name, score, shared = results[0]

print("Test symptoms:", test_data["case"]["symptoms"])
print("First test result:", repr(results[0]))

assert name == "Fictional Disease F"
assert score == 1.0

print("Exact-match check passed")
test_data["case"]["symptoms"] = ["S1", "S2", "S4"]
tie_results = rank_disease(test_data)

first_name, first_score, _ = tie_results[0]
second_name, second_score, _ = tie_results[1]

assert {first_name, second_name} == {
    "Fictional Disease A",
    "Fictional Disease F",
}
assert first_score == second_score == 0.75

print("Tie check passed")

test_data["case"]["symptoms"] = ["S99"]
no_results = rank_disease(test_data)

for name, score, _ in no_results:
    assert score == 0.0, f"{name} unexpectedly scored {score}"
print("no result check passed")