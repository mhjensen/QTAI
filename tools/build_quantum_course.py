#!/usr/bin/env python3
"""Build the static QTAI course, editable TeX, and notebook (stdlib only).

From the repository root: python3 tools/build_quantum_course.py
Then compile the two TeX files in downloads with pdflatex (twice for workbook).
"""
from pathlib import Path
import html
import importlib.util
import json
import re
import math

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'doc/courses/quantum-introduction'
OUT = ROOT / 'doc/web/courses/quantum-introduction'
DL = OUT / 'downloads'
DL.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location('content', SOURCE / 'content.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
esc = html.escape

def items(values):
    return '<ul>' + ''.join('<li>'+esc(v)+'</li>' for v in values) + '</ul>'

def frame(title, body, current=''):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | QTAI</title><meta name="description" content="An accessible one-day introduction to quantum technologies, adapted from Morten Hjorth-Jensen's FYS5419 teaching. Lessons, experiments and downloadable course material.">
<meta name="theme-color" content="#15343d"><link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="course.css">
{'<script src="lab.js" defer></script>' if current == 'lab' else ''}</head>
<body><a href="#main" class="skip">Skip to content</a><header class="header"><div class="wrap header-row"><a class="brand" href="../../index.html#home">QTAI<span>Quantum technologies &amp;<br>Artificial Intelligence</span></a>
<nav aria-label="Course navigation"><a href="../../index.html#courses">All QTAI courses</a><a href="index.html" {'aria-current="page"' if current == 'index' else ''}>Course overview</a><a href="lab.html" {'aria-current="page"' if current == 'lab' else ''}>Interactive lab</a><a href="index.html#downloads">Downloads</a></nav></div></header>
<main id="main">{body}</main><footer class="footer"><div class="wrap"><p><strong>QTAI</strong> · Morten Hjorth-Jensen · Course edition {c.DATE}</p><p>Adapted from FYS5419. An independent QTAI course, without university accreditation or implied institutional endorsement.</p><nav aria-label="Footer"><a href="index.html#sources">Sources &amp; further study</a><a href="../../privacy.html">Privacy</a><a href="../../index.html#contact">Discuss a course for your team</a></nav></div></footer></body></html>'''

def source_links(m):
    return '<ul class="sources">' + ''.join(f'<li><a href="{c.SOURCE_ROOT}/blob/gh-pages/{path}">{esc(label)}</a></li>' for label,path in m['sources']) + '</ul>'

def module_body(m):
    s=''
    for sec in m['sections']:
        s += '<section class="lesson-section"><h2>'+esc(sec['title'])+'</h2>'
        s += ''.join('<p>'+esc(p)+'</p>' for p in sec['paragraphs'])
        if sec['equation']:
            s += '<div class="equation">'+esc(sec['equation'][0])+'</div>'
        if sec['technical']:
            s += '<details class="technical"><summary>Optional mathematical detail</summary><p>'+esc(sec['technical'])+'</p></details>'
        s += '</section>'
    return s

for i,m in enumerate(c.MODULES):
    nav=''
    for j,x in enumerate(c.MODULES):
        active='aria-current="page"' if x==m else ''
        nav+=f'<a href="{x["id"]}.html" {active}>{j+1}. {esc(x["title"])}</a>'
    exercises=''.join(f'<article class="exercise"><h3>Exercise {i+1}.{j+1}</h3><p>{esc(e["question"])}</p><details><summary>Show worked answer</summary><p>{esc(e["answer"])}</p></details></article>' for j,e in enumerate(m['exercises']))
    lab=f'<div class="callout"><h2>Try the experiment</h2><p>Predict the outcome, change one setting, then compare the observation with the model.</p><a class="button" href="lab.html#{m["lab"]}">Open this module’s lab</a></div>' if m['lab'] else ''
    previous='index.html' if i==0 else c.MODULES[i-1]['id']+'.html'
    next_page='index.html#capstone' if i==len(c.MODULES)-1 else c.MODULES[i+1]['id']+'.html'
    body=f'''<div class="wrap lesson-layout"><aside class="lesson-nav"><p class="eyebrow">Your learning path</p><nav aria-label="Modules">{nav}</nav><a class="download-link" href="downloads/QTAI_quantum_workbook.pdf">Download the workbook (PDF)</a></aside>
<article class="lesson"><p class="eyebrow">Module {i+1} · {m['time']} minutes, including activities</p><h1>{esc(m['title'])}</h1><p class="lead">{esc(m['lead'])}</p>
<div class="outcomes"><h2>By the end</h2>{items(m['outcomes'])}</div>{module_body(m)}
<div class="takeaway"><strong>Keep this idea:</strong> {esc(m['takeaway'])}</div>{lab}<section><h2>Check your understanding</h2><p>Try each question before opening the answer. No marks or responses are stored.</p>{exercises}</section>
<section class="reading"><h2>Connection to FYS5419</h2>{source_links(m)}<p>The linked university notes are optional deeper reading; the complete introductory explanation is on this page.</p></section>
<nav class="page-turn" aria-label="Lesson sequence"><a href="{previous}">Previous</a><a class="button" href="{next_page}">{'Continue to the capstone' if i==5 else 'Next module'}</a></nav></article></div>'''
    (OUT/(m['id']+'.html')).write_text(frame(m['title'],body),encoding='utf-8')

cards=''.join(f'<a class="module-card" href="{m["id"]}.html"><span class="eyebrow">Module {i+1} · 45 min</span><h3>{esc(m["title"])}</h3><p>{esc(m["lead"])}</p><span class="card-action">Read the lesson</span></a>' for i,m in enumerate(c.MODULES))
agenda='<table><caption>Suggested one-day schedule · local workshop time</caption><thead><tr><th scope="col">Time</th><th scope="col">Session</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{time}</th><td>{esc(label)}</td></tr>' for time,label in c.AGENDA)+'</tbody></table>'
mapping='<table><caption>How the QTAI course connects to FYS5419</caption><thead><tr><th scope="col">QTAI lesson</th><th scope="col">Teaching source</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{esc(m["title"])}</th><td>{source_links(m)}</td></tr>' for m in c.MODULES)+'</tbody></table>'
downloads=[('QTAI_quantum_workbook.pdf','Learner workbook','Full notes, 17 exercises, worked answers, glossary and capstone. PDF.'),('QTAI_quantum_slides.pdf','Teaching slides','A classroom presentation with optional mathematical reference slides. PDF.'),('QTAI_quantum_experiments.ipynb','Optional Python notebook','Six reproducible experiments using NumPy. Includes explanations and solutions.'),('instructor-guide.md','Instructor guide','Timing, activity prompts, diagnostic questions and assessment rubric.'),('QTAI_quantum_course.zip','Complete teaching package','Workbook, slides, editable LaTeX, notebook, guide and source map. ZIP.')]
downloads_html=''.join(f'<a class="download-card" href="downloads/{name}" download><h3>{title}</h3><p>{desc}</p><span class="card-action">Download</span></a>' for name,title,desc in downloads)
body=f'''<section class="course-hero"><div class="wrap hero-grid"><div><p class="eyebrow">QTAI learning · Introductory course</p><h1>A clear introduction<br>to <em>quantum technologies</em></h1><p class="lead">Understand the ideas. Explore the experiments. Ask better questions about what comes next.</p><p>For decision-makers, engineers and multidisciplinary teams. Based on Morten Hjorth-Jensen’s FYS5419 teaching, adapted for a one-day introduction.</p><div class="actions"><a class="button" href="01-landscape.html">Start the course</a><a href="#downloads">Get the teaching material</a></div></div><figure><img src="../../assets/quantum-technologies.svg" width="400" height="260" alt="A schematic qubit state alongside a measurement signal."><figcaption>From a controllable quantum state to useful information.</figcaption></figure></div></section>
<div class="facts"><div class="wrap"><span><strong>1 day</strong>Six lessons + capstone</span><span><strong>No specialist background</strong>Core course needs no code</span><span><strong>Learn by trying</strong>Four browser experiments</span></div></div>
<section class="wrap block intro-grid"><div><p class="eyebrow">Your starting point</p><h2>Build a shared vocabulary.</h2><p>Learn how superposition, interference and entanglement connect to computing, simulation and sensing. Work through small examples, then use them to assess a realistic technology question.</p><p>For self-study, allow about 5–6 hours including exercises. Familiarity with percentages and simple graphs is enough for the core route. Optional mathematics and a NumPy notebook provide a bridge to the technical courses.</p></div><div class="outcomes"><h2>What you will be able to do</h2>{items(['Explain what a quantum measurement does and why shots matter.','Distinguish quantum correlations from ordinary random mixtures.','Describe a hybrid computation and a Ramsey sensing experiment.','Identify noise, resource assumptions and missing benchmark evidence.','Write a short, testable feasibility brief for your organisation.'])}</div></section>
<section class="wrap block" id="modules"><p class="eyebrow">The learning path</p><h2>Six lessons, one connected story.</h2><div class="module-grid">{cards}</div></section>
<section class="lab-banner"><div class="wrap"><div><p class="eyebrow">Experiment without installation</p><h2>Make the prediction.<br>Then try it.</h2><p>Change phase, compare Bell correlations, explore a variational energy and test the sensing tradeoff between time and coherence.</p><p>These are mathematical simulations, not live quantum hardware.</p></div><a class="button light" href="lab.html">Open the interactive lab</a></div></section>
<section class="wrap block" id="downloads"><p class="eyebrow">Take it with you</p><h2>Material for learners and instructors.</h2><p>All essential course content is available on these pages and in the downloads. The notebook is optional; the core course does not require a software installation or a cloud account.</p><div class="download-grid">{downloads_html}</div><p class="small">Editable sources: <a href="downloads/QTAI_quantum_workbook.tex">workbook LaTeX</a> · <a href="downloads/QTAI_quantum_slides.tex">slides LaTeX</a> · <a href="downloads/source-map.md">source and adaptation notes</a> · <a href="downloads/requirements.txt">Python requirements</a></p></section>
<section class="wrap block" id="schedule"><div class="intro-grid"><div><p class="eyebrow">A teaching plan</p><h2>A day with room to discuss.</h2><p>Each 45-minute module combines explanation, a prediction or activity, and a short discussion. The complete day contains 5½ hours of teaching and activities, plus lunch and breaks.</p><p>In a team workshop, collect one real use case from each group at the start. Return to it during the final feasibility exercise.</p></div><div class="table-scroll">{agenda}</div></div></section>
<section class="capstone" id="capstone"><div class="wrap narrow"><p class="eyebrow">Apply the ideas · 30 minutes</p><h2>Your first feasibility brief.</h2><p>Choose a molecular-energy calculation, a magnetic-field measurement, or a problem from your own work. Work in pairs: draft for 15 minutes, challenge another group’s assumptions for 10 minutes, then revise for 5 minutes.</p>{items(c.CAPSTONE)}<details><summary>Example: magnetic-field sensor pilot</summary><p>Measure a small field change at a specified stand-off distance and bandwidth. Compare with an existing calibrated sensor under the same environment and total acquisition time. Use a Ramsey protocol; measure contrast, drift and readout noise. Continue only if repeated trials meet a predeclared precision target without unacceptable bias or calibration overhead. If the target is not met, identify whether signal coupling, environmental noise or readout is limiting before enlarging the pilot.</p></details><p><a href="downloads/instructor-guide.md">See the assessment rubric and facilitation guide</a></p></div></section>
<section class="wrap block" id="sources"><p class="eyebrow">Teaching provenance</p><h2>A route into FYS5419.</h2><p>The university course provides the physics foundation. These lessons use newly written introductory explanations and exercises; graduate derivations are optional. The sensing supplement is adapted to one-qubit and Bell-pair examples, and the feasibility exercise is new for QTAI.</p><div class="table-scroll">{mapping}</div><p>Further reading: <a href="{c.SOURCE_ROOT}">full FYS5419 repository</a>; <a href="https://arxiv.org/abs/1611.02427">Degen, Reinhard &amp; Cappellaro, Quantum sensing (2017)</a>; <a href="https://preskill.caltech.edu/ph229/index.html">Preskill’s quantum-information lectures</a>. External resources retain their own attribution and licence terms.</p><p>Continue with the QTAI courses <a href="../../index.html#course-quantum-computing">Quantum computing &amp; hybrid algorithms</a> or <a href="../../index.html#course-qml">Exploring quantum machine learning</a>.</p></section>'''
(OUT/'index.html').write_text(frame(c.TITLE,body,'index'),encoding='utf-8')

def lab_section(id,title,description,controls,output,link):
    return f'<section class="experiment" id="{id}"><p class="eyebrow">{esc(description)}</p><h2>{title}</h2><div class="lab-grid"><div>{controls}</div><div>{output}</div></div><p><a href="{link}.html">Read the explanation and exercises</a></p></section>'

interference=lab_section('interference','See phase become a probability','Model: H · phase · H',
'''<p>Predict the result at phases 0°, 90° and 180°. Then reduce visibility to model loss of coherence.</p><label for="phase">Relative phase <output id="phase-value">90°</output></label><input id="phase" type="range" min="0" max="360" step="1" value="90"><label for="visibility">Visibility <output id="visibility-value">1.00</output></label><input id="visibility" type="range" min="0" max="1" step="0.01" value="1"><label for="shots">Independent shots</label><select id="shots"><option>100</option><option selected>1000</option><option>10000</option></select><button class="button" id="sample" type="button">Sample fresh preparations</button><p class="small">Changing a control clears the previous sample. Each click draws a new simulated experiment.</p>''',
'''<div class="readout"><p>Exact model probability of 1</p><strong id="probability">50.0%</strong><div class="bar"><span id="probability-bar" style="width:50%"></span></div><p id="sample-result" role="status" aria-live="polite">No sample drawn yet.</p></div><p>P(1) = (1 − v cos φ)/2. Visibility v = 0 represents the equal incoherent mixture in this experiment.</p>''','02-qubits')
bell=lab_section('bell','Entanglement is more than matching bits','Compare two specified state preparations',
'''<p>The two preparations agree in Z but differ in X. Predict the distribution before changing basis.</p><label for="bell-state">Preparation</label><select id="bell-state"><option value="bell">Pure Bell state (00 + 11)/√2</option><option value="mixture">Classical 50:50 mixture of 00 and 11</option></select><label for="bell-basis">Measurement basis on both qubits</label><select id="bell-basis"><option value="z">Z basis</option><option value="x">X basis</option></select><p>This is an exact model comparison, not a Bell-inequality test.</p>''',
'''<table><caption id="bell-caption">Exact Z-basis probabilities</caption><thead><tr><th scope="col">Outcome</th><th scope="col">Probability</th></tr></thead><tbody id="bell-results"><tr><td>00</td><td>50%</td></tr><tr><td>01</td><td>0%</td></tr><tr><td>10</td><td>0%</td></tr><tr><td>11</td><td>50%</td></tr></tbody></table><p id="bell-message" role="status"></p>''','03-entanglement')
vqe=lab_section('vqe','Search a variational energy','A one-qubit model you can check exactly',
'''<p>Try to lower the energy by changing the trial-state angle. The notebook adds finite-shot estimates.</p><label for="theta">Trial angle θ <output id="theta-value">0°</output></label><input id="theta" type="range" min="0" max="360" step="1" value="0"><button type="button" class="button" id="find-minimum">Show the exact minimiser</button><p>ℋ = Z + 0.5X; E(θ) = cos θ + 0.5 sin θ. Energy units are arbitrary.</p>''',
'''<div class="readout"><p>Exact trial-state energy</p><strong id="energy">1.0000</strong><p id="energy-gap">Gap above ground: 2.1180</p></div><svg id="energy-plot" viewBox="0 0 500 220" role="img" aria-label="Energy versus trial angle, with the selected point highlighted"></svg><p class="small">The ground energy is −√1.25 ≈ −1.1180. A classical calculation solves this toy problem immediately.</p>''','04-computing')
sensing=lab_section('sensing','Balance interrogation time and coherence','Independent-dephasing teaching model',
'''<p>Compare local precision at each protocol’s calibrated quadrature point. The model omits preparation and readout overhead.</p><label for="sensing-time">Time t/T2 <output id="sensing-time-value">0.50</output></label><input id="sensing-time" type="range" min="0.05" max="3" step="0.01" value="0.50"><label for="budget">Resource constraint for one probe</label><select id="budget"><option value="total">Fixed total time, negligible overhead</option><option value="repetitions">Fixed repetition count</option></select><p>Single-probe contrast C = exp(−t/T2). The Bell comparison below uses two qubits per round, equal time and equal repetitions.</p>''',
'''<div class="readout"><p>Single-probe contrast</p><strong id="contrast">0.607</strong><p id="precision"></p><p id="optimum"></p></div><p id="bell-ratio" role="status"></p><p class="small">Lower uncertainty is better. The Bell/independent uncertainty ratio is 1/(√2 C). The model assumes independent dephasing, ideal gates and readout, and a known local operating region.</p>''','05-sensing')
body=f'''<section class="wrap block"><p class="eyebrow">Interactive lab</p><h1>Small experiments.<br><em>Visible consequences.</em></h1><p class="lead">Predict, change one setting, compare, explain.</p><p>Four simulations run locally in your browser. Nothing is sent to a quantum service, and no answers or progress are stored. A browser refresh resets all settings.</p><nav class="lab-tabs" aria-label="Experiments"><a href="#interference">Interference</a><a href="#bell">Bell correlations</a><a href="#vqe">Variational energy</a><a href="#sensing">Sensing</a></nav><noscript><div class="callout">JavaScript is needed for the interactive controls. All explanations, exercises and answers remain available in the <a href="index.html#modules">lesson pages</a> and <a href="downloads/QTAI_quantum_workbook.pdf">workbook</a>.</div></noscript><div id="experiments" hidden>{interference}{bell}{vqe}{sensing}</div><p><a href="index.html">Return to the course overview</a></p></section>'''
(OUT/'lab.html').write_text(frame('Interactive quantum lab',body,'lab'),encoding='utf-8')

def tex(s):
    replacements={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','<':r'\textless{}','>':r'\textgreater{}','|':r'\textbar{}','½':r'$\frac12$','–':'--','—':'---','’':"'",'“':'``','”':"''",'·':r'\textperiodcentered{}','−':'-'}
    parts=re.split(r'(\|[01+\-]{1,2}>)',s)
    return ''.join('$|'+part[1:-1]+r'\rangle$' if re.fullmatch(r'\|[01+\-]{1,2}>',part) else ''.join(replacements.get(ch,ch) for ch in part) for part in parts)

def texlist(values):
    return '\\begin{itemize}\n'+''.join('\\item '+tex(v)+'\n' for v in values)+'\\end{itemize}\n'

def texequation(eq):
    return '\\[\\begin{gathered}\n'+eq[1]+'\n\\end{gathered}\\]\n'

preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,amssymb,booktabs,longtable,enumitem,xcolor,fancyhdr,tikz}
\usepackage[margin=23mm]{geometry}
\usepackage[colorlinks=true,linkcolor=teal,urlcolor=teal,breaklinks=true]{hyperref}
\definecolor{teal}{HTML}{216963}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\setcounter{tocdepth}{1}
\setlist[itemize]{itemsep=3pt,topsep=4pt,leftmargin=*}
\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small QTAI | Quantum technologies}\fancyhead[R]{\small Learner workbook}\fancyfoot[C]{\thepage}
\setlength{\headheight}{14pt}
\emergencystretch=2em
\begin{document}
\begin{titlepage}
\vspace*{22mm}{\Large\color{teal} QTAI learning}\par\vspace{12mm}
{\Huge\bfseries A clear introduction to quantum technologies\par}\vspace{12mm}
{\Large Learner workbook\par}\vspace{8mm}
{\large Morten Hjorth-Jensen\par}
Adapted from FYS5419: Quantum Computing and Quantum Machine Learning.\par
Edition: 1 December 2026\par\vspace{12mm}
Six lessons, 17 exercises with worked answers, an optional computational route, and a feasibility capstone.\par
No specialist quantum background or programming is needed for the core course. Optional mathematical notes connect the examples to further study.\par
\vfill
\textbf{How to use this workbook}\par
Read a lesson, make a prediction, and try the corresponding activity. Attempt each exercise before consulting the answers at the end. All browser experiments are simulations of stated models, not measurements from quantum hardware.\par
An independent QTAI course. It carries no university credit and does not imply institutional endorsement. External resources retain their own licence terms.
\end{titlepage}
\tableofcontents\clearpage
\section*{Course route}\addcontentsline{toc}{section}{Course route}
The day combines 5.5 hours of teaching and activities with 75 minutes of breaks. The six 45-minute modules include discussion and exercises. For self-study, allow about 5--6 hours.\par
'''
workbook=preamble+'\\begin{longtable}{@{}p{30mm}p{122mm}@{}}\n\\toprule Time & Session\\\\\\midrule\n'
workbook+=''.join(tex(time)+' & '+tex(label)+r'\\'+'\n' for time,label in c.AGENDA)
workbook+='\\bottomrule\\end{longtable}\n'
workbook+='\\subsection*{Learning outcomes}\n'+texlist([m['takeaway'] for m in c.MODULES])
for i,m in enumerate(c.MODULES):
    workbook+='\\clearpage\\section{'+tex(m['title'])+'}\n\\textit{'+tex(m['lead'])+'}\n\\subsection*{By the end}\n'+texlist(m['outcomes'])
    for sec in m['sections']:
        workbook+='\\subsection{'+tex(sec['title'])+'}\n'+'\n\n'.join(tex(p) for p in sec['paragraphs'])+'\n'
        if sec['equation']: workbook+=texequation(sec['equation'])
        if sec['technical']: workbook+='\\paragraph{Optional mathematical detail.} '+tex(sec['technical'])+'\n'
    workbook+='\\subsection*{Keep this idea}\n'+tex(m['takeaway'])+'\n\\subsection*{Exercises}\n'
    for j,e in enumerate(m['exercises']):
        workbook+='\\paragraph{Exercise '+f'{i+1}.{j+1}'+'} '+tex(e['question'])+'\n'
workbook+='\\clearpage\\section{Capstone: a feasibility brief}\nWork in pairs: draft for 15 minutes, challenge another group for 10 minutes, then revise for 5 minutes. Choose a molecular-energy calculation, a magnetic-field measurement, or a problem from your own work.\n'
for item in c.CAPSTONE: workbook+='\\paragraph{'+tex(item.split(':')[0])+'} '+tex(item.split(':',1)[1].strip())+'\n\\vspace{8mm}\n'
workbook+='\\clearpage\\section{Worked answers}\n'
for i,m in enumerate(c.MODULES):
    workbook+='\\subsection{'+tex(m['title'])+'}\n'
    for j,e in enumerate(m['exercises']): workbook+='\\paragraph{'+f'{i+1}.{j+1}'+'} '+tex(e['answer'])+'\n'
workbook+='\\clearpage\\section{Glossary}\n'
for term,definition in c.GLOSSARY: workbook+='\\paragraph{'+tex(term)+'} '+tex(definition)+'\n'
workbook+='\\clearpage\\section{Sources and further study}\n'
workbook+='Morten Hjorth-Jensen, FYS5419 teaching material: weeks 1--6 and the sensing supplement in week5/Backup. The course website links each lesson to its source. The QTAI adaptation is newly written for a non-specialist audience; it does not reproduce external textbook chapters or figures.\\par\n'
workbook+='\\href{'+c.SOURCE_ROOT+'}{FYS5419 repository}\\par\n'
for m in c.MODULES:
    workbook+='\\paragraph{'+tex(m['title'])+'}\n'
    for label,path in m['sources']:
        workbook+='\\href{'+c.SOURCE_ROOT+'/blob/gh-pages/'+path+'}{'+tex(label)+'}\\par\n'
workbook+=r'Complementary reading: C. L. Degen, F. Reinhard and P. Cappellaro, \emph{Quantum sensing}, Reviews of Modern Physics 89, 035002 (2017), \href{https://arxiv.org/abs/1611.02427}{arXiv:1611.02427}. John Preskill, \href{https://preskill.caltech.edu/ph229/index.html}{Quantum Computation lecture notes}, especially states, measurements, entanglement and error correction.'+'\n'
workbook+='\\paragraph{Scope.} No vendor ranking, commercial performance forecast or guaranteed quantum advantage is asserted. The toy models make their preparation, noise and resource assumptions explicit. The university source files are not modified by this adaptation.\n\\end{document}\n'
(DL/'QTAI_quantum_workbook.tex').write_text(workbook,encoding='utf-8')

slides=r'''\documentclass[aspectratio=169,11pt]{beamer}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern,amsmath,amssymb,tikz}
\definecolor{qtai}{HTML}{15343D}\definecolor{accent}{HTML}{216963}
\setbeamercolor{normal text}{fg=qtai,bg=white}\setbeamercolor{structure}{fg=accent}
\setbeamercolor{frametitle}{fg=white,bg=qtai}\setbeamercolor{title}{fg=qtai}
\setbeamerfont{frametitle}{size=\Large}\setbeamertemplate{navigation symbols}{}
\setbeamerfont{itemize/enumerate body}{size=\large}
\setbeamertemplate{footline}{\hspace{5mm}\scriptsize QTAI | Introduction to quantum technologies\hfill\insertframenumber\hspace{5mm}\vspace{3mm}}
\setbeamersize{text margin left=9mm,text margin right=9mm}
\title{A clear introduction to quantum technologies}
\subtitle{Understand the ideas. Test the assumptions.}
\author{Morten Hjorth-Jensen | QTAI}
\date{1 December 2026}
\begin{document}
\begin{frame}\titlepage\end{frame}
\begin{frame}{The day ahead}
\begin{enumerate}\item The technology landscape\item Qubits, measurement and interference\item Two qubits and entanglement\item Computing and hybrid algorithms\item Quantum sensing\item Noise, hardware and your next step\end{enumerate}
\end{frame}
'''
bell_diagram=r'''\begin{tikzpicture}[x=1cm,y=1cm,thick]
\draw (0,0)--(4.3,0);\draw (0,-1)--(4.3,-1);
\node[left] at (0,0){$|0\rangle_A$};\node[left] at (0,-1){$|0\rangle_B$};
\node[draw,fill=white,minimum size=7mm] at (1,0){$H$};
\fill[accent] (2.6,0) circle (2pt);\draw[accent] (2.6,0)--(2.6,-1);
\draw[accent] (2.6,-1) circle (0.17);\draw[accent] (2.6,-1.17)--(2.6,-0.83);
\node at (2.1,-1.8){$\displaystyle\frac{|00\rangle+|11\rangle}{\sqrt2}$};
\end{tikzpicture}'''
vqe_diagram=r'''\begin{tikzpicture}[thick,every node/.style={font=\small,align=center},box/.style={draw=accent,rounded corners,fill=accent!7,minimum width=3.0cm,minimum height=1.0cm}]
\node[box] (a) at (0,0){Prepare trial state};
\node[box] (b) at (4,0){Measure X and Z};
\node[box] (c) at (4,-1.8){Estimate energy};
\node[box] (d) at (0,-1.8){Update angle};
\draw[->,accent] (a)--(b);\draw[->,accent] (b)--(c);\draw[->,accent] (c)--(d);\draw[->,accent] (d)--(a);
\end{tikzpicture}'''
phase_points=' '.join(f'({k/20:.3f},{math.sin((k/20)/2)**2:.4f})' for k in range(127))
phase_diagram=r'''\begin{tikzpicture}[x=.7cm,y=2.0cm]
\draw[->] (0,0)--(6.8,0) node[right] {$\phi$};\draw[->] (0,0)--(0,1.2) node[above] {$P(1)$};
\draw[accent,very thick] plot coordinates {'''+phase_points+r'''};
\node[below] at (3.1416,0){$\pi$};\node[below] at (6.2832,0){$2\pi$};\node[left] at (0,1){1};
\end{tikzpicture}'''
for m in c.MODULES:
    slides+='\\section{'+tex(m['title'])+'}\n'
    for title,points in m['slides']:
        slides+='\\begin{frame}{'+tex(title)+'}\n'
        if title=='Create a Bell pair':
            slides+=r'\begin{columns}\begin{column}{.52\textwidth}'+texlist(points)+r'\end{column}\begin{column}{.43\textwidth}\centering'+bell_diagram+r'\end{column}\end{columns}'
        elif title=='VQE: the hybrid loop':
            slides+=r'\centering'+vqe_diagram+r'\par\vspace{7mm}Prepare and measure on the quantum side; estimate and update classically.'
        elif title=='The simplest interferometer':
            slides+=r'\begin{columns}\begin{column}{.55\textwidth}'+texlist(points)+r'\end{column}\begin{column}{.42\textwidth}\centering'+phase_diagram+r'\end{column}\end{columns}'
        else:
            slides+=texlist(points)
        slides+='\\end{frame}\n'
slides+='\\begin{frame}{Capstone: defend a feasibility brief}\n'+texlist(['Define the output, baseline and quantum mechanism.','State resources, success metric and main uncertainty.','Give a go/no-go rule.','15 min draft; 10 min peer challenge; 5 min revision.'])+'\\end{frame}\n'
slides+='\\begin{frame}{Three exit questions}\n'+texlist(['Why is a superposition more than an unknown classical bit?','Why do matching outcomes in one basis not prove entanglement?','What evidence would justify your next quantum-technology experiment?'])+'\\end{frame}\n'
slides+='\\begin{frame}{Further study}\n'+texlist(['Based on Morten Hjorth-Jensen\'s FYS5419 weeks 1-6 and sensing supplement.','Workbook: full explanations, exercises and worked answers.','Browser lab: interference, Bell correlations, VQE and sensing.','Optional NumPy notebook: reproduce and extend the calculations.'])+'\\small\\href{'+c.SOURCE_ROOT+'}{FYS5419 teaching repository}\\par\\href{https://arxiv.org/abs/1611.02427}{Degen, Reinhard and Cappellaro: Quantum sensing (2017)}\n\\end{frame}\n'
slides+='\\appendix\\section{Optional mathematical reference}\n'
for m in c.MODULES:
    equations=[s['equation'] for s in m['sections'] if s['equation']]
    if equations:
        slides+='\\begin{frame}{Reference: '+tex(m['title'])+'}\n\\small\n'+''.join(texequation(eq) for eq in equations)+'\\end{frame}\n'
slides+='\\end{document}\n'
slides=slides.replace('\\begin{itemize}\n','\\begin{itemize}\\setlength{\\itemsep}{.65em}\n')
(DL/'QTAI_quantum_slides.tex').write_text(slides,encoding='utf-8')

guide='''# Instructor guide: A clear introduction to quantum technologies

Author: Morten Hjorth-Jensen / QTAI. Edition: 1 December 2026.

## Audience and delivery

One day for decision-makers and multidisciplinary teams. No quantum mechanics, linear algebra or programming prerequisite. Keep the mathematical detail and notebook optional. Do not require a quantum-cloud account. Have the PDF slides and workbook available offline.

Each 45-minute block: about 20 minutes of explanation, 10 minutes of prediction and demonstration, 10 minutes of paired exercise, and 5 minutes of discussion. Use the online lessons as the full narrative and the slides as prompts. The mathematical reference slides are backup material, not additional compulsory lectures.

## Opening diagnostic (15 minutes)

Ask participants, without grading: What does a qubit measurement return? Can a quantum computer reveal all answers at once? Does entanglement send a chosen message instantly? What makes a technology useful for your organisation? Keep the answers and revisit them at the end.

## Schedule

'''+ '\n'.join('- '+t+': '+x for t,x in c.AGENDA)+'''

## Activities and prompts

1. Landscape: groups classify a computational task and a physical measurement. Require an output and baseline, not just an industry label.
2. Qubits: collect predictions before showing the interference lab. Compare visibility 1 and 0 at zero phase. Emphasise fresh preparation for each shot. No deterministic interpretation of one random outcome.
3. Entanglement: compare the Bell state with the classical 00/11 mixture in Z and X. Ask why the joint pure state and a mixed reduced state are compatible. Do not call this simple model comparison a device-independent Bell test.
4. Computing: ask participants to find a low energy with the slider. Reveal the classical minimiser. Explain why separate X and Z settings are needed. Discuss why finite-shot estimates may fluctuate below the exact ground energy.
5. Sensing: compare fixed repetitions with fixed total time. State that the simple model excludes dead time. Compare one Bell pair with two independent probes under the same qubit and repetition budget. Ask which preparation costs were omitted.
6. Readiness: sort errors into sampling, decoherence, control, readout and calibration. Translate a physical-qubit-count claim into workload-specific questions.

## Capstone rubric (formative, 10 points)

| Criterion | Points | Evidence |
| --- | ---: | --- |
| Clear problem and output | 2 | A testable quantity and intended user |
| Appropriate baseline | 2 | A named alternative and a fair metric |
| Sound quantum mechanism | 2 | Correct connection from resource to output |
| Resource and uncertainty accounting | 2 | Shots/time, noise, preparation and assumptions |
| Decision criterion | 2 | Explicit success threshold and stopping condition |

Score each criterion 0 (absent), 1 (partial) or 2 (specific and defensible). This is a discussion tool, not an accredited assessment or a certification of feasibility. For an invented business case, label numbers as proposed targets, not measured performance.

## Exit discussion (15 minutes)

Repeat the opening questions. A good answer distinguishes amplitudes from samples, pure from product, local uncertainty from global entanglement, and a laboratory result from end-to-end usefulness. Ask every group to name one measurement or calculation that could falsify its preferred proposal.

## Optional technical extension

Use the six-experiment NumPy notebook after the workshop, or replace discussion time only when the group is comfortable with Python. For a first run use the provided seed. Then change the seed and shot count to see statistical variation. The VQE code uses a transparent grid search, not a production optimiser. The notebook verifies the algebra and small examples; it does not benchmark quantum hardware.

## Preparation and accessibility

Open the course overview and follow every download before the session. The main lessons work without JavaScript. The lab requires JavaScript; the workbook contains the same physics and answers. Sliders also accept keyboard input. Use written outcome tables alongside visual plots. No learner tracking or persistent progress storage is implemented.
'''
(DL/'instructor-guide.md').write_text(guide,encoding='utf-8')

source_map=f'''# Source map and adaptation record

Course: {c.TITLE}
Author and teacher: Morten Hjorth-Jensen / QTAI
Edition: {c.DATE}

## Teaching sources inspected

Local repository: FYS5419, corresponding to {c.SOURCE_ROOT}.
Local HEAD inspected: `{c.SOURCE_COMMIT}`. Branch links point to the evolving public teaching material; this adaptation records the source paths and the conceptual corrections explicitly.

'''
for m in c.MODULES:
    source_map+='### '+m['title']+'\n\n'
    source_map+='\n'.join(f'- [{label}]({c.SOURCE_ROOT}/blob/gh-pages/{path})' for label,path in m['sources'])+'\n\n'
source_map+='''## What was adapted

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
'''
(DL/'source-map.md').write_text(source_map,encoding='utf-8')
(DL/'requirements.txt').write_text('numpy>=1.21\n# To open the notebook interactively, also install jupyterlab.\n',encoding='utf-8')

# Homepage integration is idempotent and leaves all other course content intact.
home=ROOT/'doc/web/index.html'
s=home.read_text(encoding='utf-8')
s=s.replace('<details class="course" data-audience="leaders technical">','<details class="course" id="course-quantum-introduction" data-audience="leaders technical">',1)
if 'courses/quantum-introduction/index.html' not in s:
    anchor='<a class="arrow-link" href="#contact" data-course="A clear introduction to quantum technologies">'
    s=s.replace(anchor,'<a class="arrow-link" href="courses/quantum-introduction/index.html">Explore the course material</a><br>'+anchor,1)
for title,id in [('Quantum computing & hybrid algorithms','course-quantum-computing'),('Exploring quantum machine learning','course-qml')]:
    # Find the details tag immediately preceding this exact course heading.
    heading='<strong>'+title+'</strong>'
    if heading not in s:
        heading='<strong>'+esc(title)+'</strong>'
    p=s.index(heading); start=s.rfind('<details ',0,p); end=s.index('>',start)
    if ' id=' not in s[start:end]: s=s[:end]+f' id="{id}"'+s[end:]
home.write_text(s,encoding='utf-8')
print('Built course overview, 6 lessons, lab page, workbook/slide TeX and teaching guides.')
