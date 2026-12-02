# QTAI introductory quantum-technologies course

The public entry point is `doc/web/courses/quantum-introduction/index.html`.
The first course on the company homepage links to this page. All lesson,
asset and download paths are relative and retain the GitHub Pages `/QTAI/`
base path.

## Included material

- Six complete lesson pages, with 17 exercises and expandable answers.
- A 20-page learner workbook, including answers, glossary and capstone.
- A 39-slide Beamer presentation, with four optional mathematical reference slides.
- Four browser experiments: interference, Bell-state correlations, variational energy and sensing.
- One executed notebook with six experiments, seven code cells and four SVG charts.
- Instructor guide, source mapping and editable LaTeX.

## Rebuild

From the repository root:

```sh
python3 tools/build_quantum_course.py
python3 tools/build_quantum_notebook.py
python3 tools/execute_quantum_notebook.py
```

The notebook executor needs NumPy, nbformat and IPython. Learners using a
normal Jupyter environment need only NumPy in addition to that environment.
The two builders themselves use only the standard library. Rebuilding the
notebook clears its saved outputs until it is executed again.

Compile both files in `doc/web/courses/quantum-introduction/downloads/` using
`pdflatex`; run the workbook twice to resolve its contents and links. Rebuild
the teaching ZIP from the final PDFs, TeX, notebook, instructor guide, source
map and requirements. Run `python3 tools/verify_quantum_course.py` afterwards.

No new dependency is required by GitHub Pages. The generated HTML, local CSS
and JavaScript, PDFs and notebook are committed static assets.

## Preview and publication

Open the course HTML directly in a browser, or use the existing `tools/serve.py`
from the repository root. For a normal GitHub Pages deployment, commit and push
the reviewed update to this repository's `main` branch. The existing Pages
workflow builds and deploys the static site.

Expected course URL after a successful deployment:
https://mhjensen.github.io/QTAI/doc/web/courses/quantum-introduction/index.html

The URL above is a deployment destination, not evidence that this new course
is already published. Consult the deployment status for the actual result.
