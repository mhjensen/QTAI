#!/usr/bin/env python3
"""Build course 3 static pages, editable LaTeX and a portable download folder."""
from pathlib import Path
import html, importlib.util, json, shutil, re, sys
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'doc/courses/quantum-hybrid'
OUT = ROOT / 'doc/web/courses/quantum-hybrid'
DL = OUT / 'downloads'
FIG = OUT / 'figures'
for directory in [OUT, DL, FIG, DL/'data', DL/'results']:
    directory.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location('hybrid_content', SRC/'content.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
r = json.loads((SRC/'results/results.json').read_text())
esc = html.escape

for source in (SRC/'programs').iterdir():
    if source.suffix in ['.py', '.qs']: shutil.copy2(source, DL/source.name)
for source in (SRC/'data').iterdir():
    if source.is_file(): shutil.copy2(source, DL/'data'/source.name)
for source in (SRC/'results').iterdir():
    if source.suffix in ['.json', '.svg', '.pdf']:
        shutil.copy2(source, DL/'results'/source.name)
    if source.suffix == '.svg': shutil.copy2(source, FIG/source.name)
for name in ['source-map.md', 'source-manifest.json', 'instructor-guide.md', 'validation.md']:
    shutil.copy2(SRC/name, DL/name)
css = (ROOT/'doc/web/courses/exploring-qml/course.css').read_text().replace('Course 4 refinements', 'Shared course refinements')
css += '''\n/* Course 3 */
pre{overflow-x:auto;background:var(--pale);padding:1rem;font-size:.9rem;line-height:1.55}code{font-size:.95em}.equation{font-family:Georgia,serif;line-height:1.7}.lesson-section p{max-width:76ch}.hero-grid{grid-template-columns:1.15fr 1fr}.hero-grid h1{font-size:clamp(2.25rem,4vw,3.75rem)}.result-number{font-variant-numeric:tabular-nums}.source-label{font-weight:600}.setup-step{border-top:1px solid var(--line);padding-top:1.5rem;margin-top:1.5rem}.bar-list{display:grid;gap:.35rem}.probability-row{display:grid;grid-template-columns:4rem 1fr 4rem;gap:.8rem;align-items:center;font-size:.875rem}.probability-track{height:.7rem;background:#e4eeeb}.probability-fill{height:100%;background:var(--teal)}.lab-result{min-height:11rem}.course-hero figure{background:white;border:1px solid var(--line);padding:1rem}.result-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}.result-grid>div{padding:1.3rem;background:var(--pale)}.result-grid strong{display:block;font-size:1.5rem}.equation{overflow-x:auto;overflow-wrap:normal}.footer a{color:var(--teal)}
@media(max-width:700px){.hero-grid,.result-grid{grid-template-columns:1fr}.equation{font-size:.95rem}.lesson-nav nav{grid-template-columns:1fr 1fr}.hero-grid h1{font-size:2.5rem}}
'''
(OUT/'course.css').write_text(css)
shutil.copy2(SRC/'lab.js', OUT/'lab.js')

def ul(items):
    return '<ul>'+''.join('<li>'+esc(v)+'</li>' for v in items)+'</ul>'

def frame(title, body, script=False):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | QTAI</title><meta name="description" content="A three-day course in quantum computing and hybrid algorithms for quantum chemistry, many-body physics and QAOA optimization. Includes Qiskit, Microsoft QDK and executable laboratories."><link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="course.css">{'<script src="lab.js" defer></script>' if script else ''}</head>
<body><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap header-row"><a class="brand" href="../../index.html#home">QTAI<span>Quantum technologies &amp;<br>Artificial Intelligence</span></a><nav aria-label="Course navigation"><a href="../../index.html#courses">All courses</a><a href="index.html">Overview</a><a href="setup.html">Setup</a><a href="results.html">Results</a><a href="lab.html">Interactive lab</a><a href="index.html#downloads">Downloads</a></nav></div></header><main id="main">{body}</main><footer class="footer"><div class="wrap"><p><strong>QTAI</strong> · Morten Hjorth-Jensen · First iteration · {c.DATE}</p><p>Adapted from FYS5419 and the QuantumComputing textbooks.</p><p>Legal name: QTAI AS · Organization number: 938 918 422</p><nav aria-label="Footer navigation"><a href="sources.html">Sources and adaptation</a><a href="../quantum-introduction/index.html">Quantum foundations</a><a href="../exploring-qml/index.html">Exploring QML</a><a href="../../privacy.html">Privacy</a></nav></div></footer></body></html>'''

for i, module in enumerate(c.MODULES):
    nav = ''.join(f'<a href="{m["id"]}.html"'+(' aria-current="page"' if i == j else '')+f'>{j+1}. {esc(m["title"])}</a>' for j, m in enumerate(c.MODULES))
    sections = ''
    for s in module['sections']:
        sections += '<section class="lesson-section"><h2>'+esc(s['title'])+'</h2>'+''.join('<p>'+esc(p)+'</p>' for p in s['paragraphs'])
        if s['equation']: sections += '<div class="equation">'+esc(s['equation'][0])+'</div>'
        sections += '</section>'
    exercises = ''.join(f'<article class="exercise"><h3>Exercise {i+1}.{j+1}</h3><p>{esc(e["question"])}</p><details><summary>Show worked answer</summary><p>{esc(e["answer"])}</p></details></article>' for j,e in enumerate(module['exercises']))
    previous = 'index.html' if i == 0 else c.MODULES[i-1]['id']+'.html'
    following = 'index.html#capstone' if i == len(c.MODULES)-1 else c.MODULES[i+1]['id']+'.html'
    body = f'''<div class="wrap lesson-layout"><aside class="lesson-nav"><p class="eyebrow">Learning path</p><nav aria-label="Modules">{nav}</nav><a href="downloads/QTAI_hybrid_workbook.pdf">Workbook PDF</a></aside><article class="lesson"><p class="eyebrow">Module {i+1} · Day {module['day']} · 75 minutes</p><h1>{esc(module['title'])}</h1><p class="lead">{esc(module['lead'])}</p><div class="outcomes"><h2>By the end</h2>{ul(module['outcomes'])}</div>{sections}<div class="takeaway">{esc(module['takeaway'])}</div><section><h2>Work it through</h2>{exercises}</section><div class="callout"><h2>Put the lesson to work</h2><p><a href="downloads/{module['notebook']}" download>Companion notebook</a> · <a href="setup.html">Environment and setup</a> · <a href="results.html">Executed reference results</a></p><p>For shared Python and data files, extract the <a href="downloads/QTAI_hybrid_teaching_package.zip">complete teaching package</a> first.</p></div><section class="reading"><h2>Teaching foundations</h2>{ul(module['sources'])}<a href="sources.html">Source map and supporting references</a></section><nav class="page-turn" aria-label="Lesson sequence"><a href="{previous}">Previous</a><a class="button" href="{following}">{'Capstone' if i==8 else 'Next module'}</a></nav></article></div>'''
    (OUT/(module['id']+'.html')).write_text(frame(module['title'],body))

downloads = [
 ('QTAI_hybrid_workbook.pdf', 'Learner workbook', 'Nine lessons, 27 exercises with worked answers, measured results and a three-day plan.'),
 ('QTAI_hybrid_slides.pdf', 'Teaching slides', 'Beamer slides with equations, discussion prompts and executed reference figures.'),
 ('QTAI_hybrid_teaching_package.zip', 'Complete teaching package', 'PDFs, editable LaTeX, five executed notebooks, Python, Q#, input data and results. Extract before running.'),
 ('01_qiskit_qdk.ipynb', '1 · Qiskit and QDK', 'Bell measurements, qubit order and the same VQE calculation in three implementations.'),
 ('02_molecular_vqe.ipynb', '2 · Molecular VQE', 'An H2/STO-3G Hamiltonian, double excitation, exact reference and sampling uncertainty.'),
 ('03_many_body.ipynb', '3 · Many-body models', 'Hubbard and pairing benchmarks, symmetry checks and product-formula dynamics.'),
 ('04_qaoa_maxcut.ipynb', '4 · QAOA and MaxCut', 'QUBO-to-Ising conversion, alternating circuits, depth and sampled solutions.'),
 ('05_portfolio_qaoa.ipynb', '5 · Portfolio selection', 'Synthetic financial inputs, cardinality constraints, penalties and feasible-solution statistics.'),
 ('instructor-guide.md', 'Instructor guide', 'Preparation, timing, lab checkpoints, discussion prompts and a capstone rubric.')]
cards = ''.join(f'<a class="module-card" href="{m["id"]}.html"><span class="eyebrow">Module {i+1} · Day {m["day"]}</span><h3>{esc(m["title"])}</h3><p>{esc(m["lead"])}</p><span class="card-action">Read the lesson</span></a>' for i,m in enumerate(c.MODULES))
download_cards = ''.join(f'<a class="download-card" href="downloads/{file}" download><h3>{title}</h3><p>{text}</p><span class="card-action">Download</span></a>' for file,title,text in downloads)
schedule = []
labs = ['Software and mapping: run notebook 1; inspect the H2 fixture', 'Materials lab: molecular VQE, Hubbard and pairing models', 'Optimization lab: QAOA, penalties and portfolio selection']
for day in range(1,4):
    for when, lesson in zip(['09:00-10:15','10:30-11:45','12:30-13:45'], c.MODULES[(day-1)*3:day*3]):
        schedule.append((str(day),when,lesson['title']))
    schedule.extend([(str(day),'14:00-15:15',labs[day-1]),(str(day),'15:15-15:45','Feasibility brief: build, test and defend')])
agenda = '<div class="table-scroll"><table><caption>16.5 contact hours over three days; breaks 10:15-10:30 and 13:45-14:00, lunch 11:45-12:30</caption><thead><tr><th>Day</th><th>Time</th><th>Session</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{d}</th><td>{t}</td><td>{esc(s)}</td></tr>' for d,t,s in schedule)+'</tbody></table></div>'
body = f'''<section class="course-hero"><div class="wrap hero-grid"><div><p class="eyebrow">QTAI learning · Course 3</p><h1>Quantum computing<br>&amp; <em>hybrid algorithms</em></h1><p class="lead">{c.TAGLINE}</p><p>A practical three-day course for scientists and technical teams. Connect quantum chemistry and many-body physics to circuits, then use QAOA to explore constrained optimization and financial models.</p><div class="actions"><a class="button" href="01-circuits.html">Start the course</a><a href="#downloads">Get the material</a></div></div><figure><img src="figures/h2-convergence.svg" width="750" height="380" alt="Executed molecular VQE convergence compared with Hartree-Fock and exact H2/STO-3G energies"><figcaption>A small molecule. An explicit circuit. A reference you can check.</figcaption></figure></div></section><div class="facts"><div class="wrap"><span><strong>3 days · 16.5 hours</strong>Nine lessons and five executable notebooks</span><span><strong>Materials and optimization</strong>H2, Hubbard, pairing, MaxCut and portfolio models</span><span><strong>Qiskit + Microsoft QDK</strong>Local simulation with explicit reference checks</span></div></div>
<section class="wrap block intro-grid"><div><p class="eyebrow">Your starting point</p><h2>Python, linear algebra<br>and a scientific question.</h2><p>Comfort with vectors, matrices, eigenvalues and basic Python is expected. Quantum concepts are introduced through small circuits. Prior exposure to quantum mechanics helps, but the examples make every convention explicit.</p><p>This course adapts Morten Hjorth-Jensen's FYS5419 teaching, the QuantumComputing textbook and its Appendix A, and the QAOA chapter in BookFYS5419. For a slower conceptual introduction, begin with <a href="../quantum-introduction/index.html">course 1</a>.</p><a href="setup.html">Prepare the software environment</a></div><div class="outcomes"><h2>What you will learn</h2>{ul(['Map a scientific Hamiltonian or binary objective to qubits.','Implement and benchmark small variational eigensolvers.','Run Qiskit and QDK examples with consistent qubit conventions.','Apply QAOA and check constraint feasibility explicitly.','Account for sampling, classical optimization and model limitations.','Design a credible next experiment for your own application.'])}</div></section>
<section class="wrap block" id="modules"><p class="eyebrow">Learning path</p><h2>Build, compare, then extend.</h2><div class="module-grid">{cards}</div></section>
<section class="lab-banner"><div class="wrap"><div><p class="eyebrow">Executed examples</p><h2>Keep the reference beside the result.</h2><p>Inspect framework agreement, molecular and many-body energies, QAOA distributions and finite-shot uncertainty. All reported experiments are local classical simulations.</p></div><a class="button light" href="results.html">Inspect the results</a></div></section>
<section class="wrap block" id="downloads"><p class="eyebrow">Take it with you</p><h2>Lessons, slides and reproducible laboratories.</h2><p>Use the complete package to run the notebooks: they share Python, Q# and data files. Individual notebooks are also available for inspection. The browser lab and lessons work without installing software.</p><div class="download-grid">{download_cards}</div><p>Editable <a href="downloads/QTAI_hybrid_workbook.tex">workbook LaTeX</a> and <a href="downloads/QTAI_hybrid_slides.tex">slide LaTeX</a>; <a href="downloads/requirements.txt">requirements</a>; <a href="downloads/results/results.json">results JSON</a>; <a href="downloads/source-map.md">source map</a>.</p></section>
<section class="wrap block" id="schedule"><h2>A three-day route.</h2>{agenda}</section><section class="capstone" id="capstone"><div class="wrap narrow"><p class="eyebrow">Capstone · 30 minutes each day</p><h2>Defend a one-page feasibility brief.</h2>{ul(['Day 1: define your model, input, observable or objective, sector or constraints, and classical reference.','Day 2: specify the state preparation, measurement budget, precision target and main model or ansatz error.','Day 3: compare solution quality and end-to-end resources; give a success criterion and a stopping rule.'])}<p>Choose a molecular energy difference, a correlated-materials model, or a constrained optimization instance. Use the <a href="downloads/instructor-guide.md">instructor rubric</a> to review each other's brief.</p></div></section><section class="wrap block"><h2>Explore before you install.</h2><p>Vary a VQE angle, examine a QAOA distribution and test a portfolio penalty in the <a href="lab.html">interactive browser lab</a>. Then consult the <a href="sources.html">sources and adaptation notes</a>.</p></section>'''
(OUT/'index.html').write_text(frame(c.TITLE,body))

