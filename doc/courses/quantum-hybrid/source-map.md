# Source map: QTAI course 3

Source snapshot: 2 December 2026. The original teaching and book folders were
read only. `source-manifest.json` records their precise paths and SHA-256 hashes.

| Course material | Source | Adaptation |
| --- | --- | --- |
| States, gates and measurement | FYS5419 weeks 1-4; QuantumComputing chapter 2 | Short diagnostic circuits, Bell correlations, explicit temporal order for Y-basis measurement |
| Qiskit and QDK | `appendix1.tex`, sections A.1-A.5; `Notebooks/appendixA/appendix1.ipynb`; `BookPrograms/appendixA` | A portable introductory notebook, local Bell sampling, asymmetric bit-order test, common one-qubit VQE |
| Fermions and mappings | QuantumComputing chapters 3-4; FYS5419 week 8 | Four-mode Jordan-Wigner anticommutator tests; sectors and compact pair encoding |
| VQE | QuantumComputing chapter 7; FYS5419 weeks 5-7 | Separate model, ansatz, optimization and measurement error; corrected generator-specific shift assumptions |
| H2 | Textbook chemistry/mapping workflow; Qiskit Nature electronic-structure documentation | New PySCF-generated STO-3G fixture, nuclear offset, exact two-electron reference, realizable double-excitation circuit |
| Hubbard and pairing | QuantumComputing chapters 3, 4 and 7; Appendix A pairing comparison | Standalone small models; preserve the textbook pairing factor g/2, two-pair reference and restricted ansatz |
| Dynamics and QPE | QuantumComputing chapters 5-6; FYS5419 weeks 9-11 | Product-formula laboratory and conceptual phase-resolution/resource discussion; no full QPE implementation claimed |
| QUBO and QAOA | BookFYS5419 chapter 10, `qubo.py`, `qaoa.py`, chapter 10 notebook; FYS5419 QAOA material | Symmetric-Q convention, explicit constants, minus-cut cost, single-edge sign check and four-cycle results |
| Portfolio selection | BookFYS5419 chapter 10 and `portfolio.py` | Same synthetic four-asset inputs; derive cardinality penalty; report feasible and optimal-feasible probabilities |
| Archival price input | BookFYS5419 `BookPrograms/chapter10/sp500_weekly.csv` | Byte-for-byte copy as `data/archival_prices.csv`; adjacent-row log-return statistics only |

## Scope of the adaptation

The course is a new compact teaching sequence, not a redistribution of the full
textbook or original Appendix A notebook. The appendix's simulator comparisons
are retained, while cloud-provider submission examples are replaced by an
explanation of compilation and resource accounting. No credentials are bundled.

Core simulations were rewritten as one small transparent NumPy/SciPy module so
the notebooks do not depend on the author's local book folder or imports from
unrelated chapters. Algorithms and conventions remain traceable to the sources.
H2 input generation is an added application, with all Pauli coefficients retained
in JSON and the regeneration script included. No claimed result is taken from an
unexecuted cell or inferred from a plot.

## Archival data limitation

The source file's header describes AAPL, MSFT, AMZN and GOOG weekly adjusted
closing prices in January 2020-December 2023. There is no date column. The course
does not independently verify that description, regular weekly spacing, corporate
action adjustments or completeness. It does not annualize by 52 or present the
calculation as an out-of-sample backtest. The main QAOA comparison uses synthetic
inputs. A verified timestamped series is needed for a financial-performance study.

## Numerical conventions

- Qubit 0 is the leftmost factor in the core state-vector and Pauli labels.
  Qiskit strings are explicitly reversed; QDK arrays are decoded by register index.
- H2: 0.735 angstrom, STO-3G, neutral singlet input, four spin orbitals and two
  electrons. Molecular energy units are Hartree; the nuclear constant is explicit.
- Hubbard: orbitals `(site0 up, site0 down, site1 up, site1 down)`, hopping t=1,
  two electrons. Pairing: four pair levels, two pairs, spacing=1, g=1 with the
  textbook interaction `-(g/2) sum P†P` and no pair breaking.
- QUBO: symmetric `Q`, objective `x.T @ Q @ x + offset`; cross terms occur twice.
- QAOA: minimize cost; cost phase followed by `exp(-i beta sum X)` each layer;
  MaxCut cost is negative cut. Angles store all gammas followed by all betas.
- Portfolio: equal-unit binary selection, K=2, risk coefficient 1, main penalty
  0.3. A currency budget or equal-capital model requires a different formulation.
- Training uses exact expectations. Final finite-shot readout is separate.
  No noisy-training, quantum-device execution or speedup is claimed.

## Primary references and SDK documentation

- Peruzzo et al.: https://arxiv.org/abs/1304.3061
- Farhi, Goldstone and Gutmann: https://arxiv.org/abs/1411.4028
- Qiskit primitives: https://quantum.cloud.ibm.com/docs/en/api/qiskit/primitives
- Qiskit conventions: https://quantum.cloud.ibm.com/docs/en/qiskit/bit-ordering
- QDK API: https://learn.microsoft.com/en-us/python/qdk/qdk.qsharp
- QDK simulators: https://learn.microsoft.com/en-us/azure/quantum/install-qdk-quantum-simulators
- Qiskit Nature: https://qiskit-community.github.io/qiskit-nature/tutorials/01_electronic_structure.html

Checked on 2 December 2026; actual installed package versions and executed
results are recorded in `results/results.json`.
