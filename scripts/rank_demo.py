import json
from pathlib import Path

from four.phenotype.rank import rank_disease

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "fixtures.json"

if __name__ == "__main__":
    with FIXTURE.open(encoding="utf-8") as file:
        data = json.load(file)
    ranked_results = rank_disease(data)

    for name, score, shared, C, D in ranked_results[:3]:
        if score > 0:

            print(f"{name}: {score:.3f} | Shared symptoms: {shared}")
            print(f"{C} shared out of {D} total symptoms")

        elif score == 0:
            print("No diseases share symptoms with this case")
