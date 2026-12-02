"""Canonical teaching text for QTAI course 4. Original introductory adaptation."""
TITLE = 'Exploring quantum machine learning'
DATE = '2 December 2026'
SUMMARY = 'Understand the models. Test the promises. Keep the classical baseline.'

TEACHING = {
 'cnn4155': ('FYS-STK4155: CNNs and image learning, weeks 44-45', 'https://github.com/CompPhysics/MachineLearning/blob/38fc169db2da32e66625b529dc9be9eb7492a0dc/doc/src/week45/week45.do.txt'),
 'cnn5429': ('FYS5429: CNNs, MNIST and PyTorch, week 5', 'https://github.com/CompPhysics/AdvancedMachineLearning/blob/d4dc0e7df34acfc38bc94a022dd4164fa89accc6/doc/src/week5/week5.do.txt'),
 'kernels': ('FYS5419: support vector machines and quantum kernels, week 13', 'https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week13/week13.do.txt'),
 'qnn': ('FYS5419: trainable circuits and quantum neural networks', 'https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week15/Backup/qnn.do.txt'),
 'qnncode': ('FYS5419: explicit-gate QNN versus classical NN example', 'https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week15/programs/qnn_vs_nn.py'),
 'states': ('FYS5419: quantum states, gates and measurement, week 1', 'https://github.com/CompPhysics/QuantumComputingMachineLearning/blob/47cd489e91ada5accc586586ad5894086131045f/doc/src/week1/week1.do.txt'),
}

REFERENCES = [
 ('B1','Bowles, Ahmed & Schuld (2024). Better than classical? The subtle art of benchmarking quantum machine learning models.','https://arxiv.org/abs/2403.07059',
  'Simulation benchmark. Classical models generally won on the small tasks studied; removing entanglement could help. This tests those model/task choices, not every possible quantum learner.'),
 ('B2','Huang et al. (2021). Power of data in quantum machine learning.','https://arxiv.org/abs/2011.01938',
  'Theory and simulations. Learning from examples can make classically difficult computations easier to predict. Constructed advantages depend on the task, representation and comparison.'),
 ('B3','Huang et al. (2022). Quantum advantage in learning from experiments.','https://arxiv.org/abs/2112.00778',
  'Theory and quantum experiments establish advantages for specified quantum-data learning tasks. Quantum access and the permitted measurements matter; this is not an MNIST speedup.'),
 ('B4','Cong, Choi & Lukin (2019). Quantum convolutional neural networks.','https://arxiv.org/abs/1810.03787',
  'A structured quantum circuit model demonstrated for quantum phases and error correction. Its convolution and pooling act on quantum states, not ordinary image arrays.'),
 ('B5','McClean et al. (2018). Barren plateaus in quantum neural network training landscapes.','https://arxiv.org/abs/1803.11173',
  'Certain sufficiently random circuit families have exponentially suppressed gradient information. The assumptions matter; the result is not a claim that every small circuit is untrainable.'),
 ('B6','Schuld (2021). Supervised quantum machine learning models are kernel methods.','https://arxiv.org/abs/2101.11020',
  'The kernel viewpoint clarifies the role of a fixed quantum feature map. Training and generalisation claims require the paper’s assumptions; learned encodings need separate analysis.'),
 ('B7','Lewis, Gilboa & McClean (published 2025; Nature Communications 17, 1341, 2026). Quantum advantage for learning shallow neural networks with natural data distributions.','https://www.nature.com/articles/s41467-025-68097-2',
  'A theoretical separation in a quantum statistical-query access model for specified functions and distributions. It is not a demonstrated speedup for ordinary stored images.'),
 ('B8','Singh, Jin & Merz Jr. (2026). Benchmarking MedMNIST dataset on real quantum hardware.','https://doi.org/10.1038/s41598-026-35605-3',
  'Classical training followed by hardware inference with small circuits illustrates feasibility on compressed medical-image inputs. Parameter counts and accuracy do not establish an end-to-end computational advantage.'),
 ('D1','LeCun, Cortes & Burges. MNIST handwritten-digit database; dataset description.','https://www.tensorflow.org/datasets/catalog/mnist',
  '60,000 training and 10,000 test images, each 28 by 28 pixels. The course uses the standard dataset, not the smaller scikit-learn digits dataset.'),
]

def section(title, text, slides, equation=None):
    return dict(title=title, paragraphs=text.strip().split('\n\n'), slides=slides, equation=equation)
def exercise(question, answer): return dict(question=question,answer=answer)
def module(id,title,lead,outcomes,sections,exercises,takeaway,sources,refs):
    return dict(id=id,title=title,lead=lead,outcomes=outcomes,sections=sections,exercises=exercises,takeaway=takeaway,sources=sources,refs=refs)

