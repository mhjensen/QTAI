#!/usr/bin/env python3
"""Build QTAI course 4 from authored content and measured experiment outputs."""
from pathlib import Path
import html, importlib.util, json, shutil, statistics, re

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'doc/courses/exploring-qml'; OUT=ROOT/'doc/web/courses/exploring-qml'; DL=OUT/'downloads'; FIG=OUT/'figures'
for p in [OUT,DL,FIG]: p.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('qml_content',SRC/'content.py'); c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
r=json.loads((SRC/'results/results.json').read_text()); esc=html.escape
for p in (SRC/'results').glob('*.svg'):
 shutil.copy2(p,FIG/p.name); shutil.copy2(p,DL/p.name)
for p in (SRC/'results').glob('*.pdf'): shutil.copy2(p,DL/p.name)
for name in ['results.json','mnist_3_8.npz','cnn-splits.npz']: shutil.copy2(SRC/'results'/name,DL/name)

def ul(xs): return '<ul>'+''.join('<li>'+esc(x)+'</li>' for x in xs)+'</ul>'
def frame(title,body,lab=False):
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | QTAI</title><meta name="description" content="Explore quantum machine learning through classical MNIST baselines, quantum kernels and trainable circuits. A critical two-day course with measured experiments."><link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="course.css">{'<script src="lab.js" defer></script>' if lab else ''}</head><body><a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap header-row"><a class="brand" href="../../index.html#home">QTAI<span>Quantum technologies &amp;<br>Artificial Intelligence</span></a><nav aria-label="Course navigation"><a href="../../index.html#courses">All courses</a><a href="index.html">Overview</a><a href="results.html">Measured results</a><a href="lab.html">Interactive lab</a><a href="index.html#downloads">Downloads</a></nav></div></header><main id="main">{body}</main><footer class="footer"><div class="wrap"><p><strong>QTAI</strong> · Morten Hjorth-Jensen · First iteration · {c.DATE}</p><p>Adapted from FYS-STK4155, FYS5429 and FYS5419. An independent QTAI course.</p><nav aria-label="Footer"><a href="sources.html">Sources and evidence</a><a href="../quantum-introduction/index.html">Quantum foundations course</a><a href="../../privacy.html">Privacy</a></nav></div></footer></body></html>'''

def source_links(m):
 return '<ul>'+''.join(f'<li><a href="{c.TEACHING[k][1]}">{esc(c.TEACHING[k][0])}</a></li>' for k in m['sources'])+'</ul>'
def refs(m): return '<p>Research connections: '+', '.join(f'<a href="sources.html#{x}">{x}</a>' for x in m['refs'])+'.</p>'
def text_html(s):
 s=esc(s)
 return re.sub(r'\[(B\d+|D\d+)\]',r'<a href="sources.html#\1">[\1]</a>',s)

for i,m in enumerate(c.MODULES):
 nav=''.join(f'<a href="{n["id"]}.html" '+('aria-current="page"' if n==m else '')+f'>{j+1}. {esc(n["title"])}</a>' for j,n in enumerate(c.MODULES))
 sections=''
 for s in m['sections']:
  sections+='<section class="lesson-section"><h2>'+esc(s['title'])+'</h2>'+''.join('<p>'+text_html(p)+'</p>' for p in s['paragraphs'])
  if s['equation']: sections+='<div class="equation">'+esc(s['equation'][0])+'</div>'
  sections+='</section>'
 ex=''.join(f'<article class="exercise"><h3>Exercise {i+1}.{j+1}</h3><p>{esc(e["question"])}</p><details><summary>Show worked answer</summary><p>{esc(e["answer"])}</p></details></article>' for j,e in enumerate(m['exercises']))
 prev='index.html' if i==0 else c.MODULES[i-1]['id']+'.html'; nxt='index.html#capstone' if i==7 else c.MODULES[i+1]['id']+'.html'
 body=f'<div class="wrap lesson-layout"><aside class="lesson-nav"><p class="eyebrow">Learning path</p><nav aria-label="Modules">{nav}</nav><a href="downloads/QTAI_QML_workbook.pdf">Workbook PDF</a></aside><article class="lesson"><p class="eyebrow">Module {i+1} · 75 minutes with activities</p><h1>{esc(m["title"])}</h1><p class="lead">{esc(m["lead"])}</p><div class="outcomes"><h2>By the end</h2>{ul(m["outcomes"])}</div>{sections}<div class="takeaway">{esc(m["takeaway"])}</div><section><h2>Try and discuss</h2>{ex}</section><div class="callout"><a href="results.html">Inspect the measured experiments</a> · <a href="lab.html">Explore the interactive models</a></div><section class="reading"><h2>Connection to your courses</h2>{source_links(m)}{refs(m)}</section><nav class="page-turn" aria-label="Lesson sequence"><a href="{prev}">Previous</a><a class="button" href="{nxt}">{"Capstone" if i==7 else "Next module"}</a></nav></article></div>'
 (OUT/(m['id']+'.html')).write_text(frame(m['title'],body))

