# QTAI course 3: Quantum computing and hybrid algorithms

First iteration: 2 December 2026. Author: Morten Hjorth-Jensen / QTAI.

Extract the complete ZIP and open notebooks from this folder. Do not move a
notebook away from `hybrid_core.py`, `frameworks.qs`, and `data/`.

## Setup

Python 3.12 was used for validation. On macOS/Linux:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab
```

On Windows use `.venv\Scripts\activate` in Command Prompt instead of `source`.
Select the environment's Python kernel. The notebooks make no cloud submissions.

Core numerical models use NumPy/SciPy/Matplotlib. Notebook 1 needs Qiskit and QDK;
notebooks 2 and 4 also compare Qiskit circuits. Notebook 3 and the synthetic
portfolio workflow do not need quantum SDKs. The pinned requirements describe
the tested environment rather than a claim to support every Python/platform.

## Notebook order

1. `01_qiskit_qdk.ipynb`: Appendix A gates, conventions, Bell sampling, one-qubit VQE.
2. `02_molecular_vqe.ipynb`: H2/STO-3G, a double excitation and finite-shot energy.
3. `03_many_body.ipynb`: Hubbard, pairing and first-order time evolution.
4. `04_qaoa_maxcut.ipynb`: QUBO/Ising identity and QAOA distributions.
5. `05_portfolio_qaoa.ipynb`: synthetic selection, penalties and archival inputs.

Outputs in the distributed notebooks were executed locally. All quantum
calculations are classical simulations. Optimization uses exact expectations;
finite-shot sampling is performed afterward and is labelled as such.

## Reproduce or extend

```sh
python -m pip install -r requirements-chemistry.txt
python run_experiments.py
```

The full reference script records optional chemistry-package versions, so use
the chemistry requirements for that script. It writes `results/` and checks
fermion signs, sectors, mappings, analytic energies and SDK agreement.

To regenerate molecular integrals (optional): `python regenerate_h2.py`.
This overwrites `data/h2_sto3g.json` using the specified geometry and basis.

The original archival price file has no date column. It is an input-construction
exercise, not a verified weekly series or an investment backtest. No annualization
or live market retrieval is used. See `source-map.md` and `source-manifest.json`.

## Editable documents

Compile the workbook twice with `pdflatex QTAI_hybrid_workbook.tex`; compile the
Beamer slides with `pdflatex QTAI_hybrid_slides.tex`. Keep the results figures
beside their `results/` paths. No shell escape or external assets are required.

Teaching material is adapted from the author's FYS5419 and QuantumComputing
sources. Consult the author regarding reuse; no new license is assigned to the
original materials or archival data by this package.
