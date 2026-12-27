Finite-rate seizure cascades in heterogeneous Epileptor networks
Research manuscript, 29 November 2026. No clinical or patient data used.

Files:
  paper.tex           LaTeX manuscript source (compile twice with pdflatex)
  scalar.pdf, network.pdf  Figures produced by experiments.py
  experiments.py      Main synthetic experiments and model implementation
  stress.py           Random-network stress tests and adaptive guard comparisons
  results.txt         Raw output of completed main experiments
  stress.txt          Raw output of stress test, including the completed 36-network test;
                      the large post-fold run timed out after the first three cases.
  adaptive_console.txt  Separately completed adaptive-guard comparisons.

Requirements: Python 3 with numpy, scipy, matplotlib.
Suggested commands from this directory:
  OPENBLAS_NUM_THREADS=1 python experiments.py
  OPENBLAS_NUM_THREADS=1 python stress.py
  pdflatex paper.tex && pdflatex paper.tex
The stress script can be relatively slow, especially for large post-fold integration.
These are ordinary floating-point computations, not a validated interval-arithmetic solver.
The theorem assumes a progressive guard/output rule for exact cascade classification;
clinical or full-Epileptor validation remains future work.