agenda='<div class="table-scroll"><table><caption>Two-day teaching plan; 11 hours of teaching and activities</caption><thead><tr><th scope="col">Day</th><th scope="col">Time</th><th scope="col">Session</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{d}</th><td>{t}</td><td>{esc(s)}</td></tr>' for d,t,s in c.AGENDA)+'</tbody></table></div>'
cards=''.join(f'<a class="module-card" href="{m["id"]}.html"><span class="eyebrow">Module {i+1} · 75 min</span><h3>{esc(m["title"])}</h3><p>{esc(m["lead"])}</p><span class="card-action">Read the lesson</span></a>' for i,m in enumerate(c.MODULES))
downloads=[('QTAI_QML_workbook.pdf','Learner workbook','Eight lessons, 24 exercises, worked answers and glossary.'),('QTAI_QML_slides.pdf','Teaching slides','Classroom prompts, results, activities and mathematical backup.'),('QTAI_QML_teaching_package.zip','Complete teaching package','PDFs, editable LaTeX, three notebooks, Python, data subset and measured results. Extract before using the notebooks.'),('01_classical_mnist.ipynb','Notebook 1: classical CNN','Inspect the full ten-class run and optionally retrain it.'),('02_quantum_kernels.ipynb','Notebook 2: quantum kernels','Reproduce the matched kernel experiment on the bundled MNIST subset.'),('03_variational_qml.ipynb','Notebook 3: trainable circuits','Train a small VQC and verify its gradients and measurement model.'),('instructor-guide.md','Instructor guide','Timing, facilitation, diagnostic questions and capstone rubric.'),('results.json','Measured results','Actual predictions, timings, histories, configurations and environment.')]
download_html=''.join(f'<a class="download-card" href="downloads/{file}" download><h3>{title}</h3><p>{desc}</p><span class="card-action">Download</span></a>' for file,title,desc in downloads)
capstone=['Define the input, desired output and useful metric.','Name a competitive classical or measurement-protocol baseline.','Specify the quantum component and its proposed mechanism.','Fix splits, preprocessing and a fair model-selection budget.','Estimate total resources and state what the estimate excludes.','Give a success criterion, a stopping rule and the next uncertainty to resolve.']
body=f'''<section class="course-hero"><div class="wrap hero-grid"><div><p class="eyebrow">QTAI learning · Course 4</p><h1>Exploring <em>quantum machine learning</em></h1><p class="lead">{c.SUMMARY}</p><p>A two-day introduction for technical teams and curious scientists. Build on classical image learning, then examine quantum kernels, trainable circuits and the evidence for useful advantages.</p><div class="actions"><a class="button" href="01-why-qml.html">Start the course</a><a href="#downloads">Get the material</a></div></div><figure><img src="figures/mnist-examples.svg" alt="Twelve real handwritten threes and eights from the held-out MNIST subset"><figcaption>One familiar dataset. Several carefully separated questions.</figcaption></figure></div></section>
<div class="facts"><div class="wrap"><span><strong>2 days</strong>Eight lessons + feasibility brief</span><span><strong>Classical ML first</strong>CNN, kernel and small neural baselines</span><span><strong>Measured examples</strong>All quantum experiments are simulations</span></div></div>
<section class="wrap block intro-grid"><div><p class="eyebrow">Your starting point</p><h2>Interested, with a critical mind.</h2><p>No previous QML implementation is needed. Basic familiarity with supervised learning is helpful; introductory quantum concepts are explained in module 3. Python and linear algebra are useful for the optional notebooks. Participants can follow the core lessons and browser activities without installing anything.</p><p>The material connects your FYS-STK4155 and FYS5429 CNN teaching with FYS5419 kernels and variational circuits. For a slower quantum introduction, begin with <a href="../quantum-introduction/index.html">course 1</a>.</p></div><div class="outcomes"><h2>What you will learn</h2>{ul(['Explain why quantum learning is scientifically interesting.','Describe encoding, quantum kernels, variational circuits and their costs.','Interpret a classical CNN and a matched small quantum experiment.','Distinguish quantum-state learning from learning classical images.','Read contemporary claims critically and plan a credible next test.'])}</div></section>
<section class="wrap block" id="modules"><p class="eyebrow">Learning path</p><h2>From a useful baseline to a testable promise.</h2><div class="module-grid">{cards}</div></section>
<section class="lab-banner"><div class="wrap"><div><p class="eyebrow">Actual executions, stated limits</p><h2>Inspect the results.</h2><p>See the ten-digit CNN, the matched 3-versus-8 comparison and the readout-noise study. Task definitions and preprocessing stay beside the scores.</p></div><a class="button light" href="results.html">Read the experiment report</a></div></section>
<section class="wrap block" id="downloads"><p class="eyebrow">Take it with you</p><h2>Notes, slides and reproducible experiments.</h2><p>Use the complete package for the notebooks: they share a Python module, a small MNIST subset and result files. The full CNN experiment can load your existing MNIST copy or download the standard dataset.</p><div class="download-grid">{download_html}</div><p>Editable <a href="downloads/QTAI_QML_workbook.tex" download>workbook LaTeX</a> and <a href="downloads/QTAI_QML_slides.tex" download>slides LaTeX</a>; <a href="downloads/qml_experiments.py" download>Python implementation</a>; <a href="downloads/requirements.txt" download>requirements</a>; <a href="downloads/source-map.md">source map</a>.</p></section>
<section class="wrap block" id="schedule"><h2>A day-by-day route.</h2>{agenda}</section><section class="capstone" id="capstone"><div class="wrap narrow"><p class="eyebrow">Capstone · 30 minutes each day</p><h2>Defend a one-page feasibility brief.</h2>{ul(capstone)}<p>On day 1, choose the task and baseline. On day 2, exchange briefs, challenge assumptions and revise the decision rule. Use <a href="downloads/instructor-guide.md">the formative rubric</a>.</p></div></section><section class="wrap block"><h2>A dated, inspectable evidence base.</h2><p>Selected primary literature checked on {c.DATE}. This first iteration distinguishes established theory, simulation, hardware feasibility and practical advantage.</p><a href="sources.html">Read the sources and their limits</a> · <a href="lab.html">Open the interactive lab</a></section>'''
(OUT/'index.html').write_text(frame(c.TITLE,body))

