# Finite-rate seizure cascades in heterogeneous Epileptor networks

[Read the manuscript](Finite_Rate_Epileptor_Cascades.pdf) · [LaTeX](original/paper.tex) · [Numerical results](results/summary.csv) · [Adaptive comparison](results/replay/adaptive.pdf)

Can a sustained input recruit a network of resting regions, and which regions must remain below a specified threshold? This project studies those questions in a reduced, progressive Epileptor model. Once a recipient reaches its guard, its output stays at a fixed plateau.

**Research draft, revised 27 December 2026.** The computations use synthetic networks only. Guard contact is a model event. It does not establish observed seizure activity or clinical efficacy. The proofs await independent review.

## Review and attribution

[Proof-by-proof audit](REVIEW.md) · [Prior art and novelty assessment](NOVELTY.md) · [Solver comparison](METHODS.md#solver-sensitivity)

The project owner attributes all conjectures, mathematical techniques proposed for this model, proofs and counterexamples to AI. AI generated the manuscript and numerical work and performed the internal audit. The owner provided project direction and materials. No independent mathematical review or claim of priority follows from this process.

## Reproduce the experiments

From this folder, with uv installed, run

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python reproduce.py
```

Alternatively, in an isolated Python 3.12 environment, run

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python reproduce.py
OPENBLAS_NUM_THREADS=1 python review_checks.py
```

The first command with uv replays the original experiments and the 41 network cases. For the additional adversarial checks, substitute `review_checks.py` for `reproduce.py` in the uv command and set `OPENBLAS_NUM_THREADS=1`. The six unit tests provide a shorter check. The tested environment was Python 3.12.16 with the three direct dependencies pinned in [requirements.txt](requirements.txt). Use `python reproduce.py --workers 1` for serial execution. Run without Python optimisation so the original assertions are enabled.

The runner copies the supplied scripts to a temporary directory, regenerates three figures and two logs, then recomputes the network cases with a separate implementation. Output goes to `generated/`. Repeated runs replace generated results. The archived inputs and reference results remain unchanged. A failed comparison raises an exception.

## What the rerun found

The BDF replay completed all five large-network runs. At 1.25×, BDF and a tighter Radau check agreed on 13 post-fold contacts. **At 1.50× the post-fold result depends on solver settings.** BDF at the original tolerances reported 17 contacts with the last at 5.98459 slow units. Two Radau settings recorded 15. At the tightest tested tolerances, both methods found 17 and the last time was near 8.99. The table below records the baseline BDF run. Only two post-fold recipients at 1.50× have an algebraic lower certificate.

| Seed multiplier | Fold lower | Fold ODE | Adaptive upper | Adaptive ODE | Fixed upper | Post-fold lower | Post-fold ODE |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.55 | 0 | 0 | 0 | 0 | 12 | 0 | 0 |
| 0.75 | 5 | 5 | 5 | 5 | 22 | 0 | 5 |
| 1.00 | 11 | 11 | 27 | 27 | 64 | 0 | 11 |
| 1.25 | 13 | 13 | 27 | 27 | 64 | 0 | 13 |
| 1.50 | 17 | 17 | 36 | 36 | 64 | 2 | 17 |

Each ODE column uses its own guard and latch rule. Identical counts can conceal different times. At 1.50× the last fold contact was at 1.39671. The post-fold algebraic lower bound applies only to the post-fold model.

For **36 of 36** random networks, the adaptive closure equalled its ODE set, the fold ODE set lay between the fold and adaptive closures, and the post-fold ODE set contained its lower closure. Mean enclosure width was 20/36 recipients and the maximum was 8. Fold equality in this sample does not extend to a general theorem. Section 8.1 gives the scalar counterexample.

In the six-recipient example, either source alone at 0.7 yielded no contacts. Together they recruited recipients 1–5, leaving 6 protected. The second algebraic round contained 2 and 3, which contacted at different times (0.41505 and 0.42025).

## Files and verification

- [Original scripts](original/experiments.py) and [stress tests](original/stress.py) reproduce the scalar, six-recipient and large-network results. The [original logs](original/) preserve the incomplete run.
- [Replay outputs](results/replay/) include [Figure 1](results/replay/scalar.pdf), [Figure 2](results/replay/network.pdf), [the completed stress log](results/replay/stress.txt) and [the main log](results/replay/results.txt). Timings depend on hardware.
- [Model](model.py), [input generation](stress.py) and [batch driver](batch.py) repeat the network calculations with the same equations and RNG sequence. [Per-case records](results/runs/) include the active sets, contact times and parallel rounds. The [methods note](METHODS.md) explains indexing, tolerances and limits.
- [Tests](test_model.py) check scalar crossing, synergy, timing certificates, simultaneous switches, network construction and saved sets. [Checksums](SHA256SUMS) cover the distributed files. Run `sha256sum -c SHA256SUMS` from this folder.

To rebuild the paper, run `cd original` then `pdflatex paper.tex` twice with a full TeX Live installation, or use `tectonic paper.tex`. Both manuscript figures are supplied. The revised manuscript includes the completed runs and sensitivity findings. The historical logs preserve the original stopping point.

## Statement and proposed results

For the two-dimensional permittivity-coupled Epileptor with progressive guard-triggered plateau outputs, the manuscript develops a finite-rate reachability theory. In displacement coordinates the resting equations are εu′ = w − W(u), w′ = −w − Du + Bv, with W_i(u) = (3r_i² + 4r_i)u + (3r_i + 2)u² + u³ and D_i = 4 + total incoming weight.

- Theorems 3.4 and 6.2: the algebraic closure is the complement of the largest protected coalition and equals finite-rate guard reachability under the stated order-cone conditions. A clipped inverse contraction computes the closure in at most n nonempty activation rounds.
- Theorem 4.2: a shear of the slow coordinate gives a protective barrier when W_i′(q_i) ≥ ε + 2√(εD_i).
- Theorems 5.2–5.3 and 6.1: the identity (w_i + εu_i)′ = R_i(u) and a convex dual separator certify forced contact, including at and beyond the fold. The algebraic closure is a lower bound on the eventual active set for every positive ε.
- Corollary 6.3: adaptive pre-fold and fold closures enclose the finite-rate fold cascade.
- Theorem 6.5: a scalar counterexample establishes finite-rate fold overshoot even for some drives admitting a strictly subfold equilibrium.
- Theorems 7.1–7.2: robust containment under interval coupling uncertainty and forced contact under cumulative-drive envelopes.
- Proposition 8.1: cascade size need not be submodular in the selected seeds.


