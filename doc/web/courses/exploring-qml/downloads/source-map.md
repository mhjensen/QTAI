# Source map and reproduction record

Edition: 2 December 2026

## Teaching sources actually consulted

- [FYS-STK4155: CNNs and image learning, weeks 44-45](https://github.com/CompPhysics/MachineLearning/blob/38fc169db2da32e66625b529dc9be9eb7492a0dc/doc/src/week45/week45.do.txt)
- [FYS5429: CNNs, MNIST and PyTorch, week 5](https://github.com/CompPhysics/AdvancedMachineLearning/blob/d4dc0e7df34acfc38bc94a022dd4164fa89accc6/doc/src/week5/week5.do.txt)
- [FYS5419: support vector machines and quantum kernels, week 13](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week13/week13.do.txt)
- [FYS5419: trainable circuits and quantum neural networks](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week15/Backup/qnn.do.txt)
- [FYS5419: explicit-gate QNN versus classical NN example](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week15/programs/qnn_vs_nn.py)
- [FYS5419: quantum states, gates and measurement, week 1](https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week1/week1.do.txt)

The CNN structure follows the two classical courses, with smaller channel and hidden-layer widths for a portable teaching example. The FYS5419 kernel discussions and explicit-gate QNN comparison inform the new four-qubit MNIST implementation. Its original regression task is not presented as an MNIST experiment. The new code avoids obsolete Qiskit interfaces and implements quantum states directly with NumPy/PyTorch.

## Deliberate pedagogical revisions

Unitary gates are linear; they are not ReLU replacements. State-space dimension and entanglement do not guarantee useful speedup. A shared final unitary does not alter a fidelity kernel. Kernel interpretations do not imply a universal generalisation guarantee for every trainable encoding. Fit preprocessing on training data only. Discuss input loading, shot counts, validation and inference explicitly. Four Z outputs feed the VQC readout so the no-entangler ablation still receives all four features.

## Experiment provenance

Data: the standard MNIST NPZ, loaded from a local copy in the teaching material. Results were actually executed on CPU on 2 December 2026. The exact source SHA-256 is recorded in results.json; MNIST is credited to LeCun, Cortes and Burges. No image or score is substituted from scikit-learn digits. The bundled binary subset retains original train/test indices and learned preprocessing. The full MNIST archive is not duplicated in this package. Data and cited materials retain their original rights and attribution.

The full CNN uses 50,000/10,000/10,000 examples. The binary task uses 600/200/1,000, balanced 3 versus 8. Seeds are 17, 29 and 43; split seed is 2026. Kernels select from nine configurations by validation accuracy; neural models select checkpoints by validation cross-entropy. All final test predictions are saved. Readout-noise replicates use seed 404 and joint four-bit outcome sampling.

CPU timings include the documented training/selection or inference work, but omit package installation and dataset acquisition. They are not hardware quantum timings. The three neural seeds share the same data split. No significance or production-performance claim is made.

## Selected primary literature

- B1: [Bowles, Ahmed & Schuld (2024). Better than classical? The subtle art of benchmarking quantum machine learning models.](https://arxiv.org/abs/2403.07059)
- B2: [Huang et al. (2021). Power of data in quantum machine learning.](https://arxiv.org/abs/2011.01938)
- B3: [Huang et al. (2022). Quantum advantage in learning from experiments.](https://arxiv.org/abs/2112.00778)
- B4: [Cong, Choi & Lukin (2019). Quantum convolutional neural networks.](https://arxiv.org/abs/1810.03787)
- B5: [McClean et al. (2018). Barren plateaus in quantum neural network training landscapes.](https://arxiv.org/abs/1803.11173)
- B6: [Schuld (2021). Supervised quantum machine learning models are kernel methods.](https://arxiv.org/abs/2101.11020)
- B7: [Lewis, Gilboa & McClean (published 2025; Nature Communications 17, 1341, 2026). Quantum advantage for learning shallow neural networks with natural data distributions.](https://www.nature.com/articles/s41467-025-68097-2)
- B8: [Singh, Jin & Merz Jr. (2026). Benchmarking MedMNIST dataset on real quantum hardware.](https://doi.org/10.1038/s41598-026-35605-3)
- D1: [LeCun, Cortes & Burges. MNIST handwritten-digit database; dataset description.](https://www.tensorflow.org/datasets/catalog/mnist)

The 2026 MedMNIST account was checked against publisher-indexed text including methods and limitations. The literature list is selective, and this date is not a claim to have assessed every publication.