def acc_stats(runs):
 vals=[x['test_accuracy'] for x in runs];return f'{100*statistics.mean(vals):.2f}%', f'{100*statistics.stdev(vals):.2f} pp'
def rows_html():
 s=''
 for m in r['matched']['models']:
  variation=f'{100*m.get("test_seed_sd",0):.2f} pp (3 seeds)' if 'runs' in m else 'One deterministic fitted model'
  features='Original 28x28 pixels' if m['name'].startswith('CNN') else 'Same four PCA angles'
  s+=f'<tr><th scope="row">{esc(m["name"])}</th><td>{100*m["test_accuracy"]:.2f}%</td><td>{variation}</td><td>{features}</td></tr>'
 return s
cnn_mean,cnn_sd=acc_stats(r['cnn']['runs'])
results_intro='The ten-class and binary results answer different questions. Their accuracy values must not be treated as a single leaderboard. Seed standard deviations describe initialisation variability on one split, not confidence intervals over new datasets.'
binary_table='<div class="table-scroll"><table><caption>MNIST 3 versus 8: 600 training / 200 validation / 1,000 test images, balanced</caption><thead><tr><th scope="col">Model</th><th scope="col">Test accuracy</th><th scope="col">Variation</th><th scope="col">Input</th></tr></thead><tbody>'+rows_html()+'</tbody></table></div>'
cnn_rows=''.join(f'<tr><th scope="row">{x["seed"]}</th><td>{100*x["test_accuracy"]:.2f}%</td><td>{x["best_epoch"]}</td><td>{x["fit_and_selection_seconds"]:.1f} s</td><td>{x["inference_seconds"]:.2f} s</td></tr>' for x in r['cnn']['runs'])
body=f'''<section class="wrap block narrow"><p class="eyebrow">Measured teaching experiments · {c.DATE}</p><h1>Results with the assumptions attached.</h1><p class="lead">{results_intro}</p><div class="callout"><strong>Execution:</strong> all models ran on a classical CPU. Quantum circuits used exact state vectors. The later shot study samples a stated readout model. No quantum processor was used, and no quantum speedup is claimed.</div></section><section class="wrap block"><h2>Ten-class CNN: the practical reference.</h2><p>50,000 training, 10,000 validation and the official 10,000-image test set. Original 28x28 images; five epochs; lowest validation-loss checkpoint. Mean test accuracy: <strong>{cnn_mean}</strong>; sample standard deviation across seeds: {cnn_sd}. Trainable parameters: {r['cnn']['runs'][0]['parameters']:,}.</p><div class="table-scroll"><table><caption>Three predeclared CNN initialisations</caption><thead><tr><th>Seed</th><th>Test accuracy</th><th>Chosen epoch</th><th>Train + validation</th><th>Test inference</th></tr></thead><tbody>{cnn_rows}</tbody></table></div><figure><img src="figures/cnn-learning.svg" alt="Validation learning curves for three CNN initialisation seeds"><figcaption>Validation selects a checkpoint. Test labels do not select an epoch.</figcaption></figure></section>
<section class="wrap block"><h2>A smaller, matched question.</h2><p>PCA and feature scaling are fitted on the 600 training images only. The four retained PCs explain {100*sum(r['matched']['explained_variance_ratio']):.1f}% of training-pixel variance; variance retention is not a measure of retained label information. All feature-based models receive the same bounded angles. The binary CNN retains the raw pixels of the same examples.</p>{binary_table}<figure><img src="figures/matched-results.svg" alt="Measured accuracy of classical and quantum models on the binary MNIST task"><figcaption>Neural entries report the mean of three initialisations. SVM entries use the best validation choice from nine configurations.</figcaption></figure><div class="callout"><h3>What this run says</h3><p>The raw-image binary CNN performs strongly. The product, entangled and RBF kernels have similar accuracy on this split, separated by only a few test images. The best of these three is the product kernel, which has an explicit classical formula. Compression, encoding and circuit restrictions materially shape the result. The small variational models are teaching architectures with fixed training budgets; their scores are not the best achievable QML performance.</p><p>A CPU simulation timing cannot be relabelled as QPU runtime. To assess hardware cost, include all circuit repetitions, state preparation, validation, inference, mitigation and classical work.</p></div></section>
<section class="wrap block"><h2>Finite shots and readout errors.</h2><p>Keep the first predeclared entangled VQC seed fixed. Sample joint four-bit outcomes from its saved state probabilities, then apply an independent readout-bit-flip model. All four Z expectations are obtained from the same shots. Repeat each setting 30 times; error bars are the standard deviation over those sampling repetitions.</p><figure><img src="figures/shots-readout.svg" alt="Accuracy versus shots for three simulated readout-error probabilities"><figcaption>This is inference sensitivity to sampling and readout errors. It excludes gate noise, drift, training noise and error mitigation; more shots do not remove systematic readout bias.</figcaption></figure></section>
<section class="wrap block narrow"><h2>Reproduce and challenge.</h2>{ul(['Keep the official test split untouched while choosing settings.','Repeat with additional split seeds before interpreting small gaps.','Compare a quantum component with a classical replacement on the same features.','Record improvements in accuracy separately from improvements in runtime or experimental samples.'])}<p><a href="downloads/results.json">Download the full result record</a>, <a href="downloads/mnist_3_8.npz" download>the exact small data split</a>, or <a href="index.html#downloads">the notebooks and Python</a>.</p><p>Runtime: Python {r['environment']['python']}; PyTorch {r['environment']['torch']}; NumPy {r['environment']['numpy']}; four CPU threads. Timings include each model’s documented fit and selection boundaries, exclude dataset download and installation, and are machine-specific.</p></section>'''
(OUT/'results.html').write_text(frame('Measured MNIST experiments',body))