MODULES = [
module('01-why-qml','Why quantum machine learning?','Start with the learning task and the physical form of the data.',
 ['Separate classical data, quantum data and classical learning used for quantum science.','Describe several possible benefits without treating any as automatic.','State why classical ML is the operational starting point for ordinary images.'],[
 section('Three different conversations',
 '''In ordinary supervised learning we receive examples and labels, fit a model, and ask it to predict labels for new examples. MNIST supplies classical pixel values and digit labels. A quantum classifier for MNIST must first convert some representation of those numbers into quantum operations. The input is not already a quantum image.

 In learning from quantum data, the input can instead be a physical quantum state from an experiment. Processing several copies coherently can provide access that is lost when each copy is measured separately. A third activity uses entirely classical machine learning to calibrate a quantum device or approximate a quantum system. All three are useful research directions, but they make different claims.''',
 ['Classical images processed by a quantum model','Quantum states processed before measurement','Classical ML used for quantum science']),
 section('What could make a quantum learner interesting?',
 '''A carefully designed quantum model might represent a useful similarity or distribution that is costly for classical computers to reproduce. A quantum processor might reduce the number of experiments needed to infer a property of a quantum system. A future fault-tolerant algorithm might accelerate a well-defined subroutine under appropriate input and output assumptions. These are reasons to investigate QML.

 The proposed benefit must be named. Better prediction on limited data, faster training, faster inference, fewer physical experiments and lower energy use are distinct outcomes. A model that uses fewer adjustable angles but more repetitions per prediction may improve one metric while worsening another. The word advantage is incomplete until the resource and comparator are specified.''',
 ['Useful structure matters more than Hilbert-space size','Prediction quality, runtime and sample complexity are different','State the comparator and the full resource budget']),
 section('Why classical ML remains the main choice',
 '''For classical images, established convolutional models already exploit locality and repeated visual patterns. Their training uses mature numerical libraries, automatic differentiation and efficient processors. Data pipelines, deployment, monitoring and retraining are well understood. A small classical baseline is inexpensive to build, inspect and improve.

 Replacing part of that pipeline with a quantum circuit adds encoding, repeated state preparation, measurement and hardware-access costs. These costs require a compensating benefit on the actual task. For this course’s MNIST problem the sensible default is a classical CNN. That is an evidence-based engineering choice, not a theorem that quantum learning can never help.''',
 ['Strong inductive bias for images','Mature training and deployment tools','Quantum overhead needs a demonstrated compensating benefit']),
 section('What our experiments can and cannot tell us',
 '''The first experiment trains a compact CNN to classify all ten digits using the original images. The second asks a different question: given a small, fixed 3-versus-8 dataset and four shared features, how do classical kernels, a quantum kernel and a trainable circuit compare? A small binary CNN provides an additional check using the same examples but their original pixels.

 Every quantum calculation in this package is a classical state-vector simulation. The reported results are actual executions of these programs; they are not measurements from a quantum processor. They teach modelling and fair comparison. They cannot establish a quantum runtime advantage or predict the performance of a large fault-tolerant device.''',
 ['Ten-class CNN: practical reference','Matched binary task: model comparison','All supplied quantum results are simulations']),
 ],[
 exercise('A team uses a classical neural network to calibrate qubit pulses. Has it demonstrated quantum machine learning advantage?','It has demonstrated classical learning applied to quantum technology. Any benefit should be compared with alternative calibration methods; the task does not by itself show that quantum computation improves machine learning.'),
 exercise('A model has 17 trainable parameters and another has 114. What further information is needed to decide which is cheaper?','Training examples, optimisation steps, circuit depth, shots, preprocessing, hardware time, classical work, inference volume and accuracy at the required operating point. Parameter count alone omits most of this cost.'),
 exercise('Why keep the all-digit CNN and the binary quantum experiment in separate tables?','Their labels, sample sizes and representations differ. Accuracy on an easier binary task cannot be presented as a direct improvement over ten-class recognition.'),
 ],'A promising mechanism is a hypothesis to test, not a performance result.',['states','cnn5429'],['B2','B3']),

module('02-classical-mnist','MNIST and the classical CNN','Build a reference that earns its place in the comparison.',
 ['Explain convolution, parameter sharing, pooling and a classifier head.','Separate training, validation and final testing.','Read measured learning curves, confusion matrices and seed variation.'],[
 section('Images, labels and a defensible split',
 '''MNIST contains 60,000 standard training images and 10,000 standard test images. Each image is a 28 by 28 grayscale array, and each label is an integer from zero to nine. Dividing pixels by 255 applies a fixed unit conversion; it does not estimate a statistic from the test set.

 We reserve a balanced 10,000-image validation subset from the original training set and train on the remaining 50,000. The official test set is held aside. We train for five epochs and choose the checkpoint with the lowest validation cross-entropy. Only that checkpoint is evaluated on the test set. Three predeclared initialisation seeds show some training variability on the same split; they do not measure variability over all possible datasets.''',
 ['50,000 training / 10,000 validation / 10,000 test','Checkpoint selection uses validation loss','Three seeds share one split; test is not a tuning set']),
 section('Why convolution is a useful assumption',
 '''A convolutional layer applies a small learned filter at many positions. The same coefficients can detect a short edge wherever it appears. Sharing the filter reduces the number of independent parameters compared with connecting every output to every input pixel. Multiple channels learn different patterns, and deeper layers combine earlier patterns.

 The operation commonly implemented in CNN libraries is cross-correlation, although it is called convolution. A ReLU supplies a nonlinear transformation. Max pooling reduces spatial resolution by retaining the largest activation in each small window. Neither operation guarantees complete translation invariance: boundaries, strides and the later classifier still matter.''',
 ['Local filters use image structure','Weight sharing reuses a detector across positions','ReLU supplies nonlinearity; pooling reduces resolution'],
 ('a[k,i,j] = ReLU(b[k] + sum W[k,c,u,v] x[c,i+u,j+v])',r'a_{kij}=\operatorname{ReLU}\!\left(b_k+\sum_{c,u,v}W_{kcuv}x_{c,i+u,j+v}\right)')),
 section('The reference architecture',
 '''The implemented network has two 3 by 3 convolutional layers with 8 and 16 output channels, padding that preserves each input size, and a 2 by 2 max pool after each layer. The spatial sizes are 28, 14 and 7. Flattening therefore gives 16 times 7 times 7 values. A 32-unit hidden layer feeds ten output logits.

 Cross-entropy converts the logits into a classification objective, and Adam updates the weights. This is a compact teaching adaptation of the CNN workflows in FYS-STK4155 and FYS5429. It is not a search for the best MNIST score. We deliberately retain a straightforward architecture whose dimensions and assumptions participants can check.''',
 ['1x28x28 to 8x14x14 to 16x7x7','784 flattened activations to 32 to 10 logits','Five epochs with Adam; no architecture search']),
 section('Read a result, not just a percentage',
 '''An accuracy value estimates performance on a particular sample and task. A confusion matrix shows which digits are confused. A validation learning curve distinguishes a still-improving run from one whose training loss improves while held-out performance deteriorates. Inspection of mistakes can reveal ambiguity, preprocessing problems or missing invariances.

 The supplied report records seeds, split indices, model sizes, selected epochs, timings and predictions. Timings describe this CPU and implementation, including validation in training time. They exclude installation and data acquisition and are not comparisons with QPU time. A deployable system would also require evaluation on the handwriting and image conditions of its intended users.''',
 ['Inspect confusion, loss curves and misclassified examples','Record the protocol alongside the score','MNIST performance is not a deployment guarantee']),
 ],[
 exercise('How many parameters are in the first 3 by 3 convolution with one input channel and eight output channels, including biases?','There are 8 times (1 times 3 times 3 + 1) = 80 parameters. Their reuse at different spatial positions does not create new trainable coefficients.'),
 exercise('Why is selecting the best epoch by test accuracy a problem?','The test labels then influence the choice of model. Repeated selection makes the reported test score optimistic. Use a validation set for that choice and reserve the test set for final evaluation.'),
 exercise('Would three seeds on one split establish that a 0.3 percentage-point improvement is reliable?','No. Seed variation is only one source of uncertainty. Inspect paired errors, sample size, repeated data splits or external datasets, and the effects of any hyperparameter search. The course reports this limited evidence without a universal significance claim.'),
 ],'A useful classical baseline includes a reproducible evaluation protocol.',['cnn4155','cnn5429'],['D1']),

module('03-encoding','From pixels to quantum states','Encoding is a modelling decision and a resource cost.',
 ['Connect amplitudes, measurement probabilities and expectation values.','Distinguish basis, angle and amplitude encoding.','Explain what four PCA features preserve and discard.'],[
 section('The minimum quantum vocabulary',
 '''A pure qubit state has two complex amplitudes whose squared magnitudes sum to one. Measurement in the computational basis produces a classical zero or one. Relative phases affect later interference, but one measurement does not reveal all amplitudes. A unitary gate changes the state linearly and preserves its norm.

 Several qubits can be entangled, meaning the joint state cannot be described as independent subsystem states. A four-qubit pure state has 16 amplitudes and is easy to simulate classically. The number of amplitudes grows exponentially, but neither this count nor the presence of entanglement proves that the particular learning task is hard classically.''',
 ['A measurement yields a sample','Gates are linear, norm-preserving operations','Sixteen amplitudes are easy to simulate'],
 ('|psi> = alpha|0> + beta|1>; P(1) = |beta|^2; |alpha|^2 + |beta|^2 = 1',r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,\quad P(1)=|\beta|^2,\quad |\alpha|^2+|\beta|^2=1')),
 section('Three ways to encode classical information',
 '''Basis encoding writes binary data into computational-basis states. Angle encoding uses numbers as rotation angles, possibly reusing wires over several layers. Amplitude encoding normalises a vector and places its entries into amplitudes. Each choice gives the learning model a different geometry and different access to information.

 Padding 784 pixels to 1,024 entries allows a formal ten-qubit amplitude representation. It does not load an arbitrary image in ten elementary operations. General state preparation costs can grow with the vector length, and preparing one state is not the same as preparing all training examples. Normalisation also discards an overall magnitude unless it is provided separately. Attractive asymptotic input assumptions must be stated explicitly.''',
 ['Basis: binary values; angle: rotations; amplitude: normalised vectors','784 pixels can fit in 10 amplitude qubits','Compact storage does not imply cheap state preparation']),
 section('Our four-feature route',
 '''The binary experiment keeps digits 3 and 8 and uses 600 training, 200 validation and 1,000 test images, equally divided between the classes. PCA is fitted only on the 600 training images. It finds four directions of high training-data variance. Each projected coordinate is divided by its training-set standard deviation and mapped smoothly into a bounded angle.

 Every feature-based classical and quantum model receives these same four angles. The PCA components, scaling statistics and explained-variance fractions are saved. PCA is unsupervised: a high-variance direction need not be the most discriminative one. Compression can remove digit details before any quantum circuit operates. The raw-image binary CNN tests a different representation of the same examples.''',
 ['PCA fit only on training images','Four shared angles for every feature-based model','Check compression against a raw-image baseline'],
 ('a_j = pi tanh(z_j / (2 s_j)); z = PCA(x); s fitted on training data',r'a_j=\pi\tanh\!\left(\frac{z_j}{2s_j}\right),\qquad z=\operatorname{PCA}_{\rm train}(x)')),
 section('Why encoding changes the hypothesis',
 '''For one qubit, a Y rotation encodes an angle into a state with cosine and sine amplitudes. For several independent wires, products of these amplitudes already generate nonlinear functions of the original features. Applying further data-dependent gates changes the feature map. Re-uploading data at several depths is therefore a representational choice, not simply repetition for its own sake.

 A fixed unitary applied at the end of every encoded state preserves every inner product. It cannot change a fidelity kernel, even if it creates entanglement. Our kernel map therefore re-encodes data between entangling blocks. This is an instructive example of checking algebra before attributing an improvement to a circuit diagram.''',
 ['Rotations yield trigonometric features','Data re-uploading changes the feature map','A common final unitary cancels from state overlaps'],
 ('<V phi(x) | V phi(x\')> = <phi(x) | phi(x\')>',r'\langle\phi(x)|V^\dagger V|\phi(x\prime)\rangle=\langle\phi(x)|\phi(x\prime)\rangle')),
 ],[
 exercise('A slide claims 784 pixels become ten qubits and therefore loading is exponentially faster. What is missing?','The state-preparation algorithm, data-access assumptions and number of preparations. Ten qubits describe the capacity of the normalised amplitude representation, not the cost of building it from arbitrary pixel values.'),
 exercise('Why not fit PCA on all available training and test images before making the split?','The test distribution would then influence the representation. Fit every learned preprocessing operation using the training subset only; apply the fitted transformation unchanged to validation and test data.'),
 exercise('For a product RY encoding, what is the squared overlap between angles a and b on one qubit?','It is cos squared of (a-b)/2. For independent wires the fidelity kernel is the product of these factors, giving a directly computable classical formula.'),
 ],'Inspect what the encoder costs, preserves and makes easy to learn.',['states','kernels'],['B2','B6']),

module('04-kernels','Quantum kernels and classical competitors','A quantum similarity can still feed a classical learning algorithm.',
 ['Explain a fidelity kernel and a support-vector classifier.','Estimate training and inference measurement costs.','Use an ablation to test whether entanglement contributes.'],[
 section('Learn from similarities',
 '''A kernel classifier compares a new example with selected training examples. A linear kernel compares vectors by their dot product. An RBF kernel decreases with squared distance, with a width parameter that controls how local the comparison is. The classifier also has a regularisation parameter that balances fitting and margin constraints.

 A fidelity quantum kernel compares encoded states using the squared magnitude of their overlap. This is the Hilbert-Schmidt inner product of their pure-state density matrices, so the exact Gram matrix is positive semidefinite. The optimiser that fits the SVM remains classical. Calling the full method a QSVM does not mean that every stage executes on a quantum computer.''',
 ['A kernel supplies similarity; an SVM fits the decision rule','Compare linear, RBF and quantum kernels','Exact fidelity Gram matrices are positive semidefinite'],
 ('K(x,x\') = |<phi(x)|phi(x\')>|^2 = Tr[rho(x)rho(x\')]',r'K(x,x\prime)=|\langle\phi(x)|\phi(x\prime)\rangle|^2=\operatorname{Tr}[\rho(x)\rho(x\prime)]')),
 section('From a circuit to an estimated number',
 '''If the encoder and its inverse are available, apply the first encoder and then the inverse of the second. The probability of an all-zero result equals the squared overlap. Repeating the circuit estimates that probability. This overlap-test description assumes pure states and ideal inverse operations; real noise changes what is measured.

 Finite samples introduce uncertainty into each kernel entry. Independently estimated entries may produce a matrix with small negative eigenvalues even when the exact kernel is valid. Symmetrisation and positive-semidefinite corrections may help an implementation but also change the estimator. They need to be reported rather than hidden inside a comparison.''',
 ['Encode, uncompute, count all-zero outcomes','Finite shots perturb kernel entries','Noise and matrix repair are part of the method']),
 section('A small model can require many circuit calls',
 '''For N training examples there are N(N-1)/2 distinct off-diagonal pairs. With 600 examples that is 179,700 pair evaluations. At 1,024 shots per pair, training-kernel construction alone would require 184,012,800 state preparations. That estimate assumes unit diagonal, symmetry and one measurement setting; it excludes validation, tuning and errors.

 Inference also costs work. Evaluating 1,000 test images against all 600 training examples would require 600,000 additional overlaps, although an SVM can use only its support vectors and some methods exploit further structure. The simulator computes overlaps by matrix multiplication; its measured runtime is not the hardware time for those repeated experiments.''',
 ['600 training examples: 179,700 distinct pairs','At 1,024 shots: 184 million preparations before validation','Inference and hyperparameter trials add costs']),
 section('The matched experiment',
 '''We compare linear and RBF SVMs, a product-state quantum kernel and a kernel with repeated encoding and CNOT entanglers. Each receives the same four angles and labels. Each kernel family receives nine predeclared configurations: regularisation choices and, when relevant, feature-map scale or RBF width. Validation accuracy chooses the configuration; the test set is used afterwards.

 The product-state circuit is an ablation. In this specific implementation its two repeated RY encodings combine into one doubled rotation, so its kernel also has an explicit product-of-cosines formula. If it performs well, that is evidence that a simple classical trigonometric similarity captures useful structure. If the entangled map wins on this split, that is a local modelling result requiring stronger tests before any advantage claim.''',
 ['Same split, same features, nine configurations per SVM family','Product-state kernel is an explicit classical ablation','Winning this small comparison is not a speedup proof']),
 ],[
 exercise('For N=100 training samples and 512 shots per distinct off-diagonal pair, how many preparations are required?','There are 100 times 99 divided by 2 = 4,950 pairs, hence 2,534,400 preparations. This omits validation, inference and other overheads.'),
 exercise('Does a classically difficult kernel automatically give a good classifier?','No. Its similarity must align with the labels and generalise from the available examples. A difficult kernel can be uninformative, concentrated or poorly conditioned.'),
 exercise('If the entangled kernel and product kernel have nearly equal test accuracy, what should be checked next?','Paired predictions and uncertainty, validation choices, more splits, the classical cost of each kernel, and whether the entangler changes the kernel algebraically. Do not conclude either universal usefulness or universal uselessness of entanglement.'),
 ],'Measure the contribution of the quantum component and include the cost of estimating it.',['kernels'],['B1','B6']),

module('05-variational','Trainable circuits and hybrid models','Follow encoding, measurement, loss and optimisation as one calculation.',
 ['Write the output of a variational quantum classifier.','Explain the parameter-shift rule and its assumptions.','Compare a trained quantum component with a classical replacement.'],[
 section('What the quantum neural network actually computes',
 '''An encoder prepares a data-dependent state, trainable gates transform it, and measurement gives an expectation or a sample. A classical readout maps that result to a score or probability. A classical optimiser changes the gate parameters using training examples and a loss. The resulting workflow is hybrid even when the prediction is called a quantum neural network.

 Gates do not replace ReLU activations: unitary evolution is linear in the state. Nonlinear dependence on classical inputs can enter through the encoding, repeated data injection, probability calculations and a classical output map. Making these operations explicit is more informative than identifying qubits with ordinary neurons.''',
 ['Encode, apply trainable gates, measure, fit a readout','A classical optimiser closes the loop','Unitary gates are not nonlinear activations'],
 ('f_j(x) = <psi|Z_j|psi>; p = sigmoid(sum_j w_j f_j + b)',r'f_j(x)=\langle\psi|Z_j|\psi\rangle,\qquad p=\sigma\!\left(\sum_jw_jf_j+b\right)')),
 section('Our small circuit',
 '''The model has four qubits and three layers. Each layer adds a trainable angle to each of the four input angles, applies Y rotations, then uses a ring of CNOT gates. Twelve rotation parameters plus four classical readout weights and a bias give seventeen trained numbers. We measure Z on each wire; each expectation lies between minus one and one. The four observables commute and can be estimated from the same measured bit strings. This readout also gives the no-entangler ablation access to all four input features.

 We train both the entangled version and a version with the CNOT gates removed. A small classical MLP receives the same four inputs. Each neural model is run with the same three stated seeds and a fixed training budget, selecting the checkpoint by validation loss. These budgets do not amount to exhaustive hyperparameter optimisation, and parameter counts are intentionally not treated as equal computational costs.''',
 ['Four qubits, three re-uploading layers','12 rotation angles + four readout weights + bias','Compare MLP and circuit without CNOTs']),
 section('How to differentiate a measurement',
 '''For a gate exp(-i theta P/2), with a Pauli generator P and one independent occurrence of its parameter, the derivative of an expectation is half the difference between two evaluations shifted by plus and minus pi/2. The circuit output, rather than the entire cross-entropy loss, is shifted. The ordinary chain rule then connects the output derivative to the loss.

 A parameter reused in several gates requires summing the contributions of its occurrences, or another valid generalised rule. Our implementation uses automatic differentiation of the exact state vector, and the notebook checks selected derivatives against parameter shifts and finite differences. This verifies the mathematical model but does not simulate the expense of estimating every gradient on hardware.''',
 ['Shift the expectation, then use the loss chain rule','Single-occurrence Pauli rotations have a two-evaluation rule','Autodiff on a simulator is not a hardware gradient cost'],
 ('d f/d theta = [f(theta+pi/2)-f(theta-pi/2)]/2',r'\frac{\partial f}{\partial\theta}=\frac{f(\theta+\pi/2)-f(\theta-\pi/2)}{2}')),
 section('Shots, gradients and trainability',
 '''For a plus-or-minus-one observable, the standard error of the sample mean is sqrt((1-f squared)/S), where S is the number of shots. The worst case is one over sqrt(S). An output accurate to one percent therefore needs about 10,000 shots for a one-standard-error target, not a guaranteed one-percent error bound.

 Certain random or highly expressive circuit families suffer barren plateaus: useful gradient information becomes exponentially hard to resolve as size grows. Local costs, structure and suitable initialisation can help particular designs but are not universal remedies. Our four-qubit training run neither demonstrates nor disproves asymptotic trainability. We separately vary shot count and a specified readout-flip probability after training, without claiming a complete device-noise simulation.''',
 ['Sampling uncertainty decreases as 1/sqrt(shots)','Small trainable examples do not establish scaling','Readout-noise experiment keeps the trained model fixed']),
 ],[
 exercise('Estimate the shifted-circuit shot count for one gradient update with 12 independent angles, batch size 32 and 1,024 shots per setting.','2 times 12 times 32 times 1,024 = 786,432 shots. This counts the two shifted evaluations for each circuit parameter and example, assuming one measurement setting. It excludes an unshifted forward pass, validation, readout-head work and mitigation.'),
 exercise('Can the parameter-shift rule be applied directly to a cross-entropy loss with no chain rule?','Generally no. The simple rule concerns an expectation with the stated generator spectrum. A nonlinear loss of that expectation requires the derivative of the loss with respect to the expectation.'),
 exercise('A hybrid CNN with a quantum head improves over a weak linear head. What further baseline is needed?','Replace the quantum head with an appropriately tuned classical nonlinear head while keeping the feature extractor, data splits and training opportunities comparable. Also compare against the original full CNN.'),
 ],'A hybrid model must justify its quantum component against a credible replacement.',['qnn','qnncode'],['B5']),

module('06-quantum-cnn','Quantum CNNs, quantum data and generative models','Related names can hide different inputs and different computational tasks.',
 ['Distinguish a quantum convolutional circuit from image quanvolution.','Explain why quantum data changes the opportunity.','Describe generative QML without promising a generic speedup.'],[
 section('What a quantum convolutional network means',
 '''A quantum convolutional architecture applies structured local operations to a register, then reduces the number of active degrees of freedom through a pooling procedure. Its hierarchy can be suited to structure across scales. It is not obtained simply by replacing every scalar multiplication in an image CNN with a quantum gate.

 The original QCNN work studies quantum-state phase recognition and quantum error correction [B4]. When an input is a many-body state already produced in an experiment, the circuit acts directly on that state. Turning classical images into such an input is an additional task that must be included in an image-classification comparison.''',
 ['QCNNs organise local quantum operations across scales','Pooling must be physically specified','Quantum-state inputs differ from classical pixel arrays']),
 section('Quanvolution and quantum classifier heads',
 '''In an image quanvolution scheme, a small circuit processes each classical pixel patch and returns measured features. A conventional classifier then combines these features. A separate hybrid design first uses a classical encoder or CNN and replaces its final head with a quantum circuit. Both are valid experiments, but neither is automatically the quantum-state QCNN just described.

 Consider a 28 by 28 image split into non-overlapping 2 by 2 patches. There are 196 patches. At 1,024 shots per patch, producing one set of jointly measurable patch features requires 200,704 state preparations per image. Fifty thousand training images would require over ten billion preparations even before iterative training. Fixed feature maps can cache outputs, and batching can reduce overhead, but the resource estimate remains central.''',
 ['Patch circuits create classical features for a later model','196 patches at 1,024 shots: 200,704 preparations per image','Compare with classical convolutions and random features']),
 section('Why quantum data is a distinct opportunity',
 '''If measurements destroy information needed for a later question, keeping information in a quantum memory can change what a learner can access. Joint processing of several copies can reveal properties unavailable to the same restricted strategy of separate measurements. This is a physical distinction, not a claim about fitting handwritten digits.

 Huang and colleagues establish sample-complexity advantages and quantum experiments for specified learning tasks [B3]. In assessing such work, identify how states are prepared, what quantum memory or joint measurements are allowed, and the classical comparator’s permitted access. The full experimental cost can still include preparation, calibration and processing, even when the number of required copies improves.''',
 ['Quantum access can preserve information lost by measurement','Sample complexity counts experimental copies','Specify the measurement and memory assumptions']),
 section('Sampling, generative models and future algorithms',
 '''A quantum Born machine samples bit strings with probabilities given by squared circuit amplitudes. A quantum Boltzmann model uses a quantum statistical model, with state preparation and expectation estimation as important difficulties. These approaches aim to model distributions, while a discriminative classifier predicts labels. Their losses and evaluation metrics need not be the same.

 Future error-corrected algorithms may help selected learning or linear-algebra subproblems. A useful analysis states the input access, condition number, precision, readout requirements and total logical resources. A difficult-to-sample distribution is not necessarily useful data, and a fast quantum subroutine is not automatically a faster learning pipeline. These topics are extensions; this first course implements kernels and variational classifiers rather than claiming a complete survey of all QML models.''',
 ['Born machines model distributions by circuit sampling','Distribution quality needs task-appropriate evaluation','Fault-tolerant promises require complete resource assumptions']),
 ],[
 exercise('Why should a quantum-state phase-recognition result not be advertised as faster MNIST classification?','The inputs, access model and desired outputs are different. Quantum phase recognition can act directly on a physical quantum state, whereas MNIST begins with classical pixels that must be encoded.'),
 exercise('How many preparations does a fixed quanvolutional feature map require for 100 images, 196 patches and 512 shots per patch?','100 times 196 times 512 = 10,035,200 preparations, assuming one measurement setting and no repeated training of the map. This omits readout and scheduling overhead.'),
 exercise('A circuit generates samples that are hard to reproduce classically. Does it generate useful training data?','Not necessarily. Its distribution must match or otherwise help the target task. Assess fidelity, diversity, coverage, downstream utility and total sampling cost against classical generative models.'),
 ],'Quantum data may offer a different access advantage; image QML must pay for encoding.',['qnn','qnncode'],['B3','B4','B7']),

module('07-evidence','Where we stand: evidence and limitations','Read the claim, the comparator and the accounting together.',
 ['Distinguish proofs, simulations, hardware demonstrations and practical advantage.','Interpret the course’s measured results without overclaiming.','Ask what evidence could change a classical-first decision.'],[
 section('Four kinds of evidence',
 '''A theorem proves a statement under assumptions. A simulation checks a model at accessible sizes using classical computation. A hardware experiment shows what a physical device accomplished under specified conditions. A practical advantage requires a useful task and a credible total-cost comparison against strong alternatives. One project can contribute several of these, but they are not interchangeable.

 This edition uses selected primary research checked on 2 December 2026. It is a dated teaching snapshot rather than an exhaustive literature review. The defensible conclusion for ordinary image tasks is that classical ML remains the practical default; it is not a claim that every possible quantum learning advantage has been ruled out.''',
 ['Proof, simulation, hardware and practical advantage differ','State the date and the scope of the evidence','Classical-first is a task-specific decision']),
 section('Two useful contemporary cases',
 '''A recent theoretical result gives a separation for specified learning problems in a quantum statistical-query framework [B7]. The quantum access assumptions belong to the result; the theorem does not establish a speedup for reading an ordinary image file and training a classifier.

 A 2026 MedMNIST study performs classical training followed by inference on quantum hardware using compressed image inputs [B8]. It demonstrates a feasible workflow, while its small circuits and parameter-count comparisons do not establish an end-to-end speedup. These examples motivate different research questions and should be discussed without merging them into a general claim that quantum computers now outperform CNNs.''',
 ['Theory: inspect the permitted data access','Hardware inference: distinguish training from testing','Parameter efficiency is not computational advantage']),
 section('Read the results supplied with this course',
 '''The results page records actual runs of the included programs. First inspect the ten-class CNN table. Then inspect the matched binary experiment, keeping its different task and data budget in view. All feature-based methods use the same fitted PCA representation. The binary CNN uses the same sample identities but retains the original pixels.

 Kernel models select among nine configurations. Neural models use fixed budgets and validation checkpoint selection, with three initialisations. The reported seed standard deviation is not a confidence interval over fresh datasets. Test errors are paired because the models see the same test images. No claim about small differences should ignore this pairing, selection budget or limited sample size.''',
 ['Read the task and split before the accuracy','Distinguish seed variation from sampling uncertainty','Retain predictions for paired error analysis']),
 section('What would make the next experiment convincing?',
 '''Start with a useful output, a strong classical baseline and a predeclared metric. Give all models an honest opportunity to be tuned. Include a classical replacement for the quantum component and a version without entanglers where meaningful. Track total training and prediction costs, including preprocessing, data loading, repetitions and device access.

 Repeat promising results across data splits and tasks, inspect failure modes, and test on hardware when the claim depends on hardware performance. Include uncertainty and negative results. A small simulation may justify further research because it exposes an interesting representation, but deployment should require evidence on the application’s actual inputs, accuracy requirements and operating budget.''',
 ['Predeclare the metric and competitive baseline','Ablate quantum components and account for the whole pipeline','Replicate before changing an operational system']),
 ],[
 exercise('A paper reports an accuracy gain on a simulated four-qubit model. Which claim is supported?','At most, a prediction improvement for the reported model and benchmark protocol. It does not establish a hardware runtime advantage, and its strength depends on the baselines, tuning, uncertainty and reproducibility.'),
 exercise('Why can training a quantum circuit on a classical simulator and testing it on hardware be useful without showing a speedup?','It tests whether a trained model survives device execution and reveals noise effects. The training cost remains classical, and a successful demonstration need not beat a classical system on total cost.'),
 exercise('A new result is better than the course’s benchmark. Should the course conclusion be ignored?','Examine whether it changes the task-relevant evidence: input access, comparator, metric, uncertainty and total resources. Update the dated snapshot when justified; neither dismiss the result by default nor generalise beyond its conditions.'),
 ],'Ask what was demonstrated, under which assumptions, and compared with what.',['kernels','qnn'],['B1','B7','B8']),

module('08-decisions','A practical decision and a research plan','Turn curiosity into a testable, proportionate next step.',
 ['Choose between a classical solution, a small QML study and a longer research effort.','Define a reproducible benchmark and a stopping rule.','Explain the promise and the present limits to a non-specialist colleague.'],[
 section('Begin with the application',
 '''Write the output that matters: a predicted digit, a property of a quantum state, a sampled distribution or an experimental parameter. State how an error affects the application. Accuracy may be insufficient when errors have unequal consequences; sensitivity, calibration, latency or sample cost can be more important.

 Identify the strongest affordable established method and implement it first. For classical images this usually means retaining a competent classical pipeline while testing new components separately. For quantum experimental data, the baseline may instead be a measurement protocol plus a classical estimator. Defining that baseline makes the possible quantum resource clearer.''',
 ['Name the input, output and cost of an error','Build the strongest affordable established approach','Quantum data may require a measurement-protocol baseline']),
 section('Design a minimal informative experiment',
 '''Choose a dataset size that the proposed model can actually process and document any reduction. Fix independent training, validation and test partitions. Learn preprocessing on training data only. Define a tuning budget and specify which component is quantum. Save split indices, versions, configurations, predictions and timing boundaries.

 A good first experiment asks one narrow question. For example: after holding the four-feature representation fixed, does changing the similarity improve generalisation enough to justify its estimation cost? Another asks whether a quantum-state protocol reduces the number of copies needed for a defined property. These questions lead to interpretable evidence even when the answer is negative.''',
 ['One narrow hypothesis per experiment','Preserve split indices, configurations and predictions','Negative results can resolve a useful uncertainty']),
 section('Set a decision rule before seeing the score',
 '''Specify what result justifies more work. An organisation might require a statistically credible accuracy gain at unchanged latency, or a reduction in physical measurements at fixed error. Set a resource ceiling and identify the most uncertain assumption. If data encoding already exceeds the available budget, a small improvement in an internal model metric may not be relevant.

 A stopping rule protects against endless tuning on a convenient benchmark. Stop, revise or move to a different task when the classical replacement performs equally well, the gain disappears across splits, or the required hardware resources exceed the agreed scope. Continuing research can still be worthwhile when a principled mechanism and a tractable unanswered question remain.''',
 ['Predeclare benefit, budget and uncertainty','Stop when the distinguishing contribution disappears','Separate scientific interest from a deployment case']),
 section('Explain the promise without the hype',
 '''A balanced explanation has three parts. First, quantum computation changes the representations, sampling and measurements available to a learning system. Second, useful gains require task structure and resource assumptions; quantum data provides particularly distinct opportunities. Third, ordinary classical ML remains the main practical option for tasks such as MNIST image recognition, and today’s small QML demonstrations should be interpreted within their scope.

 Participants finish with a one-page feasibility brief and a short explanation to a colleague. The aim is neither to sell every task as quantum nor to dismiss the field. It is to recognise when a new result answers a meaningful question and what experiment would make the next decision better informed.''',
 ['Explain a mechanism and its conditions','Keep classical competence while learning quantum methods','Finish with a testable next step']),
 ],[
 exercise('Draft a one-sentence hypothesis for the four-feature MNIST experiment.','Example: On a fixed 3-versus-8 split, the entangled fidelity kernel improves held-out balanced accuracy over both an RBF kernel and its product-state ablation under a stated selection budget. Separately estimate whether the improvement warrants the overlap-estimation cost.'),
 exercise('Name one reason to continue QML research even if the CNN wins the supplied MNIST exercise.','MNIST does not cover all learning tasks. Quantum-data access, structured scientific problems, new encodings or fault-tolerant algorithms may offer different opportunities. The next study must specify which opportunity it tests.'),
 exercise('Write a stopping rule for a three-week exploratory project.','Example: stop this model family if its improvement is inconsistent across predeclared splits or disappears when the quantum component is replaced by a tuned classical model; record the result and revisit only when the mechanism or resource assumptions change.'),
 ],'Keep the claim proportional to the evidence and make the next test concrete.',['cnn5429','kernels','qnn'],['B1','B2','B3']),
]

AGENDA = [
 ('Day 1','09:00-10:15','Why QML? Data, promises and the classical starting point'),
 ('Day 1','10:15-10:30','Break'),
 ('Day 1','10:30-11:45','MNIST and the classical CNN; inspect a training run'),
 ('Day 1','11:45-12:30','Lunch'),
 ('Day 1','12:30-13:45','From pixels to states; inspect PCA and encoding'),
 ('Day 1','13:45-14:00','Break'),
 ('Day 1','14:00-15:15','Kernels; reproduce the matched comparison'),
 ('Day 1','15:15-15:45','Capstone part 1: specify the task and baseline'),
 ('Day 2','09:00-10:15','Trainable circuits; gradients and measurements'),
 ('Day 2','10:15-10:30','Break'),
 ('Day 2','10:30-11:45','QCNNs, quantum data and generative directions'),
 ('Day 2','11:45-12:30','Lunch'),
 ('Day 2','12:30-13:45','Read the evidence; compare models and noise effects'),
 ('Day 2','13:45-14:00','Break'),
 ('Day 2','14:00-15:15','Practical decisions and research design'),
 ('Day 2','15:15-15:45','Capstone part 2: challenge and revise the feasibility brief'),
]

GLOSSARY = [
 ('Ablation','Remove or replace a component to test what it contributes.'),('Amplitude','A complex state coefficient; its squared magnitude gives a basis-measurement probability.'),
 ('Ansatz','A chosen family of parameterised trial circuits or states.'),('Balanced accuracy','The mean recall over classes; useful when class frequencies differ.'),
 ('Barren plateau','A setting where useful gradient information becomes extremely difficult to resolve as the system grows.'),('Encoding','The map from data to quantum state preparation or gate parameters.'),
 ('Entanglement','Joint quantum structure that cannot be expressed as independent subsystem states or their classical mixtures.'),('Fidelity kernel','The squared overlap of pure encoded states, used as a similarity.'),
 ('Generalisation','Prediction on new examples rather than merely fitting training examples.'),('Inductive bias','An assumption about the task encoded in a model or learning procedure.'),
 ('Logit','An unconstrained class score before converting scores to probabilities.'),('PCA','A fitted linear projection onto directions of high training-data variance.'),
 ('Parameter shift','A differentiation identity using shifted circuit expectations under stated generator assumptions.'),('Quantum data','Quantum states or processes supplied as physical inputs, rather than only classical descriptions.'),
 ('Shot','One preparation, circuit execution and measurement sample.'),('State-vector simulation','Classical numerical evolution of all pure-state amplitudes; it is not QPU execution.'),
 ('Validation set','Held-out data used for choosing settings or checkpoints.'),('Test set','Data reserved for final assessment after all stated choices are made.'),
]
