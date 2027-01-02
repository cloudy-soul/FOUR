"""Append a reproducible snapshot of the current ranking baseline."""
import hashlib
import json
import random
import statistics
import subprocess
import sys
from datetime import datetime, timezone

from config.settings import CATALOGUE_PATH, GLOBAL_SEED, PROJECT_ROOT
from four.phenotype.rank import rank_disease

LOG = PROJECT_ROOT / "eval-dec"
SEEDS = tuple((GLOBAL_SEED + i) % 2**32 for i in range(5))


def benchmark(diseases, seed):
    rng = random.Random(seed)
    universe = set().union(*(d["symptoms"] for d in diseases))
    ranks = {"Three findings": [], "One replacement": []}
    for disease in diseases:
        terms = sorted(set(disease["symptoms"]))
        outside = sorted(universe.difference(terms))
        for _ in range(10):
            case = rng.sample(terms, 3)
            noisy = case[:2] + [rng.choice(outside)]
            for label, symptoms in zip(ranks, (case, noisy)):
                results = rank_disease({"case": {"symptoms": symptoms}, "diseases": diseases})
                ranks[label].append([row[0] for row in results].index(disease["name"]) + 1)
    return ranks


def report():
    diseases = json.loads(CATALOGUE_PATH.read_bytes())
    if not diseases or len({d["name"] for d in diseases}) != len(diseases):
        raise ValueError("This name-based benchmark requires unique disease names")
    runs = [benchmark(diseases, seed) for seed in SEEDS]
    yield f"Jaccard v1, {len(diseases)} diseases, seeds {SEEDS}, {len(diseases)*10*len(SEEDS)} cases per condition."
    for label in runs[0]:
        metrics = []
        for k in (1, 5, 10, None):
            values = [statistics.mean(1/r if k is None else int(r <= k) for r in run[label])
                      for run in runs]
            name = "MRR" if k is None else f"Recall@{k}"
            metrics.append(f"{name} {statistics.mean(values):.4f} ± {statistics.pstdev(values):.4f}")
        yield f"- {label} — " + ", ".join(metrics)


def main():
    change = " ".join(sys.argv[1:]).strip()
    if not change:
        raise SystemExit("Supply a change description with make eval CHANGE='...'")
    lines = [f"\n## {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC} — {change}"]
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=PROJECT_ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(tests.stdout)
    lines.append(f"Pytest exit {tests.returncode} — " + (tests.stdout.strip().splitlines() or ["no output"])[-1])
    try:
        for path in (CATALOGUE_PATH, PROJECT_ROOT / "src/four/phenotype/rank.py",
                     PROJECT_ROOT / "scripts/evaluate.py", PROJECT_ROOT / "requirements.txt"):
            lines.append(f"{path.name} SHA-256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
        lines.extend(report())
    except Exception as error:
        lines.append(f"Benchmark incomplete ({type(error).__name__})")
        raise
    finally:
        entry = "\n".join(lines) + "\n"
        with LOG.open("a", encoding="utf-8") as file:
            file.write(entry)
        print(entry)
    return tests.returncode


if __name__ == "__main__":
    raise SystemExit(main())