sources_body='<section class="wrap block narrow"><p class="eyebrow">Evidence snapshot · '+c.DATE+'</p><h1>Sources, scope and interpretation.</h1><p>Primary research supports the scientific discussion. These selected readings do not constitute an exhaustive review; each result must be read with its input-access, model and resource assumptions. Course comparisons are our own executed teaching experiments.</p><h2>Your teaching foundations</h2><ul>'+''.join(f'<li><a href="{url}">{esc(title)}</a></li>' for title,url in c.TEACHING.values())+'</ul><h2>Research and data</h2>'
for key,title,url,note in c.REFERENCES:
 sources_body+=f'<article id="{key}" class="reading"><h3>{key} · {esc(title)}</h3><p>{esc(note)}</p><a href="{url}">Read the source</a></article>'
sources_body+='<h2>How the material was adapted</h2><p>The CNN workflow follows the classical courses. Quantum kernel and variational-circuit examples follow the FYS5419 themes; the MNIST comparison and its split, ablations and resource accounting are new. Explanations have been rewritten for this course. We distinguish linear gates from nonlinear dependence on classical inputs and avoid presenting state-space size or parameter count as a performance guarantee.</p><p><a href="downloads/source-map.md">Read the detailed source map and reproduction notes</a>.</p></section>'
(OUT/'sources.html').write_text(frame('Sources and evidence',sources_body))

lab_body='''<section class="wrap block narrow"><p class="eyebrow">Interactive lab</p><h1>Change an assumption.<br><em>Watch its consequences.</em></h1><p>These are mathematical models, not live quantum hardware. Controls run locally and store no answers. The measured MNIST results are on a separate page.</p><noscript><p>JavaScript is required for these controls. The same equations and worked examples are available in the workbook.</p></noscript>
<section class="experiment" id="overlap"><h2>One qubit, a nonlinear similarity.</h2><p>RY angle encoding gives K(a,b)=cos²[r(a-b)/2], where r is the number of repeated rotations. No entanglement is present.</p><label for="angle-a">First angle a <output id="angle-a-label"></output></label><input id="angle-a" type="range" min="-180" max="180" value="0"><label for="angle-b">Second angle b <output id="angle-b-label"></output></label><input id="angle-b" type="range" min="-180" max="180" value="90"><label for="repeats">Repeated encodings</label><select id="repeats"><option value="1">One rotation</option><option value="2">Two rotations</option><option value="3">Three rotations</option></select><div class="readout" role="status"><p>Exact fidelity kernel</p><strong id="overlap-value"></strong><div class="bar"><span id="overlap-bar"></span></div></div><p>Predict when the states are identical up to global phase. A more rapidly varying kernel is not automatically a better learning model.</p></section>
<section class="experiment" id="resources"><h2>Count the state preparations.</h2><label for="workload">Workload</label><select id="workload"><option value="kernel">Training kernel: N(N-1)/2 pairs</option><option value="gradient">One parameter-shift update: 2PB settings</option><option value="patches">Image patches: 196 patches per image</option></select><label for="examples">Training examples / images N</label><input id="examples" type="number" min="2" max="100000" step="1" value="600"><label for="parameters">Independent circuit parameters P</label><input id="parameters" type="number" min="1" max="1000" step="1" value="12"><label for="batch">Batch size B</label><input id="batch" type="number" min="1" max="10000" step="1" value="32"><label for="shots">Shots per setting</label><select id="shots"><option>128</option><option>512</option><option selected>1024</option><option>4096</option><option>10000</option></select><div class="readout" role="status"><p>Estimated preparations</p><strong id="resource-value"></strong><p id="resource-note"></p></div><p>One measurement setting is assumed. These counts omit scheduling, classical work, mitigations and other costs. They are not wall-clock estimates.</p></section>
<section class="experiment" id="precision"><h2>More shots, or less bias?</h2><p>For one Pauli expectation z, independent readout flips with probability e produce mean (1-2e)z. We show the sampling error around that biased mean.</p><label for="expectation">True expectation z <output id="expectation-label"></output></label><input id="expectation" type="range" min="-1" max="1" step="0.01" value="0.6"><label for="flip">Readout flip probability <output id="flip-label"></output></label><input id="flip" type="range" min="0" max="0.3" step="0.01" value="0.05"><label for="precision-shots">Shots</label><select id="precision-shots"><option>32</option><option>128</option><option selected>1024</option><option>10000</option></select><div class="readout" role="status"><p>Observed mean and one-standard-error uncertainty</p><strong id="precision-value"></strong><p id="bias-value"></p></div><p>Repeated measurements narrow uncertainty but do not remove the bias in this model. The full MNIST readout study samples correlated four-bit outcomes.</p></section><p><a href="results.html">Inspect the measured MNIST experiments</a> · <a href="index.html">Course overview</a></p></section>'''
(OUT/'lab.html').write_text(frame('Interactive QML lab',lab_body,True))

