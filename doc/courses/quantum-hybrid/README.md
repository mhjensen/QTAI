# QTAI course 3: Quantum computing and hybrid algorithms

Canonical lessons: `content.py`. Implementations: `programs/`. Input fixtures:
`data/`. Executed reference results: `results/`. Static website:
`../../web/courses/quantum-hybrid/index.html`.

From the repository root, with the course dependencies installed:

```sh
python doc/courses/quantum-hybrid/programs/run_experiments.py --data doc/courses/quantum-hybrid/data --output doc/courses/quantum-hybrid/results
python tools/build_hybrid_course.py
python tools/build_hybrid_notebooks.py
python tools/execute_hybrid_notebooks.py
python tools/package_hybrid_course.py
python tools/verify_hybrid_course.py
```

Compile the generated workbook and slides before packaging, from
`doc/web/courses/quantum-hybrid/downloads`:

```sh
pdflatex -interaction=nonstopmode -halt-on-error QTAI_hybrid_workbook.tex
pdflatex -interaction=nonstopmode -halt-on-error QTAI_hybrid_workbook.tex
pdflatex -interaction=nonstopmode -halt-on-error QTAI_hybrid_slides.tex
pdflatex -interaction=nonstopmode -halt-on-error QTAI_hybrid_slides.tex
```

The full reference script uses the optional chemistry dependencies to record
their versions. For a new H2 fixture, run `regenerate_h2.regenerate(destination)`
from `programs/`, selecting `data/h2_sto3g.json` as the canonical destination.

All website output is static and works on GitHub Pages. No build dependency is
added to deployment. The homepage uses the relative link
`courses/quantum-hybrid/index.html`. The original book and teaching folders remain
read-only; no local absolute path is required to run the extracted package.

`source-manifest.json` identifies the sources used for this first iteration.
`source-map.md` explains adaptations, conventions and the archival-data limits.
