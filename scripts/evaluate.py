"""Append a reproducible snapshot of the current ranking baseline."""
import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
from datetime import datetime, timezone

from config.settings import CATALOGUE_PATH, GLOBAL_SEED, PROJECT_ROOT
from four.core.db import build_engine
from four.core.tracker import ExperimentTracker, Metric
from four.phenotype.rank import rank_disease

LOG = PROJECT_ROOT / "eval-dec"
SEEDS = tuple((GLOBAL_SEED + i) % 2**32 for i in range(5))


def benchmark(diseases, seed):
    rng = random.Random(seed)
    universe = set().union(*(d["symptoms"] for d in diseases))
    ranks: dict[str, list[int]] = {"Three findings": [], "One replacement": []}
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


def report(diseases, records):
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
            for statistic, value in (("mean", statistics.mean(values)), ("sd", statistics.pstdev(values))):
                records.append(Metric(name=name, value=value, split=label, tags={"statistic": statistic}))
            metrics.append(f"{name} {statistics.mean(values):.4f} ± {statistics.pstdev(values):.4f}")
        yield f"- {label} — " + ", ".join(metrics)


def recall_chart(records):
    bars = [m for m in records if m.name == "Recall@1" and m.tags["statistic"] == "mean"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="600" height="180">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="sans-serif" fill="#163048" font-size="16">',
           '<text x="20" y="32" font-weight="bold">Jaccard · first-place recovery · five seeds</text>']
    for i, metric in enumerate(bars):
        y = 60 + 50 * i
        svg.append(f'<text x="20" y="{y+18}">{metric.split}</text>'
                   f'<rect x="180" y="{y}" width="{320*metric.value}" height="24" fill="#137974"/>'
                   f'<text x="515" y="{y+18}">{metric.value:.1%}</text>')
    return ("".join(svg) + "</g></svg>").encode()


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
        catalogue = CATALOGUE_PATH.read_bytes()
        hashes = {CATALOGUE_PATH.name: hashlib.sha256(catalogue).hexdigest()}
        for name in ("src/four/phenotype/rank.py", "src/four/core/tracker.py",
                     "scripts/evaluate.py", "requirements.txt"):
            hashes[name] = hashlib.sha256((PROJECT_ROOT / name).read_bytes()).hexdigest()
        lines.extend(f"{name} SHA-256 {digest}" for name, digest in hashes.items())
        records: list[Metric] = []
        lines.extend(report(json.loads(catalogue), records))
        configured = os.getenv("MAIN_DATABASE_URL") or (PROJECT_ROOT / ".env.pipeline").exists()
        if configured and os.getenv("EVAL_OFFLINE") != "1":
            engine = build_engine("main")
            try:
                run_id = ExperimentTracker(engine).record(
                    "jaccard-v1", records, data_versions=hashes,
                    config={"change": change, "seeds": SEEDS, "samples_per_disease": 10,
                            "pytest_exit": tests.returncode},
                    figures={"recall.svg": recall_chart(records)},
                )
                lines.append(f"PostgreSQL run {run_id} — reports/{run_id}/recall.svg")
            finally:
                engine.dispose()
        else:
            lines.append("Offline evaluation. PostgreSQL tracking skipped.")
    except Exception as error:
        lines.append(f"Evaluation incomplete ({type(error).__name__})")
        raise
    finally:
        entry = "\n".join(lines) + "\n"
        with LOG.open("a", encoding="utf-8") as file:
            file.write(entry)
        print(entry)
    return tests.returncode


if __name__ == "__main__":
    raise SystemExit(main())
