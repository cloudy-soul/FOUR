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

## 2027-01-02 — A14

Use strict types and reject unexpected fields on all six contracts. The
initial variant representation accepts single sequence alleles (ACGTN).
Keep chromosome spelling intact and allow either supported genome build
while requiring every variant in a profile to match its build.
Rankings permit finite scores outside [0, 1] for unnormalised similarity.

For the local prototype, accept node_a and node_b as requester IDs, one
to 100 HPO terms and up to 50 genes. Encode the four response bands as
integers 0 through 3. Revisit these limits and calibrate thresholds in
Phase G. Requester identifiers alone cannot authenticate callers.

## 2027-01-02 — v2 foundation review

| ID | Choice | Reason and status |
|---|---|---|
| D1 | Default to GRCh38 | Align the variant and annotation coordinates. Select GRCh37 only for a consistent whole run. |
| D2 | Python 3.11 | Reproduce the tested Mac and Linux environments. |
| D3 | PostgreSQL 16 in Compose | Isolate the simulated institutions and persist database state across restarts. |
| D4 | SQLAlchemy 2 and Alembic | Separate connection management from versioned changes. |
| D5 | Strict Pydantic contracts | Reject unexpected fields, conflicting findings and mixed builds before scoring. |
| D6 | FastAPI planned | Reuse the contracts when the HTTP service is introduced. |
| D7 | Make | Run local and CI checks through common targets. |
| D8 | Argon2id via argon2-cffi planned | Use a dedicated password hashing library for the future family module. |
| D9 | Start at k = 5 | Treat this as a configurable hypothesis for v2 E16. No anonymity guarantee follows from this default. |
| D10 | Review threshold deferred | Use the v2 E1 attrition table to choose a label policy before model fitting. |

Keep observed, explicitly excluded and unknown phenotypes distinct.
An omitted exclusion list defaults to empty. Exclusions alone cannot
supply the initial patient evidence. Leave scoring unchanged until the
probabilistic model is evaluated.

Use gene-grouped splits and hold out test genes to measure generalisation
to unseen genes. Compare random splits only as a leakage diagnostic.
Keep synthetic truth in syn_truth, inaccessible to four_pipeline, and
evaluate via four_evaluator. Keep their credentials in separate processes
when deploying. These split and deployment choices are design commitments.

Use v2 experiment numbering for new studies and record development checks
separately. Hypothesis covers Jaccard now. Add IC monotonicity and Resnik
and Lin properties when their implementations exist.
