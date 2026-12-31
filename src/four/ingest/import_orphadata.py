import json
from pathlib import Path
import xml.etree.ElementTree as ET


PROJECT_DIR = Path(__file__).resolve().parents[3]
XML_PATH = PROJECT_DIR / "data" / "raw" / "en_product4.xml"
OUTPUT_PATH = PROJECT_DIR / "data" / "processed" / "disease_catalogue.json"
DISEASE_LIMIT = 10


def import_diseases(xml_path, limit):
    root = ET.parse(xml_path).getroot()
    catalogue = []

    for disorder in root.iterfind(".//{*}Disorder"):
        orpha_code = disorder.findtext("{*}OrphaCode", default="").strip()
        name = disorder.findtext("{*}Name", default="").strip()

        symptoms = []
        symptom_path = (
            "{*}HpoDisorderAssociationList/"
            "{*}HpoDisorderAssociation/"
            "{*}Hpo/"
            "{*}HpoId"
        )

        for element in disorder.iterfind(symptom_path):
            hpo_id = (element.text or "").strip()
            if hpo_id.startswith("HP:") and hpo_id not in symptoms:
                symptoms.append(hpo_id)

        if not orpha_code or not name or not symptoms:
            continue

        catalogue.append({
            "id": f"ORPHA:{orpha_code}",
            "name": name,
            "symptoms": symptoms,
        })

        if len(catalogue) >= limit:
            break

    return catalogue


def main():
    if not XML_PATH.is_file():
        raise SystemExit(f"XML file not found: {XML_PATH}")

    catalogue = import_diseases(XML_PATH, DISEASE_LIMIT)

    if not catalogue:
        raise SystemExit(
            "No usable disease profiles found. Check that the input "
            "is the Orphadata disease-to-phenotype XML."
        )

    print("First disease profile")
    print(json.dumps(catalogue[0], indent=2, ensure_ascii=False))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(catalogue, file, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(catalogue)} disease profiles to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
