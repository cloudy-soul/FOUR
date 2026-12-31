# Engineering decisions

## 2026-12-31

- Use Python 3.11 for local development and Docker. The local interpreter
  is CPython 3.11.17 installed by uv. System Python remains independent.
- Pin Numba 0.60.0 and llvmlite 0.43.0 for Intel macOS wheels. Without
  constraints the resolver selected llvmlite 0.36.0, which rejects Python 3.11.
- Use the CPU build of XGBoost on Linux to avoid installing GPU dependencies.
- Keep Jaccard ranking as a baseline for later ontology-based comparisons.
  The command-line demo loads fixtures separately from the scoring function.
- Use Karate Club 1.2.2 with Gensim 4.4.0 for the A5 Node2Vec experiment.
  The isolated Python 3.11 trial produced ten eight-dimensional vectors on
  a cycle graph. This checks installation and output shape only. We still
  need to evaluate disease ranking quality on the ontology.
