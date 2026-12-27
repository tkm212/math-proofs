# Prior art and the scope of the novelty claim

27 December 2026 · [Revision](Finite_Rate_Epileptor_Cascades.pdf) · [Proof audit](REVIEW.md)

**Assessment.** The most defensible candidate contribution is Theorem 6.2 together with its two proof directions. For a calibrated, directed, two-state Epileptor with permanent plateau outputs, a finite sequence of static problems identifies the eventual contact set under an explicit rate-dependent condition. The lower inclusion survives failure of that condition. I did not identify the same combination in the sources screened. Priority remains open.

## What overlaps

| Prior work | Shared idea | Distinction to test in this manuscript |
|---|---|---|
| [Jirsa et al. 2014](https://doi.org/10.1093/brain/awu133), [El Houssaini et al. 2020](https://doi.org/10.1523/ENEURO.0485-18.2019) | Epileptor fast and slow dynamics, phase portraits and bifurcations | Theorem 6.5 is a statement about a forced reduced trajectory from a specified initial condition. A focus and its local rotation are standard. |
| [Proix et al. 2014](https://doi.org/10.1523/JNEUROSCI.1570-14.2014), [Proix et al. 2017](https://doi.org/10.1093/brain/awx004) | Permittivity coupling, recruitment, reduction and stability analysis with individual connectivity | The paper prescribes a sustained output after contact and asks for the terminal set at positive epsilon. The change of output is a substantive model restriction. |
| [Creaser et al. 2020](https://doi.org/10.1371/journal.pcbi.1008206), [Moosavi et al. 2022](https://doi.org/10.1371/journal.pone.0272902), [Karosas et al. 2026](https://doi.org/10.1371/journal.pcbi.1013975) | Transient escape timing, changes in spread with connectivity and excitability, dependence on dynamotype | Sequential recruitment, restraint and threshold effects already have precedents. Exact contact-set equality is a narrower mathematical question. The timing discrepancy reinforces the need to distinguish timing from membership. |
| [Olmi et al. 2019](https://doi.org/10.1371/journal.pcbi.1006805), [Moosavi et al. 2025](https://doi.org/10.1038/s41598-025-90632-w) | Connectivity interventions and control of seizure spreading | A feasible witness screens a fixed candidate coalition. No controllability result or optimal treatment follows. |
| [Morris 2000](https://doi.org/10.1111/1467-937X.00121), [resistant subgraphs in dynamic monopolies](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/E75E8553A87C50236BE8439B3A808691/S0008439500015782a.pdf), [Watts 2002](https://doi.org/10.1073/pnas.082090499) | A non-adopting group can prevent a cascade. Iterative peeling and network thresholds are classical. | A node may receive continuously varying subthreshold inputs from other survivors. A group requires a joint vector of feasible displacements. Merely finding a largest resistant set is a weak novelty claim. |
| [Eisenberg and Noe 2001](https://doi.org/10.1287/mnsc.47.2.236.9835) | Capped clearing maps and repeated solves after a default set changes | The analogy concerns the algorithm. Payment clearing has different signs, boundary semantics and no slow-fast first-contact dynamics. A clipped fixed point alone is insufficient evidence of novelty. |
| [Angeli and Sontag](https://arxiv.org/abs/math/0206133) | Order with external inputs and comparison of trajectories | The model-specific step is the explicit triangular change of coordinates and its validity on the witness region. The quadratic condition optimises only over this shear family. |
| [Prajna and Jadbabaie 2004](https://web.mit.edu/~jadbabai/www/papers/hscc04_2.pdf), [Prajna and Rantzer 2007](https://doi.org/10.1137/050645178) | Barrier certificates, convex safety and eventuality verification | Here a clipped coordinate selects a nonnegative adjoint by one transpose solve. The resulting linear drift witness complements the barrier and bounds time to some contact. |
| [Tobasco, Goluskin and Doering](https://arxiv.org/abs/1705.07096) | Auxiliary functions and convex bounds via time averages | Bounded endpoint increments and convex separation are established techniques. The special cancellation gives a separable signed-box problem and an explicit finite-time estimate. |
| [Ma 2020](https://arxiv.org/abs/2012.12309) | Threshold influence can lack diminishing returns | Proposition 8.1 embeds a two-input threshold gate using fixed diagonal losses. It is an illustration within the model. |

## Adversarial comparison

**Could the static result be a restatement of threshold contagion?** At an abstract level, yes. Once a monotone activation map on subsets has been constructed, the least fixed point follows by finite iteration. The substantive steps are to compute the map without enumerating all coalitions and connect it to trajectories that retain continuous states after a switch. A prior result allowing an implicit equilibrium response of all survivors would be closer than a neighbour-count rule.

**Could the drift proof be routine convex separation?** The minimax interchange and tangent inequality are standard. The particular choice of auxiliary coordinate removes the slow state. Saturation then makes the single-index adjoint tangent have the correct sign on the entire signed box. The paper should be evaluated on that construction and on the matching upper certificate.

**Could the counterexample follow from textbook dynamics?** Much of it does. Stable-focus rotation gives local crossing, but it still takes a global argument to bring the trajectory from rest into that neighbourhood if it has not contacted earlier. The scalar result clarifies why fold exactness cannot be inferred from the 36 random examples.

**What would substantially weaken the contribution?** A prior finite-rate equivalence for positive-feedback hybrid networks with a persistent output switch, a nonlinear static survivor response, and a cone or equivalent invariant domain that covers these parameters. Such a result could subsume this case even without using the word Epileptor. A different cone might also give a less restrictive sufficient condition.

## Search scope and limitations

The search used web-indexed publisher pages, PubMed and PMC records, academic PDFs and arXiv records. It included searches combining Epileptor with recruitment, stability, bifurcation, reachability, critical coupling, feedback control and cascades. Cross-domain searches covered cohesive groups, resistant subgraphs, default clearing, threshold submodularity, second-order comparison and damping, barrier certificates, temporal verification and auxiliary functions for time averages. Sources were screened using accessible abstracts, bibliographic records, excerpts and available full text. This was a targeted review, without an exhaustive citation graph or full-text proof comparison for every paper.

The greatest remaining search risk lies in other terminology for hybrid relay networks and second-order monotone systems. The absence of an exact keyword match cannot establish priority. External specialists should independently examine Theorems 3.4, 4.2, 5.3 and 6.2 before a strong novelty claim is made.
