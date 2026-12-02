# QTAI course 4: Exploring quantum machine learning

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
