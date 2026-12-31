import json
from pathlib import Path

from four.phenotype.rank import rank_disease

catalogue_path = Path(__file__).resolve().parents[1] / "data" / "processed" / "disease_catalogue.json"

with catalogue_path.open(encoding="utf-8") as file:
    diseases = json.load(file)

other_diseases = [
    disease
    for disease in diseases
    if disease["id"] != "ORPHA:58" and len(disease["symptoms"]) >= 3
]

for source_disease in other_diseases[:2]:
    case = {"symptoms": source_disease["symptoms"][:3]}
    source_name = source_disease["name"]

    print(f"\nSynthetic case based on {source_name}")
    print(f"Case findings: {', '.join(case['symptoms'])}")

    # Run 1: include the source disease in the search.
    full_results = rank_disease({"case": case, "diseases": diseases})

    for position, result in enumerate(full_results, start=1):
        name, score, _, shared_count, total_count = result

        if name == source_name:
            print(
                f"Source included — rank {position}, score {score:.3f} "
                f"({shared_count} shared out of {total_count} distinct findings)"
            )
            break

    # Run 2: search with the source disease removed.
    search_catalogue = [
        disease
        for disease in diseases
        if disease["id"] != source_disease["id"]
    ]
    held_out_results = rank_disease({
        "case": case,
        "diseases": search_catalogue,
    })

    if held_out_results and held_out_results[0][1] > 0:
        name, score, shared, shared_count, total_count = held_out_results[0]
        print(
            f"Source excluded — top match {name}, score {score:.3f} "
            f"({shared_count} shared out of {total_count} distinct findings)"
        )
        print(f"Shared findings: {', '.join(shared)}")
    else:
        print("Source excluded — no other disease shares findings.")
