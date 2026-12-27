# Reproduction notes

## Inputs and conventions

All examples are synthetic. Rows of the coupling matrix are targets. Columns are sources. The diagonal is zero. Row losses include seed edges even when their amplitudes are zero. The initial resting displacements and slow variables are zero. All contact times are in slow units.

| Section | Input | Output |
|---|---|---|
| 8.1 | Single recipient, constant drive, four time-scale ratios | [Threshold brackets and crossing times](results/replay/results.txt) |
| 8.2 | Six recipients, two sources | [Strong drives and dual bounds](results/replay/results.txt), [synergy](results/replay/stress.txt) |
| 8.3 | NumPy default_rng(20261129), 160 recipients, two seeds | [Five scales](results/summary.csv), [adaptive plot](results/replay/adaptive.pdf) |
| 8.4 | One default_rng(70319) stream for 36 networks of 12 recipients | [All trials](results/runs/) |

The original scripts print zero-based indices. Per-case JSON uses one-based recipient labels as in the manuscript. A missing timing entry means no detected contact by the horizon. Each JSON file records epsilon, seed amplitudes, the RNG seed and trial or scale. A trial number selects a position in a shared random stream. For the large graph, there are 523 recipient edges and seven source edges. Each scale multiplies both seed amplitudes by the same factor relative to 1.6.

## Reading the checks

1. The supplied scalar routine uses Radau with relative tolerance 1e-9, absolute tolerance 1e-11, maximum step 0.04 and horizon 6. Nineteen bisections bracket the observed crossing boundary. The log records both endpoints. At epsilon 0.002 the midpoint rounds to 0.978525 as printed in the revision (the earlier draft gave 0.978524). The bracket is 0.978524399–0.978524780. Use the bracket when comparing rounded values.
2. The network solver uses BDF with a sparse analytic Jacobian, relative tolerance 2e-8, absolute tolerance 2e-10 and maximum step 0.15. At first contact the solver removes the contacting recipients, switches their output to a plateau and preserves the other states. Each surface is integrated separately for up to 20 slow units.
3. Static closure iterates the clipped inverse from zero and adds all strictly violated saturated coordinates in parallel. The replay uses a residual cutoff of 1e-8. The second implementation uses 1e-10, 46 bisections and a fixed-point tolerance of 2e-13. It groups contacts within 1e-10 of the smallest guard gap. The supplied implementation uses a 2e-8 guard tolerance. The second implementation shares SciPy and the model assumptions with the original.
4. Each run checks equality at the adaptive guard, both fold inclusions and the post-fold lower inclusion on recipient sets. The summary width counts adaptive upper recipients outside the fold lower set. The fixed column counts the closure at x = −1.4. Blank CSV cells mark missing contacts or inapplicable fixed-guard runs.
5. The runner compares numeric fields in the supplied logs with absolute tolerance 1e-6 and relative tolerance 1e-7, skipping wall times and solver evaluation counts. It checks the five large-network count rows against the second implementation. Original random-network logs contain aggregates only. Per-trial records come from the second implementation.

## Scope

The November manuscript reported an incomplete post-fold run. Its accompanying [historical log](original/stress.txt) ends at 1.00×. The [new log](results/replay/stress.txt) adds 1.25× and 1.50×. The adaptive comparison had already been completed separately in the [original console output](original/adaptive_console.txt).

Results are floating-point checks. No interval validation, proof verification, clinical testing or additional uncertain-coupling experiments are implied. Near-zero residuals and grazing contacts require special care. See Section 8.5 for sign certification. A finite observation horizon cannot establish permanent non-contact on its own.

## Solver sensitivity

The [review script](review_checks.py) runs the five-node coalition comparison and 15 additional post-fold integrations. Reproduce with `OPENBLAS_NUM_THREADS=1 python review_checks.py` in the pinned environment. The script writes `generated/sensitivity.jsonl`. The [saved records](results/sensitivity.jsonl) contain one-based event times and differences from the BDF baseline. Absolute tolerance is relative tolerance divided by 100. All runs use the same sparse Jacobian, guard detection and 20-unit horizon as the second implementation.

At 1.25×, Radau with relative tolerance 2e-10 and maximum step 0.05 found the same 13 recipients as BDF. The largest absolute difference in their contact times was 1.24e-7 slow units.

### Post-fold runs at 1.50×

| Relative tolerance | Maximum step | BDF count | BDF last time | Radau count | Radau last time |
|---:|---:|---:|---:|---:|---:|
| 2e-08 | 0.05 | 17 | 5.984595 | 15 | 0.406495 |
| 2e-09 | 0.05 | 17 | 7.357837 | 15 | 0.406495 |
| 2e-10 | 0.05 | 17 | 8.734504 | 17 | 9.034110 |
| 2e-11 | 0.05 | 17 | 9.105876 | 17 | 8.986391 |
| 2e-12 | 0.025 | 17 | 9.034243 | 17 | 8.986611 |
| 2e-08 | 0.001 | 17 | 8.958947 | 17 | 8.986624 |
| 2e-13 | 0.005 | 17 | 8.986083 | 17 | 8.986626 |

The two 15-contact runs lacked recipients 8 and 9. Their last recorded event was the fifteenth contact. A missing contact by the horizon does not establish permanent protection. The default BDF time for the seventeenth contact is poorly resolved. Agreement at high accuracy supports a late event around nine slow units, subject to the common event implementation. No rigorous error enclosure is available. The script checks the algebraic lower and safe upper sets without requiring all integrations to have identical counts.