def tex(s):
 mapping={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','–':'--','—':'---','’':"'",'“':'``','”':"''",'·':r'\textperiodcentered{}'}
 return ''.join(mapping.get(ch,ch) for ch in s)
def tlist(xs): return '\\begin{itemize}\n'+''.join('\\item '+tex(x)+'\n' for x in xs)+'\\end{itemize}\n'
def figure_tex(name,caption,width='.90'):
 return '\\begin{center}\\includegraphics[width='+width+'\\linewidth]{'+name+'}\\par\\small '+tex(caption)+'\\end{center}\n'
def equation_tex(eq):return '{\\small\\['+eq[1]+'\\]}\n'

wb=r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern,amsmath,amssymb,booktabs,longtable,enumitem,xcolor,fancyhdr,graphicx}
\usepackage[margin=23mm]{geometry}\usepackage[colorlinks=true,linkcolor=teal,urlcolor=teal,breaklinks=true]{hyperref}
\definecolor{teal}{HTML}{216963}\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setcounter{tocdepth}{1}
\setlist[itemize]{itemsep=3pt,topsep=4pt,leftmargin=*}\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small QTAI | Exploring quantum machine learning}\fancyhead[R]{\small Workbook}\fancyfoot[C]{\thepage}\setlength{\headheight}{14pt}\emergencystretch=3em
\begin{document}\begin{titlepage}\vspace*{18mm}{\Large\color{teal}QTAI learning | Course 4}\par\vspace{14mm}
{\Huge\bfseries Exploring quantum machine learning\par}\vspace{10mm}{\Large Understand the models. Test the promises.\par Keep the classical baseline.\par}\vspace{10mm}
{\large Learner workbook\par Morten Hjorth-Jensen\par First iteration: 2 December 2026\par}\vspace{8mm}
Based on FYS-STK4155, FYS5429 and FYS5419. Eight lessons, 24 exercises with worked answers, actual MNIST experiments, optional notebooks and a feasibility capstone.\par
\vfill\textbf{Two complementary routes}\par
Read the lessons and try the browser models without installing software. For the computational route, extract the teaching package and work through the three notebooks. Basic supervised learning is helpful; linear algebra and Python are optional extensions.\par
All quantum experiments in this package are classical simulations. Published quantum-hardware research is discussed separately. An independent QTAI course; no university accreditation is implied.
\end{titlepage}\tableofcontents\clearpage
\section*{How to use the course}\addcontentsline{toc}{section}{How to use the course}
The two days contain 11 hours of teaching and activities, plus 75 minutes of breaks per day. Each module includes explanation, prediction, experiments and discussion. Try the exercises before consulting the answer section. The core question is always: what mechanism could help this task, and what would count as convincing evidence?\par
'''
wb+='\\begin{longtable}{@{}p{15mm}p{27mm}p{110mm}@{}}\\toprule Day & Time & Session\\\\\\midrule\n'+''.join(tex(d)+' & '+tex(t)+' & '+tex(s)+r'\\'+'\n' for d,t,s in c.AGENDA)+'\\bottomrule\\end{longtable}\n'
for i,m in enumerate(c.MODULES):
 wb+='\\clearpage\\section{'+tex(m['title'])+'}\n\\textit{'+tex(m['lead'])+'}\\par\n\\subsection*{Learning outcomes}\n'+tlist(m['outcomes'])
 for s in m['sections']:
  wb+='\\subsection{'+tex(s['title'])+'}\n'+'\n\n'.join(tex(p) for p in s['paragraphs'])+'\n'
  if s['equation']:wb+=equation_tex(s['equation'])
 wb+='\\begin{quote}\\color{teal}\\textbf{Keep this idea:} '+tex(m['takeaway'])+'\\end{quote}\n\\subsection*{Check your understanding}\n'
 for j,e in enumerate(m['exercises']):wb+='\\textbf{Exercise '+f'{i+1}.{j+1}'+'.} '+tex(e['question'])+'\\par\\vspace{3mm}\n'
 wb+='\\subsection*{Teaching connections}\n'+''.join('\\href{'+c.TEACHING[k][1]+'}{'+tex(c.TEACHING[k][0])+'}\\par\n' for k in m['sources'])+'Research connections: '+', '.join(m['refs'])+'. See the annotated evidence list.\n'
 if i==1:wb+=figure_tex('cnn-learning.pdf','Actual CNN validation histories, three initialisations.')
 if i==2:wb+=figure_tex('mnist-examples.pdf','Examples from the exact held-out binary MNIST split.')

wb+='\\clearpage\\section{Measured experiment report}\n'+tex(results_intro)+'\n\\subsection{Ten-class CNN}\n'
wb+=tex(f'Mean test accuracy {cnn_mean}; seed standard deviation {cnn_sd}. 50,000 training, 10,000 validation and 10,000 test images; five epochs; {r["cnn"]["runs"][0]["parameters"]:,} parameters. All runs used a CPU.')+'\n'
wb+='\\begin{center}\\begin{tabular}{rrrrr}\\toprule Seed & Test accuracy & Best epoch & Fit + validation & Test time\\\\\\midrule\n'
for x in r['cnn']['runs']:wb+=f'{x["seed"]} & {100*x["test_accuracy"]:.2f}\\% & {x["best_epoch"]} & {x["fit_and_selection_seconds"]:.1f} s & {x["inference_seconds"]:.2f} s'+r'\\'+'\n'
wb+='\\bottomrule\\end{tabular}\\end{center}\n\\subsection{Matched binary comparison}\n600 training, 200 validation and 1,000 test images. Every partition is balanced. Feature models share four training-fitted PCA angles; the binary CNN keeps the raw pixels.\n'
wb+='\\begin{longtable}{@{}p{54mm}p{25mm}p{71mm}@{}}\\toprule Model & Accuracy & Variation / representation\\\\\\midrule\n'
for m in r['matched']['models']:
 note=f'Seed SD {100*m.get("test_seed_sd",0):.2f} pp; '+('raw pixels' if m['name'].startswith('CNN') else 'four features') if 'runs' in m else 'One fitted SVM; four features'
 wb+=tex(m['name'])+' & '+f'{100*m["test_accuracy"]:.2f}\\%'+' & '+tex(note)+r'\\'+'\n'
wb+='\\bottomrule\\end{longtable}\n'+figure_tex('matched-results.pdf','Measured binary-task results. These are not ten-class scores.')
wb+='The product, entangled and RBF kernels have similar accuracy on this split, separated by only a few test images. The best of these three is the product kernel, which has an explicit classical formula. The small VQCs use constrained teaching architectures and fixed budgets; this is not a best-achievable-QML benchmark. No runtime or accuracy quantum advantage follows from these results.\\par\n'
wb+='\\subsection{Shots and readout}\nThe trained entangled VQC for the first predeclared seed is fixed. Joint four-bit outcomes are sampled, with independent readout flips on each bit. All Z expectations use the same outcomes. Each setting is repeated 30 times. No gate noise, training noise, mitigation or hardware execution is included.\n'+figure_tex('shots-readout.pdf','Error bars show sampling-run standard deviations, not training or dataset uncertainty.')
wb+='\\subsection{Reproducibility and limits}\n'+tex('The accompanying results.json records versions, all configurations, validation histories, predictions and timings. The small NPZ contains the image subsets, original split indices, PCA parameters and transformed inputs. CPU timings omit installation and data acquisition; they cannot be used as QPU timings. Seeds share one split and do not establish uncertainty across datasets.')+'\n'
wb+='\\clearpage\\section{Feasibility capstone}\n'+tlist(capstone)+'Day 1: draft the task and baseline. Day 2: present the brief, challenge another group, and revise. Use the five-part formative rubric in the instructor guide.\n'
wb+='\\clearpage\\section{Worked answers}\n'
for i,m in enumerate(c.MODULES):
 wb+='\\subsection*{Module '+str(i+1)+'}\n'
 for j,e in enumerate(m['exercises']):wb+='\\textbf{'+f'{i+1}.{j+1}'+'} '+tex(e['answer'])+'\\par\n'
wb+='\\clearpage\\section{Glossary}\n'+''.join('\\textbf{'+tex(t)+'} '+tex(d)+'\\par\n' for t,d in c.GLOSSARY)
wb+='\\clearpage\\section{Evidence snapshot and further reading}\nSelected primary sources checked on 2 December 2026. This is a teaching snapshot, not an exhaustive review.\n'
for key,title,url,note in c.REFERENCES:wb+='\\subsection*{'+key+'}\n'+tex(title)+'\\par\n'+tex(note)+'\\par\\href{'+url+'}{Read the source}\\par\n'
wb+='\\end{document}\n'
(DL/'QTAI_QML_workbook.tex').write_text(wb)

sl=r'''\documentclass[aspectratio=169,11pt]{beamer}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern,amsmath,amssymb,graphicx,booktabs,tikz}
\definecolor{ink}{HTML}{15343D}\definecolor{accent}{HTML}{216963}
\setbeamercolor{normal text}{fg=ink,bg=white}\setbeamercolor{frametitle}{fg=ink}\setbeamercolor{structure}{fg=accent}\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}{\hspace{5mm}\scriptsize QTAI | Exploring quantum machine learning\hfill\insertframenumber\hspace{5mm}\vspace{3mm}}
\setbeamersize{text margin left=9mm,text margin right=9mm}
\title{Exploring quantum machine learning}\subtitle{Understand the models. Test the promises. Keep the classical baseline.}\author{Morten Hjorth-Jensen | QTAI}\date{First iteration | 2 December 2026}
\begin{document}\begin{frame}\titlepage\end{frame}
'''
def slide(title,points,extra=''):
 return '\\begin{frame}{'+tex(title)+'}\n'+tlist(points)+extra+'\\end{frame}\n'
sl+=slide('What should participants leave with?',['A clear account of encodings, kernels and trainable circuits.','A practical classical baseline and a fair small-model comparison.','A distinction between quantum-data opportunities and classical-image claims.','A research question with a resource budget and stopping rule.'])
sl+=slide('Two days, one connected example',['Day 1: motivation, classical MNIST, encoding and quantum kernels.','Day 2: trainable circuits, quantum data, evidence and decisions.','Core route: explanations, results and browser models.','Optional route: three notebooks and editable Python.'])
for i,m in enumerate(c.MODULES):
 sl+='\\section{'+tex(m['title'])+'}\n'+slide(f'Module {i+1}: '+m['title'],m['outcomes'])
 for s in m['sections']:
  sl+=slide(s['title'],s['slides'],equation_tex(s['equation']) if s['equation'] else '')
 sl+=slide('Discuss before revealing the answer',[m['exercises'][0]['question'],'Work in pairs, explain the assumptions, then compare with the workbook.'])
 if i==1:
  sl+=slide('Actual ten-class MNIST run',[f'Mean accuracy: {cnn_mean}; seed SD: {cnn_sd}.','50,000 training / 10,000 validation / 10,000 held-out test.','Five epochs; checkpoint selected by validation loss.','Compact teaching CNN, not a state-of-the-art optimisation campaign.'])
  sl+='\\begin{frame}{Classical learning curves}\\centering\\includegraphics[height=.76\\textheight]{cnn-learning.pdf}\\end{frame}\n'
 if i==3:sl+='\\begin{frame}{Matched binary experiment}\\centering\\includegraphics[height=.77\\textheight]{matched-results.pdf}\\end{frame}\n'
 if i==4:sl+='\\begin{frame}{Inference with shots and readout errors}\\centering\\includegraphics[height=.76\\textheight]{shots-readout.pdf}\\end{frame}\n'
sl+=slide('Capstone: defend a feasibility brief',capstone)
sl+=slide('Exit questions',['Why does a large Hilbert space not guarantee useful learning?','What does a fair hybrid-model ablation hold fixed?','When does quantum access change the learning problem?','What would make you revise the classical-first decision?'])
sl+=slide('Selected evidence and its scope',['B1: Bowles et al. (2024), small-model benchmarking.','B3: Huang et al. (2022), learning from quantum experiments.','B4: Cong et al. (2019), quantum-state QCNNs.','B7-B8: recent theoretical and hardware cases; read their assumptions.'],r'\small Full titles, links and limits are in the workbook and sources page.\par')
sl+='\\appendix\n'+slide('Mathematical backup: a kernel with no entanglement',['For one RY encoding the fidelity is a squared cosine.','For independent wires the overlaps multiply.','Our two repeated rotations double the angle; no quantum device is needed to evaluate this product.'],r'\[K(a,b)=\prod_{j=1}^{4}\cos^2(a_j-b_j).\]')
sl+=slide('Mathematical backup: resource accounting',['Kernel construction: distinct off-diagonal pairs times shots.','Parameter shift: two shifted expectations per independent circuit parameter and example.','Readout heads are classical; shared commuting observables can use the same shots.'],r'\[N_{\rm shots}^{\rm kernel}=\frac{N(N-1)}2S,\quad N_{\rm shots}^{\rm grad}=2PBS.\]')
sl+='\\end{document}\n'
sl=sl.replace('\\begin{itemize}\n','\\begin{itemize}\\setlength{\\itemsep}{.65em}\n')
(DL/'QTAI_QML_slides.tex').write_text(sl)

guide='''# Instructor guide: Exploring quantum machine learning

