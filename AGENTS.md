# FOUR evaluation workflow

After each measurable change, run the relevant evaluation and append the
results to the root file `eval-dec`. Use `make eval CHANGE='brief description'`
for the current regression suite and add checks specific to the changed
behaviour, including qualitative criteria where appropriate. For a new metric,
capture a baseline before changing behaviour when feasible. Record the setup,
results, differences from the last comparable run, limitations and decision.
Keep failed runs and report any evaluation that could not be completed.
Exclude credentials and individual patient records from the log.

After each plan step, append one detailed sentence to `documentation`
describing what changed, where, how it works and how it was verified.
