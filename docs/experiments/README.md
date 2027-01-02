# Formal experiments

Use the **v2 catalogue** in section 6 of the appended guide for E1–E25.
Earlier step labels and experiment numbers can collide. For example, the
phenotype comparison in D9 maps to v2 E8 and E9. Use IDs such as `v2-E08`
in the tracker. The existing `jaccard-v1` runs are development regressions.

1. Copy the preregistration template to a dated file here, for example
   `YYYY-MM-DD-v2-E08.md`. Replace every prompt. Include the one-line
   claim, experiment ID and executable test for each Tier 2 or 3 item.
2. Commit that file **before** running the experiment. Record amendments
   separately with dates, reasons and whether results had been seen.
3. Freeze data manifests and splits. Tune on development data only.
   Use at least five seeds for cheap methods and plan about twenty for
   stochastic methods. Define the independent sampling unit explicitly.
4. Save aggregate results through ExperimentTracker with the registration
   commit, exact input hashes and split IDs. Link the run IDs in eval-dec.
5. Copy the results template alongside the plan, retaining negative results,
   failures and departures from the plan. Do not edit the original hypotheses.

No formal experiment is registered by these templates.
