# Instructor guide: Exploring quantum machine learning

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
