# Course 3 validation — 2 December 2026

- Five notebooks executed from top to bottom: 24 code cells, no errors, four
  embedded plots. Qiskit and QDK examples both executed locally.
- NumPy, Qiskit and QDK agree with the analytic one-qubit ground energy to the
  stated 1e-8 tolerance. Asymmetric bit-order and Bell-support checks pass.
- H2/STO-3G at 0.735 angstrom: exact total energy -1.1373060357534 Hartree;
  one-angle VQE agrees within 1e-8. Hartree-Fock and nuclear offsets checked.
- Four-mode canonical anticommutators, Hubbard analytic sector energies,
  textbook pairing energy, and zero pair-number leakage checked.
- Restricted pairing ansatz residual: 0.0014385074689580168 in level-spacing
  units. This is retained and explained, not rounded away.
- Symmetric-QUBO and Ising costs agree over every bit string of the examples.
  Single-edge QAOA sign, four-cycle p=1 expectation 3 and p=2 expectation 4 pass.
- Portfolio outputs report feasibility, optimal-feasible probability, conditional
  objective, observed feasible cost, shot counts and all-start optimization work.
- Browser-model JavaScript checks pass for VQE energy, four-cycle QAOA, norm,
  penalty changes and the six feasible portfolio choices.
- Fifteen HTML pages checked (14 new course pages plus homepage): 433 local
  links and targets validated. Course 1 and course 4 links and the legal footer
  are preserved. Only the course 3 card changes on the existing homepage.
- Workbook: 28 PDF pages including cover; Beamer: 62 slides. All pages rendered
  with Ghostscript and reviewed in contact sheets; representative equations,
  text and plots also inspected at full size. No overfull TeX boxes remain.
- ZIP integrity and included notebook/file bytes verified. No temporary TeX
  logs, caches, credentials, or dependencies included.
- Source hashes match the read-only original teaching and textbook files.

Browser visual preview was unavailable: local server binding is restricted and
the browser does not allow file URLs. The static pages and local mathematical
controls were checked programmatically; no claim of a browser screenshot or
mobile visual review is made.

All quantum computations are classical simulations. Optimizers use exact
expectations; finite-shot measurement is a separate final-readout experiment.
The archival price file has no timestamps and is not a verified backtest.