Morten Hjorth-Jensen / QTAI. First iteration: 2 December 2026.

## Audience and format

Two days for technical teams and scientists. Basic supervised learning is helpful. Quantum basics are introduced in module 3. Keep linear algebra and Python optional: the measured results, browser models and workbook form a complete non-coding route. This is an independent course without university credit.

Each 75-minute module: 25 minutes explanation, 10 minutes predictions, 25 minutes demonstration or paired exercises, 10 minutes discussion, 5 minutes recap. For a coding group, move mathematical explanations into the workbook and give more time to the notebooks. The two 30-minute capstone sessions complete 11 hours of activities.

## Before teaching

Extract the complete teaching ZIP. Open the PDFs and the executed notebooks. Use a Python environment with requirements.txt for reruns. The binary NPZ and saved results work offline; full CNN retraining needs the standard MNIST NPZ (downloaded by the script if absent). Do not require quantum-cloud accounts.

The CNN notebook initially analyses an already executed benchmark and exposes an explicit retraining switch. The other notebooks execute small matched calculations. The website contains static results; changing a browser slider does not retrain an MNIST model.

## Diagnostic questions

What does a classifier learn from labels? Which split chooses hyperparameters? Does a qubit measurement reveal all amplitudes? Does a smaller parameter count prove a faster model? Record answers and revisit them on day 2.

