# Source map and adaptation record

Course: A clear introduction to quantum technologies
Author and teacher: Morten Hjorth-Jensen / QTAI
Edition: 1 December 2026

## Teaching sources inspected

Local repository: FYS5419, corresponding to https://github.com/CompPhysics/QuantumComputingMachineLearning.
Local HEAD inspected: `47cd489e91ada5accc586586ad5894086131045f`. Branch links point to the evolving public teaching material; this adaptation records the source paths and the conceptual corrections explicitly.

### What quantum technologies are for

- [FYS5419 week 1: overview and limits of quantum speedups](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week1/week1.do.txt)

### Qubits, measurement and interference

- [FYS5419 week 1: states, gates and measurements](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week1/week1.do.txt)
- [FYS5419 week 2: density matrices and composite systems](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week2/week2.do.txt)

### Two qubits and entanglement

- [FYS5419 week 2: tensor products and entanglement](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week2/week2.do.txt)
- [FYS5419 week 3: Bell states and reduced density matrices](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week3/week3.do.txt)
- [FYS5419 week 4: gates](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week4/week4.do.txt)

### Computing, simulation and hybrid algorithms

- [FYS5419 week 4: gates and simple Hamiltonians](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week4/week4.do.txt)
- [FYS5419 week 5: VQE and the variational principle](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week5/week5.do.txt)
- [FYS5419 week 6: finite-shot measurements](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week6/week6.do.txt)

### Quantum sensing: turn phase into a signal

- [FYS5419 sensing supplement: preparation, evolution and readout](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week5/Backup/sensing.do.txt)

### Noise, hardware and an informed next step

- [FYS5419 week 1: platforms, requirements and limitations](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week1/week1.do.txt)
- [FYS5419 weeks 5-6: measurement resources and hybrid workflows](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/gh-pages/doc/src/week6/week6.do.txt)

## What was adapted

New introductory prose, exercises, browser simulations, workbook, slides and NumPy code were prepared for the one-day QTAI audience. The original university course administration, student work, external textbook copies, third-party diagrams and video files are not republished. Links to further study retain the original resources' attribution and licence terms; no blanket commercial re-licensing is asserted.

The sensing module draws on the FYS5419 sensing supplement. The Ramsey and Bell-pair examples use explicitly stated conventions and resource counts. The commercial feasibility brief, teaching schedule and rubric are new course-design material, not prior evidence of commercial course delivery.

## Corrections and clarifications made in the adaptation

- A Bell state is a pure entangled joint state; its reduced single-qubit states are mixed. Pure and product are not synonyms. Some older week-3 prose conflates these distinctions.
- For a normalised trial state, the exact variational energy is an upper bound on the ground energy. Optimisation reaches equality only with a sufficient ansatz and successful search. Finite-shot estimates can fluctuate below that bound.
- Large Hilbert-space dimension is not, on its own, evidence of useful speedup. State preparation, readout and structured classical methods matter.
- Z-basis correlation alone does not certify entanglement. The lab compares two specified models in Z and X; it is not a device-independent Bell test.
- Ramsey sensing uses phi = gamma B t with gamma in angular-frequency units per field. Fixed repetitions and fixed total time give different optima in the stated exponential-contrast model.
- The Bell-pair comparison counts two qubits per round for both protocols, includes contrast C versus C^2 under independent dephasing, and states the local operating-point and overhead assumptions.

No changes were made to the original FYS5419 files.

## Complementary references

- C. L. Degen, F. Reinhard and P. Cappellaro, Quantum sensing, Rev. Mod. Phys. 89, 035002 (2017), https://arxiv.org/abs/1611.02427 . Used as complementary context for the definition and physical role of sensing; no figures or extended passages reproduced.
- John Preskill, Quantum Computation lecture notes, https://preskill.caltech.edu/ph229/index.html . Further reading on states, measurement, entanglement and error correction.

## Maintenance

Canonical teaching text: `doc/courses/quantum-introduction/content.py`.
Builder: `tools/build_quantum_course.py`.
Web pages: `doc/web/courses/quantum-introduction/`.
The course uses relative links so it remains under the GitHub Pages `/QTAI/` path. The existing company page retains its enquiry workflow and other courses. There are no new analytics, accounts, tracking cookies, external embeds or browser storage.

Run the builder, compile the two TeX documents, execute the notebook, run `tools/verify_quantum_course.py`, and rebuild the download ZIP before publishing. Generated HTML and downloads are checked in so GitHub Pages needs no new build dependency.