def number(v, places=9): return f'{v:.{places}f}'
def table(headers, rows, caption):
    return '<div class="table-scroll"><table><caption>'+esc(caption)+'</caption><thead><tr>'+''.join('<th scope="col">'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
framework_rows = [(name, number(v['energy']), v['nfev']) for name,v in r['frameworks']['engines'].items()]
energy_rows = [('H2 total / Hartree',r['h2']['exact_total'],r['h2']['vqe_total']),('Hubbard U/t=4 / t',r['hubbard'][3]['exact'],r['hubbard'][3]['vqe']['energy']),('Pairing / level spacing',r['pairing']['exact'],r['pairing']['vqe']['energy'])]
energy_rows_fmt = [(name,number(exact),number(vqe),f'{vqe-exact:.3g}') for name,exact,vqe in energy_rows]
qaoa_rows = [(v['p'],number(v['expected_cut'],6),f"{v['probability_optimal']:.4f}",v['optimization']['total_nfev']) for v in r['maxcut']['runs']]
portfolio_rows = [(v['p'],number(v['optimization']['energy'],6),f"{v['metrics']['feasible_probability']:.4f}",f"{v['metrics']['optimal_feasible_probability']:.4f}",number(v['metrics']['conditional_feasible_cost'],6),v['optimization']['total_nfev']) for v in r['portfolio']['runs']]
feasible_rows = [(v['bits'],number(v['cost'],4)) for v in r['portfolio']['feasible_table']]
shot_rows = [(v['shots_per_term'],v['total_shots'],number(v['model_standard_error'],6),number(r['h2']['shot_repetitions'][str(v['shots_per_term'])]['standard_deviation'],6)) for v in r['h2']['samples']]
body = f'''<section class="wrap block narrow"><p class="eyebrow">Executed reference experiments · {c.DATE}</p><h1>Results with the model attached.</h1><p class="lead">Exact-expectation training, independent reference calculations, and separately sampled readout.</p><p>These small problems are deliberately classically solvable. The results validate the teaching implementations; they do not demonstrate a quantum speedup. The <a href="downloads/results/results.json">complete JSON</a> includes seeds, parameters, optimizer status, all-start objective counts and environment versions.</p><h2>Three implementations, one Hamiltonian</h2>{table(['Implementation','Ground energy','Objective calls'],framework_rows,'H = 2I + Z + 0.2X; local exact simulation')}<p>The analytic reference is {number(r['frameworks']['exact_energy'])}. The asymmetric qubit-order tests passed. Bell measurements used 4,096 shots in each framework.</p><h2>Materials and molecular energies</h2>{table(['Model and units','Exact sector reference','VQE','VQE minus exact'],energy_rows_fmt,'References and circuits use the same Hamiltonian and sector')}<p>H2 uses 0.735 angstrom, STO-3G and two electrons. Its Hartree-Fock total energy is {number(r['h2']['hf_total'])} Hartree; the nuclear-repulsion offset is {number(r['h2']['nuclear_repulsion'])} Hartree. The four-rotation pairing ansatz has zero measured simulator leakage outside the two-pair sector but retains an energy gap.</p><figure><img src="figures/h2-convergence.svg" alt="H2 total energy against objective evaluation, with Hartree-Fock and exact STO-3G references"><figcaption>Best H2 restart. The JSON separately counts every restart.</figcaption></figure><figure><img src="figures/many-body.svg" alt="Hubbard ground energy at several interaction strengths and the residual pairing-model variational gap"><figcaption>The pairing bars use a truncated vertical axis to make the small residual visible.</figcaption></figure><h2>Shot uncertainty</h2>{table(['Shots per term','Total shots','Model standard error','Empirical standard deviation'],shot_rows,'H2 electronic-energy uncertainty in Hartree; 200 independent repetitions')}<p>Pauli terms are sampled independently. No gate noise, readout error or noisy optimization is included. Identity and nuclear offsets require no measurements.</p><figure><img src="figures/shot-scaling.svg" alt="Observed energy standard deviation and independent-Pauli model uncertainty decrease with the square root of shot count"></figure><h2>QAOA on the four-cycle</h2>{table(['Depth p','Expected cut','Probability of optimum','All-start objective calls'],qaoa_rows,'Exact maximum cut = 4; uniform-register expected cut = 2')}<p>Six seeded starts per depth, BFGS with at most 250 iterations per start. Finite-difference evaluations are included. The one-edge test verifies our minus-cut minimization convention.</p><h2>Exactly two of four synthetic assets</h2>{table(['Bits A B C D','Raw feasible objective'],feasible_rows,'All six feasible choices; risk coefficient = 1')}{table(['p','Penalized mean','P(feasible)','P(optimal feasible)','Conditional raw mean','Objective calls'],portfolio_rows,'Penalty A = 0.3; eight seeded optimizer starts per depth')}<p>The uniform-register feasibility is 0.375. A classical sampler restricted to two-asset choices is always feasible. The result file also reports 4,096-shot counts, postselection losses and the best observed feasible objective. These probabilities describe algorithm output for fixed synthetic inputs, not expected financial performance.</p><figure><img src="figures/portfolio-probabilities.svg" alt="Feasible and optimal-feasible output probabilities for the uniform register and QAOA depths one to three"></figure><h2>Reproduction and limitations</h2><p>Python {esc(r['python'])}; {esc(', '.join(k+' '+v for k,v in r['versions'].items()))}. The reference experiment script completed in {r['elapsed_seconds']:.2f} seconds on this local environment, excluding setup and fixture generation. That timing is not a benchmark against quantum hardware.</p><p><a href="downloads/run_experiments.py">Run the experiment script</a> from the extracted package; <a href="setup.html">see setup instructions</a>. Numerical trajectories may vary with platform and library versions. Analytic energies and mapping checks have explicit tolerances.</p></section>'''
(OUT/'results.html').write_text(frame('Executed reference results',body))

requirements = '\n'.join(f'{name}=={r["versions"][name]}' for name in ['numpy','scipy','matplotlib','qiskit','qdk'])+'\n'
(DL/'requirements.txt').write_text('# Versions used to execute this iteration (Python 3.12).\n'+requirements+'jupyterlab>=4,<5\n')
(DL/'requirements-chemistry.txt').write_text('-r requirements.txt\n'+''.join(f'{name}=={r["versions"][name]}\n' for name in ['pyscf','qiskit-nature']))
setup_commands = '''python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab'''
readme = f'''# QTAI course 3: Quantum computing and hybrid algorithms

First iteration: {c.DATE}. Author: Morten Hjorth-Jensen / QTAI.

Extract the complete ZIP and open notebooks from this folder. Do not move a
notebook away from `hybrid_core.py`, `frameworks.qs`, and `data/`.

## Setup

Python 3.12 was used for validation. On macOS/Linux:

```sh
{setup_commands}
```

On Windows use `.venv\\Scripts\\activate` in Command Prompt instead of `source`.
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
'''
(DL/'README.md').write_text(readme)
body = f'''<section class="wrap block narrow"><p class="eyebrow">Before the course</p><h1>Prepare one local environment.</h1><p class="lead">No quantum-cloud account is needed for these lessons.</p><section class="setup-step"><h2>1. Extract the complete package</h2><p>Download <a href="downloads/QTAI_hybrid_teaching_package.zip">the ZIP</a> and extract it. Keep the notebooks together with the Python module, Q# file and data folder. Open Jupyter from that extracted folder.</p></section><section class="setup-step"><h2>2. Install the tested dependencies</h2><p>Python 3.12 was used. In a terminal on macOS or Linux:</p><pre><code>{esc(setup_commands)}</code></pre><p>On Windows, use <code>.venv\\Scripts\\activate</code> in Command Prompt in place of the activation line. Select that environment's Python kernel in Jupyter. The core package pins the versions actually used for this iteration.</p></section><section class="setup-step"><h2>3. Start with the cross-framework check</h2><p>Run <code>01_qiskit_qdk.ipynb</code> from top to bottom. It tests an asymmetric state, Bell counts and a one-qubit energy. QDK is imported through <code>from qdk import qsharp</code>. The full Q# operations are in <code>frameworks.qs</code>.</p></section><section class="setup-step"><h2>4. Add molecular regeneration when needed</h2><p>The H2 notebook uses a bundled fixture. To regenerate its integrals, install the optional chemistry requirements and run:</p><pre><code>python -m pip install -r requirements-chemistry.txt
python regenerate_h2.py</code></pre><p>For all executed reference experiments, use <code>python run_experiments.py</code> after installing those requirements. The script writes a new results folder and prints its validation outcome.</p></section><section class="setup-step"><h2>Know which kind of result you are looking at</h2><p>StatevectorEstimator and QDK state dumps are exact simulation tools in these examples. Finite-shot sections sample measurements separately. Moving to a device also requires compilation, device-compatible observables, credentials and a fresh error and resource budget.</p><p><a href="downloads/README.md">Full README</a> · <a href="sources.html">Official SDK documentation</a> · <a href="lab.html">Use the browser lab without installation</a></p></section></section>'''
(OUT/'setup.html').write_text(frame('Software setup',body))

reference_html = ''.join(f'<article class="reading" id="{key}"><h3>{esc(key)}</h3><p>{esc(description)}</p>'+ (f'<a href="{url}">Read the source</a>' if url else '<p>See the source map for the precise local manuscript and notebook used.</p>')+'</article>' for key,description,url in c.REFERENCES)
source_rows = [(str(i+1),m['title'],'; '.join(m['sources'])) for i,m in enumerate(c.MODULES)]
body = f'''<section class="wrap block narrow"><p class="eyebrow">Teaching foundations · {c.DATE}</p><h1>Sources and adaptation.</h1><p>The main teaching sources are the author's FYS5419 material and the QuantumComputing manuscripts. Lessons have been reorganized for a three-day QTAI course, with compact executable laboratories and explicit classical checks.</p>{table(['Module','Topic','Teaching source'],source_rows,'Mapping from the course to the source material')}<h2>What this iteration adds</h2><p>A generated H2/STO-3G fixture, cross-framework convention tests, standalone four-qubit model implementations, independently sampled Pauli uncertainty, QAOA sign checks, and explicit reporting of portfolio feasibility. The Appendix A notebook is adapted into a shorter portable tools laboratory; the full textbook is not redistributed.</p><p>The archival price matrix is copied without changing its values. Its header's historical description has not been independently verified, and no dates are present. The notebook uses adjacent-row statistics without annualization. The synthetic dataset is the main financial-model example.</p><p><a href="downloads/source-map.md">Detailed source map</a> · <a href="downloads/source-manifest.json">Source hashes and local provenance</a></p><h2>Primary research and software references</h2>{reference_html}<p>Software documentation checked on {c.DATE}; executable examples also tested against the versions recorded in the results. Algorithm descriptions do not imply practical advantage for the small course tasks.</p></section>'''
(OUT/'sources.html').write_text(frame('Sources and adaptation',body))

# Browser lab needs no libraries, network calls or external assets.
body = '''<section class="wrap block narrow"><p class="eyebrow">Explore without installing</p><h1>Three small experiments.</h1><p class="lead">Change one assumption, then inspect the calculation.</p><p>All values below are exact local mathematical models computed in your browser. There are no hardware calls and no market data requests.</p><nav class="lab-tabs" aria-label="Experiments"><a href="#vqe">One-qubit VQE</a><a href="#qaoa">QAOA on a cycle</a><a href="#penalty">Portfolio penalty</a></nav><noscript><p>JavaScript is needed for the controls. Use the <a href="results.html">static results</a> or downloadable notebooks instead.</p></noscript>
<section class="experiment" id="vqe"><h2>1. Tune an Ry angle</h2><p>H = 2I + Z + 0.2X. Exact ground energy = 2 − √1.04. This is an exact expectation, not a sampled estimate.</p><label for="theta">θ / π <output id="theta-value"></output></label><input id="theta" type="range" min="-1" max="1" step="0.005" value="0.5"><div class="readout lab-result" aria-live="polite"><p>Energy</p><strong id="vqe-energy"></strong><p id="vqe-detail"></p></div></section>
<section class="experiment" id="qaoa"><h2>2. Inspect a p = 1 QAOA distribution</h2><p>Four-cycle edges: 0–1, 1–2, 2–3, 3–0. Cost is minus cut. Each layer applies exp(−iγHc), then exp(−iβΣX). The exact maximum cut is 4; the optimized p=1 expectation is 3.</p><label for="gamma">γ / π <output id="gamma-value"></output></label><input id="gamma" type="range" min="-1" max="1" step="0.005" value="-0.25"><label for="beta">β / π <output id="beta-value"></output></label><input id="beta" type="range" min="0" max="1" step="0.005" value="0.125"><div class="readout lab-result" aria-live="polite"><p>Expected cut</p><strong id="qaoa-cut"></strong><p id="qaoa-detail"></p></div><div class="bar-list" id="probabilities" aria-label="Exact bit-string probabilities"></div></section>
<section class="experiment" id="penalty"><h2>3. Test a portfolio penalty</h2><p>Textbook synthetic assets A–D; risk coefficient 1; select exactly 2. Enumerate all 16 strings and compare the penalized ground state with the constrained reference. A sufficient penalty does not force every approximate QAOA sample to be feasible.</p><label for="penalty-strength">Penalty A <output id="penalty-value"></output></label><input id="penalty-strength" type="range" min="0" max="1" step="0.005" value="0.3"><div class="readout lab-result" aria-live="polite"><p>Penalized ground-state strings</p><strong id="penalty-ground"></strong><p id="penalty-detail"></p></div><div class="table-scroll"><table><caption>All feasible choices; bit order A B C D</caption><thead><tr><th>Bits</th><th>Raw objective</th></tr></thead><tbody id="portfolio-table"></tbody></table></div></section><p><a href="index.html#downloads">Continue with the executable notebooks</a>.</p></section>'''
(OUT/'lab.html').write_text(frame('Interactive lab',body,script=True))

# TeX uses the same full lesson text as the website; no separate stale workbook.
def tex(text):
    mapping = {'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','₂':'2','–':'--','—':'---','’':"'",'·':r'\textperiodcentered{}','θ':r'$\theta$','μ':r'$\mu$','Σ':r'$\Sigma$','λ':r'$\lambda$'}
    return ''.join(mapping.get(ch,ch) for ch in text)

def itemize(items): return '\\begin{itemize}\n'+''.join('\\item '+tex(v)+'\n' for v in items)+'\\end{itemize}\n'
def urltex(url, label): return r'\href{'+url+'}{'+tex(label)+'}'

preamble = r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,amssymb,graphicx,booktabs,longtable,array,xcolor}
\usepackage[margin=24mm]{geometry}
\usepackage{microtype,enumitem,fancyhdr}
\usepackage[colorlinks=true,linkcolor=teal,urlcolor=teal,breaklinks=true]{hyperref}
\definecolor{qtai}{HTML}{15343D}
\definecolor{teal}{HTML}{216963}
\setlength{\parindent}{0pt}
\setlength{\parskip}{.65em}
\setlength{\headheight}{14pt}
\setlist{nosep,leftmargin=*}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small QTAI / Quantum computing and hybrid algorithms}
\fancyfoot[L]{\small First iteration / December 2026}\fancyfoot[R]{\thepage}
\emergencystretch=2em
\begin{document}
'''
workbook = preamble+r'''\begin{titlepage}\color{qtai}\vspace*{20mm}
{\Large QTAI / Course 3}\par\vspace{15mm}
{\Huge\bfseries Quantum computing\\[3mm] and hybrid algorithms}\par\vspace{12mm}
{\Large From molecular energies to constrained optimization}\par\vspace{12mm}
{\large A three-day course for scientists and technical teams}\par
\vfill
{\large Morten Hjorth-Jensen}\par
FYS5419 / QuantumComputing / BookFYS5419\par
First iteration: 2 December 2026\par
Legal name: QTAI AS / Organization number: 938 918 422
\end{titlepage}
\tableofcontents\clearpage
\section*{How to use this workbook}\addcontentsline{toc}{section}{How to use this workbook}
'''+tex('Read the lessons alongside the five notebooks. Basic Python and linear algebra are expected. All reference results are local classical simulations; training uses exact expectations and finite-shot readout is reported separately. Exact reference energies refer to a stated finite model and sector.')+'\n\n'+tex('The complete package includes the shared Python module, Q# operations and data. Follow README.md before running the notebooks. No cloud credentials are needed. The H2 fixture avoids requiring quantum-chemistry software for the ordinary molecular lab.')+'\n'
workbook += '\\subsection*{Three-day route}\n'+itemize(['Day 1: circuits, Qiskit/QDK, and Hamiltonian mappings.','Day 2: VQE, molecular chemistry, and many-body models.','Day 3: QAOA, portfolio selection, and resources.','Each day: three 75-minute lessons, one 75-minute lab and a 30-minute capstone. Breaks and lunch are additional.'])
workbook += '\\subsection*{Conventions}\n'+itemize(['Qubit 0 is the leftmost factor in our NumPy states and Pauli strings. Qiskit labels are reversed explicitly.','Molecular energies are Hartree. Hubbard energies use t=1; pairing uses level spacing=1.','QUBO uses a symmetric matrix: off-diagonal entries contribute twice. QAOA minimizes the cost; MaxCut cost is minus cut.','The portfolio constraint fixes the number of selected equal-unit positions. Archival price data have no verified timestamps.'])
for i,m in enumerate(c.MODULES):
    workbook += '\\clearpage\\section{'+tex(m['title'])+'}\n\\textbf{Day '+str(m['day'])+' / 75 minutes.} '+tex(m['lead'])+'\n\\subsection*{Learning goals}\n'+itemize(m['outcomes'])
    for s in m['sections']:
        workbook += '\\subsection{'+tex(s['title'])+'}\n'+'\n\n'.join(tex(p) for p in s['paragraphs'])+'\n'
        if s['equation']:
            # Long Hubbard equation is split for page and slide widths.
            equation = s['equation'][1]
            if len(equation)>170: equation=equation.replace(r',\qquad ',r'\,,\quad ')
            workbook += '\\begin{equation*}\n'+equation+'\n\\end{equation*}\n'
    workbook += '\\subsection*{Exercises}\n'
    for j,e in enumerate(m['exercises']): workbook += '\\textbf{'+f'{i+1}.{j+1}'+'.} '+tex(e['question'])+'\n\n'
    workbook += '\\textbf{Takeaway.} '+tex(m['takeaway'])+'\n\n\\textbf{Companion:} \\texttt{'+tex(m['notebook'])+'}.\n\n\\textbf{Sources:} '+tex('; '.join(m['sources'])).replace('/',r'/\allowbreak{}')+'.\n'
workbook += '\\clearpage\\section{Executed reference results}\n'+tex('The table below uses actual local executions. VQE and exact reference use the same Hamiltonian and sector. Training used exact expectations. Optimizer status, all starts and all objective calls are retained in results/results.json.')+'\n\\begin{center}\\begin{tabular}{lrrr}\\toprule Model & Exact & VQE & Gap\\\\\\midrule\n'
for name,exact,vqe in energy_rows:
    workbook += f'{tex(name)} & {exact:.9f} & {vqe:.9f} & {vqe-exact:.3g}\\\\\n'
workbook += '\\bottomrule\\end{tabular}\\end{center}\n'
for name,caption in [('h2-convergence','H2 total-energy convergence for the best restart; exact within STO-3G.'),('many-body','Hubbard and pairing-model references. Pairing bars have a truncated vertical axis.'),('shot-scaling','Independent-Pauli sampling uncertainty after exact optimization; 200 repetitions.'),('portfolio-probabilities','Synthetic-portfolio feasibility and optimal-feasible probabilities; K=2 and A=0.3.')]:
    workbook += '\\begin{figure}[htbp]\\centering\\includegraphics[width=.95\\linewidth]{results/'+name+'.pdf}\\caption{'+tex(caption)+'}\\end{figure}\n'
workbook += '\\clearpage\\section{Worked exercise answers}\n'
for i,m in enumerate(c.MODULES):
    workbook += '\\subsection{'+tex(m['title'])+'}\n'
    for j,e in enumerate(m['exercises']): workbook += '\\textbf{'+f'{i+1}.{j+1}'+'.} '+tex(e['answer'])+'\n\n'
workbook += '\\clearpage\\section{Capstone and glossary}\n'+tex('Submit a one-page feasibility brief. Define the task, units, sector or constraints, classical baseline, quantum circuit, sampling budget, accuracy target, and a success and stopping rule. Explain what evidence the small teaching example does and does not provide.')+'\n'
glossary = {'Active space':'Chosen orbitals and electrons retained explicitly in a molecular model.','Ansatz':'A parameterized family of states; its restrictions can leave an irreducible energy error.','Exact sector reference':'An eigenvalue computed within the same finite model and conserved-quantity sector.','Shot':'One preparation and measurement repetition in a specified measurement setting.','QUBO':'Quadratic unconstrained binary optimization, including penalties used to encode constraints.','QAOA':'Quantum Approximate Optimization Algorithm; alternating cost and mixer evolution.','VQE':'Variational Quantum Eigensolver; a classical optimizer controls state preparation and energy estimation.','QDK':'Microsoft Quantum Development Kit; includes Q# and tools for quantum programs.','Seniority zero':'Configurations in which all occupied pairing levels contain pairs and no unpaired particles.','QPE':'Quantum phase estimation; an eigenphase readout conditioned on state overlap and controlled evolution.'}
for word,definition in glossary.items(): workbook += '\\textbf{'+tex(word)+'.} '+tex(definition)+'\n\n'
workbook += '\\section{Sources and reproduction}\n'+tex('See source-map.md for precise local sources, source-manifest.json for hashes, and README.md for environment and build instructions. The full source textbooks are not redistributed. Software documentation was checked on 2 December 2026.')+'\n\\begin{itemize}\n'
for key,description,url in c.REFERENCES:
    workbook += '\\item '+tex(description)+((' '+urltex(url,'Source')) if url else '')+'\n'
workbook += '\\end{itemize}\n\\end{document}\n'
(DL/'QTAI_hybrid_workbook.tex').write_text(workbook)

slides = r'''\documentclass[aspectratio=169,10pt]{beamer}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,amssymb,graphicx,booktabs}
\definecolor{qtai}{HTML}{15343D}\definecolor{teal}{HTML}{216963}
\setbeamercolor{normal text}{fg=qtai,bg=white}
\setbeamercolor{frametitle}{fg=qtai}\setbeamercolor{structure}{fg=teal}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}{\hspace{4mm}\scriptsize QTAI / Course 3\hfill\insertframenumber\hspace{4mm}\vspace{3mm}}
\setbeamersize{text margin left=9mm,text margin right=9mm}
\title{Quantum computing and hybrid algorithms}
\subtitle{Materials science, quantum chemistry and QAOA optimization}
\author{Morten Hjorth-Jensen / QTAI}\date{First iteration / 2 December 2026}
\begin{document}\begin{frame}\titlepage\end{frame}
'''
slides += '\\begin{frame}{Three days, two application tracks}\n'+itemize(['Day 1: circuits, Qiskit, Microsoft QDK and Hamiltonian mappings.','Day 2: VQE for H2, Hubbard and pairing models.','Day 3: QAOA, financial optimization models and resources.','Every application has a classical reference, an explicit convention and a measurable limitation.'])+'\\end{frame}\n'
for i,m in enumerate(c.MODULES):
    slides += '\\section{'+tex(m['title'])+'}\n\\begin{frame}{'+str(i+1)+'. '+tex(m['title'])+'}\n'+tex(m['lead'])+'\\medskip\n'+itemize(m['outcomes'])+'\\medskip\\footnotesize '+tex('Lab: '+m['notebook'])+'\n\\end{frame}\n'
    for s in m['sections']:
        bullets = [re.split(r'(?<=[.!?])\s+',p)[0] for p in s['paragraphs']]
        slides += '\\begin{frame}{'+tex(s['title'])+'}\n'+itemize(bullets)
        if s['equation']:
            equation = s['equation'][1]
            slides += '\\medskip\n\\[\\resizebox{.95\\linewidth}{!}{$\\displaystyle '+equation+'$}\\]\n' if len(equation)>150 else '\\medskip\n\\[ '+equation+' \\]\n'
        slides += '\\end{frame}\n'
    e = m['exercises'][1]
    slides += '\\begin{frame}{Discuss, calculate, check}\n'+tex(e['question'])+'\n\\medskip\\begin{block}{After discussion}\n'+tex(e['answer'])+'\n\\end{block}\n\\end{frame}\n'
for name,title in [('h2-convergence','H2: energies with the same basis and geometry'),('many-body','Many-body references and a restricted ansatz'),('shot-scaling','Finite-shot uncertainty is a separate error source'),('portfolio-probabilities','Portfolio feasibility and optimal-solution probability')]:
    slides += '\\begin{frame}{'+title+'}\\centering\\includegraphics[width=.89\\linewidth,height=.72\\textheight,keepaspectratio]{results/'+name+'.pdf}\\par\\scriptsize Executed local classical simulations; exact-expectation training.\\end{frame}\n'
slides += '\\begin{frame}{Defend a one-page feasibility brief}\n'+itemize(['Task, physical or decision model, units, sector or constraints.','Competitive classical reference and a useful accuracy target.','Circuit, parameter-selection budget, measurement settings and total shots.','What was tested; what remains assumed; what could fail.','Success criterion, stopping rule and the next uncertainty to resolve.'])+'\\end{frame}\n'
slides += '\\begin{frame}{Sources and next steps}\\small\n'+itemize(['FYS5419: quantum foundations, VQE, Jordan-Wigner and QAOA.','QuantumComputing: chapters 2-8 and Appendix A / companion notebook.','BookFYS5419: chapter 10, QAOA and portfolio examples.','Peruzzo et al. (2013/2014); Farhi, Goldstone and Gutmann (2014).','Official Qiskit, QDK and Qiskit Nature documentation; tested versions in results.json.','Full derivations, all 27 worked answers and provenance are in the workbook and package.'])+'\\end{frame}\n\\end{document}\n'
(DL/'QTAI_hybrid_slides.tex').write_text(slides)
print('Built 14 course pages, workbook and Beamer sources, and portable program/data files.')