## Module activities

1. Sort statements into a hypothesis, simulation, hardware result or practical advantage. Ask what data access each assumes.
2. Follow tensor dimensions through the CNN. Inspect its validation curve and confusion matrix. Discuss the untested distribution shift from MNIST to real users.
3. Inspect the bundled digit images, PCA reconstruction and training-only transform. Predict an RY overlap using the browser lab.
4. Reproduce linear, RBF, product and entangled kernels. Derive why a shared final unitary cancels from overlaps. Count shots before discussing feasibility.
5. Trace the VQC output and classical readout. Verify parameter-shift derivatives. Compare the ablation without entanglers; all models retain access to four features through four Z outputs.
6. Distinguish QCNNs on quantum states from pixel-patch quanvolution and a quantum classifier head. Discuss a quantum-sensing learning task.
7. Read the evidence table. Separate proof assumptions, simulator costs and physical-device evidence. Use the supplied results to challenge an exaggerated advantage claim.
8. Choose the application, baseline, success metric and stopping rule. Avoid declaring all QML promising or all QML impossible.

## Capstone rubric (formative, 10 points)

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Task and metric | 2 | Explicit input, output and meaningful target |
| Baseline and comparison | 2 | Competitive alternative, same task and clear tuning budget |
| Quantum mechanism | 2 | Correct mechanism and access assumptions |
| Resources and evidence | 2 | Complete accounting and uncertainty |
| Decision rule | 2 | Success criterion, stopping rule and next test |

