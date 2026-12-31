def rank_disease(data):
    """Rank by Jaccard similarity, retaining input order for ties."""
    symptoms = data["case"]["symptoms"]
    case = set(symptoms)
    results = []
    for disease in data["diseases"]:
        profile = set(disease["symptoms"])
        total = len(case | profile)
        if not total:
            continue
        shared = [term for term in symptoms if term in profile]
        count = len(case & profile)
        results.append((disease["name"], count / total, shared, count, total))

    return sorted(results, key=lambda result: result[1], reverse=True)
