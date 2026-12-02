# QTAI course 3: instructor guide

Three days; 16.5 contact hours. Designed for scientists and technical teams with
Python and linear algebra. Use course 1 beforehand for participants who need a
slower introduction to quantum states and measurements.

## Preparation

Extract the complete teaching package and run notebook 1 in the selected kernel.
Check that an X on qubit 0 produces Qiskit label 01 and QDK register array 10.
Confirm NumPy, Qiskit and QDK agree at 2-sqrt(1.04). The package contains executed
notebook outputs for inspection even when installation is unavailable.

Use the local browser lab as the no-install route. The ordinary H2 notebook reads
the bundled fixture; molecular regeneration is optional. Allow extra setup time
before the first teaching session, rather than using the first lesson to debug
software installation. No hardware accounts are needed.

## Daily timetable

| Time | Day 1 | Day 2 | Day 3 |
| --- | --- | --- | --- |
| 09:00-10:15 | States, circuits, useful questions | VQE and measurement budgets | QUBO, Ising and QAOA |
| 10:15-10:30 | Break | Break | Break |
| 10:30-11:45 | Qiskit and Microsoft QDK | H2 electronic structure | Portfolio selection |
| 11:45-12:30 | Lunch | Lunch | Lunch |
| 12:30-13:45 | Hamiltonian mappings | Hubbard and pairing | Dynamics, QPE and resources |
| 13:45-14:00 | Break | Break | Break |
| 14:00-15:15 | Notebook 1 and mapping checks | Notebooks 2-3 | Notebooks 4-5 |
| 15:15-15:45 | Capstone: define the task | Capstone: define the experiment | Capstone: challenge the evidence |

Each 75-minute lesson can use 35 minutes of explanation, 20 minutes of a worked
example, 15 minutes of exercises and five minutes to compare conclusions. Slides
are prompts; the workbook contains the connected explanation and worked answers.

## Lab checkpoints

1. **Software:** asymmetric bit order, Bell correlations, three matching energies.
   Explain why DumpMachine is a simulator-only diagnostic.
2. **Molecule:** reproduce the Hartree-Fock total energy; show that nuclear
   repulsion is added consistently; verify Qiskit/NumPy state fidelity; count
   shots per term and total shots separately.
3. **Many body:** check anticommutators and particle-number sectors. Reproduce
   the Hubbard analytic curve and pairing reference 0.6355484736. Discuss the
   positive pairing ansatz gap despite zero leakage. Inspect dynamics error.
4. **QAOA:** audit all costs before optimization. Verify the single-edge sign and
   the four-cycle expectations 3 at p=1 and 4 at ideal optimized p=2.
5. **Portfolio:** enumerate all six feasible strings. Explain symmetric-Q
   factors, the constant AK², penalty sufficiency and postselection cost. Distinguish
   an optimization-model test from a financial backtest.

## Differentiation

For a conceptual group, use the browser controls and pre-executed output, keeping
the environment demonstration to one shared screen. For experienced researchers,
assign ansatz extensions, a coupling scan, matched optimizer budgets, grouped
measurements or a constraint-preserving mixer as follow-up work. These extensions
are exercises, not already validated features of the initial package.

The archival price matrix has no dates; do not describe it as a validated weekly
dataset or present a strategy return. The synthetic input is sufficient to teach
the QUBO formulation and QAOA output statistics.

## Capstone rubric (formative, 20 points)

| Criterion | Points | Evidence |
| --- | --- | --- |
| Task and model | 4 | Defined input, units, output and relevant sector or constraints |
| Classical comparison | 4 | Appropriate baseline, accuracy target and model consistency |
| Quantum experiment | 4 | Explicit ansatz/algorithm, parameter-selection and measurement budgets |
| Error and cost accounting | 4 | Separates modelling, approximation, optimization, sampling and hardware assumptions |
| Decision rule | 4 | Clear success criterion, stopping rule and next uncertainty |

For each row, 0 means missing, 2 means partly specified, and 4 means concrete and
testable. A statement of advantage without a defined comparator earns no credit
under classical comparison. Reward a justified decision to use a classical method.

Day 1: pair participants and define the task. Day 2: add a reference and experiment.
Day 3: exchange briefs, identify an uncontrolled assumption and revise the rule.

## Known limits of this first iteration

- All quantum experiments are local classical simulations.
- Optimizers use exact expectations; finite shots are added at final readout.
- The H2 basis and many-body systems are intentionally tiny.
- QAOA results use a fixed small collection of seeds and a local optimizer;
  they are not an exhaustive optimizer comparison or evidence of scaling.
- Full QPE, ADAPT-VQE, a feasible XY mixer and hardware resource estimates are
  discussed as extensions, not included as completed experiments.
- Different numerical library versions can change optimizer trajectories.

Consult `results/results.json`, `source-map.md` and the workbook before teaching.