Use 0 (missing), 1 (partial) or 2 (specific and defensible). Proposed targets must be labelled as targets, not measured performance.

## Interpretation guardrails

- Do not compare ten-class CNN accuracy directly with binary QML accuracy.
- Three initialisation seeds are not a confidence interval over data splits.
- The VQCs are small teaching models with a fixed budget, not a claim about the best possible quantum classifier.
- Product-state kernels and classical replacements are substantive alternatives, not token baselines.
- Parameter shift applies to expectation values under stated generator assumptions; use the loss chain rule.
- Joint Z measurements share shots. The readout study preserves correlations in the sampled bit strings.
- Nothing here ran on a QPU. CPU simulation time is not a QPU runtime estimate.
- A theorem about an access model is not a deployment result for image files.

## Next iteration

Repeat over additional data splits; broaden validation-only model selection; add a full-pixel classical SVM and stronger feature-extractor baselines; add a genuine quantum-data exercise. A hardware extension should identify the backend and calibration, log shot and mitigation budgets, and preserve the same held-out evaluation. Do not rewrite current measured results as hardware outcomes.
'''
(DL/'instructor-guide.md').write_text(guide)
mapping='# Source map and reproduction record\n\nEdition: '+c.DATE+'\n\n## Teaching sources actually consulted\n\n'
mapping+='\n'.join(f'- [{title}]({url})' for title,url in c.TEACHING.values())
mapping+='''

The CNN structure follows the two classical courses, with smaller channel and hidden-layer widths for a portable teaching example. The FYS5419 kernel discussions and explicit-gate QNN comparison inform the new four-qubit MNIST implementation. Its original regression task is not presented as an MNIST experiment. The new code avoids obsolete Qiskit interfaces and implements quantum states directly with NumPy/PyTorch.

## Deliberate pedagogical revisions

Unitary gates are linear; they are not ReLU replacements. State-space dimension and entanglement do not guarantee useful speedup. A shared final unitary does not alter a fidelity kernel. Kernel interpretations do not imply a universal generalisation guarantee for every trainable encoding. Fit preprocessing on training data only. Discuss input loading, shot counts, validation and inference explicitly. Four Z outputs feed the VQC readout so the no-entangler ablation still receives all four features.

## Experiment provenance

Data: the standard MNIST NPZ, loaded from a local copy in the teaching material. Results were actually executed on CPU on 2 December 2026. The exact source SHA-256 is recorded in results.json; MNIST is credited to LeCun, Cortes and Burges. No image or score is substituted from scikit-learn digits. The bundled binary subset retains original train/test indices and learned preprocessing. The full MNIST archive is not duplicated in this package. Data and cited materials retain their original rights and attribution.

The full CNN uses 50,000/10,000/10,000 examples. The binary task uses 600/200/1,000, balanced 3 versus 8. Seeds are 17, 29 and 43; split seed is 2026. Kernels select from nine configurations by validation accuracy; neural models select checkpoints by validation cross-entropy. All final test predictions are saved. Readout-noise replicates use seed 404 and joint four-bit outcome sampling.

CPU timings include the documented training/selection or inference work, but omit package installation and dataset acquisition. They are not hardware quantum timings. The three neural seeds share the same data split. No significance or production-performance claim is made.

## Selected primary literature

'''+''.join(f'- {key}: [{title}]({url})\n' for key,title,url,_ in c.REFERENCES)
mapping+='\nThe 2026 MedMNIST account was checked against publisher-indexed text including methods and limitations. The literature list is selective, and this date is not a claim to have assessed every publication.\n'
(DL/'source-map.md').write_text(mapping)
(DL/'requirements.txt').write_text('numpy>=1.26\nscipy>=1.11\nscikit-learn>=1.4\ntorch>=2.2\nmatplotlib>=3.8\njupyterlab>=4\n\n# Executed here: Python '+r['environment']['python']+', torch '+r['environment']['torch']+', numpy '+r['environment']['numpy']+'.\n')
(SRC/'README.md').write_text('''# QTAI course 4: Exploring quantum machine learning

Canonical content: `content.py`. Measured experiment data: `results/`.
Static course: `doc/web/courses/exploring-qml/index.html`.

Build from the repository root:

```sh
python tools/build_qml_course.py
python tools/build_qml_notebooks.py
```

Execute the notebooks with `tools/execute_qml_notebooks.py` in the supplied Python environment. Compile both TeX documents with pdflatex in the downloads folder (the workbook twice). Package the final downloads with `tools/package_qml_course.py`, then run `tools/verify_qml_course.py`.

The benchmark implementation and standard-data loader are in the downloads folder. Running `qml_experiments.py` writes fresh results; use `--output doc/courses/exploring-qml/results` from the root, then rebuild. The official test data is not used for model selection. All quantum computations are classical simulations.

No GitHub Pages build dependency is added: the generated HTML, CSS, JavaScript, PDFs, data subset and notebooks are static files. The homepage links course 4 to `courses/exploring-qml/index.html` relative to `doc/web/index.html`. Keep that hierarchy and the `/QTAI/` project prefix.
''')
print('Built eight lessons, overview, results, sources, lab and editable PDFs.')
