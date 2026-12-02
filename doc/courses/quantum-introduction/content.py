"""Canonical teaching content for the QTAI introductory course.

Run tools/build_quantum_course.py from the repository root to rebuild HTML,
editable LaTeX, and the optional notebook. No external Python packages needed.
"""

TITLE = 'A clear introduction to quantum technologies'
DATE = '1 December 2026'
AUTHOR = 'Morten Hjorth-Jensen | QTAI'
SOURCE_ROOT = 'https://github.com/CompPhysics/QuantumComputingMachineLearning'
SOURCE_COMMIT = '47cd489e91ada5accc586586ad5894086131045f'

def section(title, *paragraphs, equation=None, technical=None):
    return dict(title=title, paragraphs=list(paragraphs), equation=equation, technical=technical)

def exercise(question, answer):
    return dict(question=question, answer=answer)

MODULES = [
dict(id='01-landscape', title='What quantum technologies are for', time=45,
     lead='Start with a useful question, then identify the quantum resource that could help answer it.',
     outcomes=['Distinguish computing, simulation, sensing and communication.', 'Explain why a large quantum state space does not guarantee a useful speedup.', 'Turn a broad technology claim into a measurable task.'],
     sources=[('FYS5419 week 1: overview and limits of quantum speedups', 'doc/src/week1/week1.do.txt')],
     sections=[
       section('A technology family, not a single machine',
         'Quantum technologies deliberately prepare, control or measure quantum systems. A quantum computer processes information through controllable quantum operations. A quantum simulator reproduces selected features of another quantum system. A quantum sensor turns an interaction with a field, time or another physical quantity into a measurable signal. Quantum communication transfers quantum states or uses them within a communication protocol.',
         'These activities share physical ideas but have different objectives. A magnetic sensor does not need to run a chemistry algorithm. A useful quantum simulator need not implement every operation of a universal computer. Ask first: what physical quantity or computational output do we actually need?'),
       section('The three ideas we will use throughout',
         'Superposition describes a state relative to a chosen measurement basis. Its amplitudes carry both magnitude and phase. Interference makes phase differences observable by combining amplitudes before measurement. Entanglement describes joint states whose correlations cannot be reproduced by assigning separate quantum states to each subsystem, even allowing classical mixtures.',
         'We will build these ideas through experiments with one and two qubits. No prior quantum mechanics or programming is required for the main course. The mathematical boxes and Python notebook are optional extensions. Symbols are introduced where they are needed.'),
       section('Why quantum simulation is interesting',
         'A general pure state of n qubits has 2 to the power n complex amplitudes. A direct classical state-vector calculation must store and manipulate those amplitudes. This motivates using one controllable quantum system to study another, for example to estimate selected energies or correlations in a model of matter.',
         'The size of this mathematical description is not a proof that every problem is hard classically. Many useful states have structure that classical approximations, tensor networks or specialised algorithms can exploit. Nor can a quantum computer reveal all its amplitudes in a single measurement. A useful algorithm must prepare the state efficiently and extract the particular answer we need.'),
       section('Four example questions',
         'Computing: can we estimate a molecular energy to an agreed accuracy within an affordable total runtime? Simulation: can a controllable spin system reveal correlations in an interacting model? Sensing: can we detect a small change in magnetic field at the required distance and bandwidth? Communication: can a specific protocol distribute keys or entanglement under stated loss and trust assumptions?',
         'For each, name a classical or established alternative. Compare the complete workflow: preparation, acquisition, computation, calibration and interpretation. A convincing demonstration of a quantum effect is valuable scientific evidence, but it does not by itself establish a practical advantage for an organisation.'),
       section('A working vocabulary for evidence',
         'Use four separate descriptions: a theoretical principle; a controlled laboratory demonstration; a prototype tested on a representative task; and a system that meets an operational requirement. Moving between them needs evidence. This course teaches how to ask for that evidence rather than assigning a universal readiness score to an entire field.',
         'Throughout the day, keep one use case in mind. Write down the desired output, a measurable success criterion and the strongest alternative you know. We will revisit this brief after learning how states, measurements and noise constrain the task.')
     ],
     takeaway='Choose the task and comparison before choosing the technology.',
     exercises=[
       exercise('Classify these tasks: estimating a ground-state energy; detecting a weak magnetic field; distributing a cryptographic key using a quantum protocol. What output does each produce?', 'Energy estimation belongs to computing or simulation and returns an energy estimate with uncertainty. Field sensing returns an estimate of a physical quantity. Quantum key distribution produces shared key material under a security model; it does not by itself encrypt all subsequent data or secure the endpoints.'),
       exercise('A supplier says: "Our 60-qubit system represents more than a billion billion amplitudes, so it solves our optimisation problem faster." What is missing?', 'The size of the state space does not establish runtime advantage. Ask for the algorithm, state preparation, problem instances, required accuracy, error treatment, total repetitions and a fair classical benchmark. Ask what measurement reveals the proposed answer.')
     ], lab=None,
     slides=[
       ('Begin with the question', ['What output do we need?', 'What accuracy, time and cost would make it useful?', 'Which established method must it improve on?']),
       ('One family, different jobs', ['Computing: process information.', 'Simulation: study a model quantum system.', 'Sensing: estimate a physical quantity.', 'Communication: transfer states or distribute a resource.']),
       ('Three concepts for the day', ['Superposition: amplitudes relative to a basis.', 'Interference: phase differences change probabilities.', 'Entanglement: a property of the joint state.']),
       ('Large state space, limited readout', ['A general n-qubit pure state has 2^n amplitudes.', 'One computational-basis measurement returns n bits.', 'Structured states can be tractable classically.', 'Advantage needs an efficient algorithm and a fair comparison.']),
       ('Discuss the claim', ['"More qubits means our optimisation is faster."', 'Name the missing algorithm, accuracy and baseline.', 'Separate principle, demonstration, prototype and operational use.'])
     ]),
dict(id='02-qubits', title='Qubits, measurement and interference', time=45,
     lead='A qubit is a controllable quantum system. A measurement is one sample, not a readout of all its amplitudes.',
     outcomes=['Interpret probabilities for a one-qubit state.', 'Distinguish a coherent superposition from a random mixture.', 'Explain why repeated state preparation is needed to estimate a probability.'],
     sources=[('FYS5419 week 1: states, gates and measurements','doc/src/week1/week1.do.txt'), ('FYS5419 week 2: density matrices and composite systems','doc/src/week2/week2.do.txt')],
     sections=[
       section('Two labels, many possible preparations',
         'A qubit uses two distinguishable reference states, written |0> and |1>. Depending on the device, these might be two atomic levels, two spin states or two levels of a superconducting circuit. These labels describe the information basis; they are not a universal specification of the hardware.',
         'A pure state can be written as a combination of the two basis states. Alpha and beta are probability amplitudes. Their squared magnitudes give probabilities when we measure in this basis. Normalisation means those probabilities add to one.',
         equation=('|ψ⟩ = α|0⟩ + β|1⟩;  P(0) = |α|²,  P(1) = |β|²',r'|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,\qquad |\alpha|^2+|\beta|^2=1,\quad P(1)=|\beta|^2.')),
       section('A shot is a complete experimental repetition',
         'For our examples, one shot means prepare the input state, apply the chosen operations and measure. To estimate a probability we repeat that whole sequence. If 300 of 400 independent shots return 1, our estimated probability is 0.75. It is an estimate, not an exact property read directly from the device.',
         'In this example the approximate sampling standard error is 0.022, or about 2.2 percentage points. Multiplying the number of independent shots by four roughly halves this error. This improvement addresses random sampling uncertainty; repeating an incorrectly calibrated experiment does not remove its systematic bias.',
         equation=('p̂ = N₁/N;  SE(p̂) ≈ √[p̂(1 − p̂)/N]',r'\hat p=N_1/N,\qquad \operatorname{SE}(\hat p)\simeq\sqrt{\hat p(1-\hat p)/N}.'),
         technical='The normal approximation is useful away from probabilities 0 and 1 with sufficiently many samples. Near these endpoints or for small samples use a suitable binomial interval, such as Wilson or an exact interval; an observed frequency of zero does not prove the true probability is zero.'),
       section('A fair coin is an incomplete analogy',
         'The plus state and an equal random mixture of |0> and |1> both give 50:50 outcomes in the computational, or Z, basis. Yet they respond differently to a later operation. The plus state has a definite relative phase that permits interference. The mixture represents incoherent alternatives and has no such relative phase.',
         'Apply a Hadamard gate, H, before measuring. It maps the plus state to |0>, so an ideal experiment always returns 0. The equal mixture remains 50:50. We have changed the measurement basis, revealing information that the first measurement could not distinguish.',
         equation=('|+⟩ = (|0⟩ + |1⟩)/√2;  H|+⟩ = |0⟩',r'|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2},\qquad H|+\rangle=|0\rangle.')),
       section('Phase becomes visible through interference',
         'Start in |0>, apply H, introduce a relative phase between the two components, then apply H again. With zero relative phase the state returns to |0>. With a phase of pi it ends in |1>. At intermediate phases the outcomes are probabilistic. This simple sequence is an interferometer.',
         'Before the final H, every phase in this example gives equal Z-basis probabilities. The final H converts phase information into a population difference that can be measured. Changing a common phase multiplying the entire state has no observable effect; changing a relative phase can matter.',
         equation=('After H, phase φ, H:  P(1) = sin²(φ/2)',r'P(1)=\sin^2(\phi/2)=\frac{1-\cos\phi}{2}.'),
         technical='The browser lab adds a visibility parameter v. Its model replaces the off-diagonal entries of the density matrix by v times their coherent values. Then P(1) = (1 - v cos(phi))/2. This models dephasing of this particular state, not every possible hardware error.'),
       section('What the experiment does and does not show',
         'A histogram shows frequencies obtained from repeated measurements under a specified preparation and basis choice. It does not display an unknown wavefunction. To infer more properties of a state we need additional measurement settings and enough repeated preparations.',
         'Try the interference lab at zero phase with visibility one, then visibility zero. Predict the result before sampling. Change the number of shots and compare the observed fraction with the exact model probability. The lab simulates a mathematical model in your browser; it is not connected to quantum hardware.')
     ],
     takeaway='Probabilities describe outcomes; relative phase controls interference.',
     exercises=[
       exercise('A state has amplitudes sqrt(3)/2 for |0> and 1/2 for |1>. What is P(1), and how many 1 outcomes do you expect from 400 independent preparations?', 'P(1) = 1/4, so the expected count is 100. The actual count fluctuates; its binomial standard deviation is sqrt(400 x 0.25 x 0.75), about 8.7.'),
       exercise('Both a plus state and a 50:50 mixture give random Z-basis outcomes. How can we distinguish their preparations?', 'Apply H before Z measurement. The ideal plus state returns 0 with probability one, while the equal mixture still gives 50:50 outcomes. A single outcome is insufficient to identify an arbitrary preparation, but repeated measurements distinguish these models statistically.'),
       exercise('An experiment uses 100 shots. How many independent shots give approximately half the sampling error at the same probability?', '400 shots, because sampling error scales as 1/sqrt(N). This does not automatically halve calibration error or drift.')
     ], lab='interference',
     slides=[
       ('A qubit and its measurement', ['|0> and |1> label a chosen basis.', 'Amplitudes have magnitude and phase.', 'Squared magnitudes give measurement probabilities.']),
       ('Prepare, operate, measure, repeat', ['One shot is one complete repetition.', '300 ones in 400 shots estimates P(1) = 0.75.', 'Sampling standard error is about 0.022.', 'Four times as many shots roughly halves sampling error.']),
       ('Superposition versus a mixture', ['Both can look 50:50 in one basis.', 'A coherent plus state has a definite relative phase.', 'A Hadamard before readout distinguishes the two preparations.']),
       ('The simplest interferometer', ['Prepare |0>; apply H; add relative phase; apply H.', 'P(1) = sin^2(phi/2) for the ideal sequence.', 'Global phase is unobservable; relative phase can matter.']),
       ('Try it before explaining it', ['Predict the output at phase 0, pi/2 and pi.', 'Compare visibility one and zero.', 'Compare 100 shots and 1000 shots.'])
     ]),
dict(id='03-entanglement', title='Two qubits and entanglement', time=45,
     lead='Entanglement belongs to the joint state. Correlated outcomes in one basis are not enough to identify it.',
     outcomes=['Follow a two-gate Bell-state preparation.', 'Distinguish global purity from the mixed state of a subsystem.', 'Explain why entanglement does not send a controllable message instantaneously.'],
     sources=[('FYS5419 week 2: tensor products and entanglement','doc/src/week2/week2.do.txt'),('FYS5419 week 3: Bell states and reduced density matrices','doc/src/week3/week3.do.txt'),('FYS5419 week 4: gates','doc/src/week4/week4.do.txt')],
     sections=[
       section('Keep track of both systems',
         'Two qubits have four computational basis labels: |00>, |01>, |10> and |11>. In this course the left label is qubit A and the right label is qubit B. The state |01> means A is in 0 and B is in 1. This ordering is also used in the notebook.',
         'A pure product state can be written as a state of A times a state of B. A pure entangled state cannot. For mixed states the corresponding distinction is more general: a separable state is a classical mixture of product states. Randomness, by itself, is not entanglement.'),
       section('Prepare a Bell pair',
         'Start with |00>. Apply H to A, giving equal amplitudes for |00> and |10>. Then apply a controlled-NOT, with A as control and B as target. This gate flips B when A is 1. The resulting Bell state has equal amplitudes for |00> and |11>.',
         'In an ideal Z-basis measurement the two results agree, with 00 and 11 each occurring half the time. Each individual result is random. The whole pair is in a pure state even though either subsystem, considered alone, has a mixed state.',
         equation=('|Φ⁺⟩ = (|00⟩ + |11⟩)/√2;  ρA = ρB = I/2',r'|\Phi^+\rangle=\frac{|00\rangle+|11\rangle}{\sqrt2},\qquad \rho_A=\rho_B=I/2.'),
         technical='The full density matrix is rho_AB = |Phi+><Phi+| and satisfies Tr(rho_AB^2) = 1. The reduced state is rho_A = Tr_B(rho_AB) = I/2, with Tr(rho_A^2) = 1/2. Its entropy is one bit, while the joint pure-state entropy is zero. Subsystem entropy measures entanglement for a pure bipartite state; it is not a general entanglement measure for arbitrary mixed joint states.'),
       section('Correlations in two bases',
         'Compare the Bell pair with a classical preparation that produces |00> or |11> at random. Their Z-basis histograms are identical. This alone does not establish entanglement. Now measure both qubits in the X basis, implemented by applying H to each before Z readout.',
         'The ideal Bell pair again gives matching outcomes: ++ or --, each with probability one half. The classical mixture gives all four X-basis pairs with equal probability. These predictions distinguish the two specified preparations. Demonstrating entanglement in an unknown noisy device requires a valid witness or suitable state characterisation with statistical and device assumptions; two matching histograms are not a device-independent Bell test.'),
       section('Why this is not faster-than-light communication',
         'If A is measured, the state assigned to B conditional on A\'s recorded result changes. But someone with access only to B still sees random outcomes and cannot infer which result A obtained. Averaging over A\'s unannounced outcomes leaves B\'s local state unchanged.',
         'To compare their records or use the correlation in a communication protocol, the parties need ordinary classical communication. Entanglement is a resource for protocols, not a way to choose a distant measurement outcome.'),
       section('Why the distinction matters in practice',
         'Entangling operations connect parts of a quantum computation and can create sensing resources. They also require control of interactions and can introduce errors. A useful experiment must preserve the relevant correlations long enough to perform the task.',
         'Use the Bell-pair lab to switch between the entangled state and the classical mixture, and between Z and X measurements. First write down which observations should change. Treat simulated agreement with the model as a learning exercise, not an experimental certification of entanglement.')
     ],
     takeaway='A Bell pair is globally pure, locally mixed, and cannot transmit a chosen outcome.',
     exercises=[
       exercise('A device produces only 00 and 11 with equal frequency in Z measurements. Has it demonstrated entanglement?', 'No. The separable classical mixture of |00> and |11> has the same distribution. Additional well-characterised measurements are needed. For the two models in the course, X-basis measurements distinguish them.'),
       exercise('For the ideal Bell pair, give the joint and single-qubit purities. Is "pure" the same as "product"?', 'The joint purity is 1 and each reduced purity is 1/2. The Bell pair is pure and entangled. Pure describes a state with no classical mixture; product describes factorisation across subsystems. They are different properties.'),
       exercise('Alice measures her half of the Bell pair. Can Bob infer Alice\'s outcome from his local statistics without receiving a message?', 'No. His unconditioned local state remains I/2. Their correlated results become useful when the records are compared through an ordinary communication channel.')
     ], lab='bell',
     slides=[
       ('Two qubits, four labels', ['Use |00>, |01>, |10>, |11>.', 'The left qubit is A; the right qubit is B.', 'Pure product states factorise. Pure entangled states do not.']),
       ('Create a Bell pair', ['Prepare |00>.', 'Apply H to A.', 'Apply CNOT with A controlling B.', 'Result: (|00> + |11>)/sqrt(2).']),
       ('Pure together, mixed separately', ['The Bell pair is a pure joint state.', 'Either individual qubit has state I/2.', 'Pure is not a synonym for product.', 'Local randomness is not itself proof of entanglement.']),
       ('One basis is not enough', ['Bell state and classical 00/11 mixture agree in Z.', 'In X: Bell outcomes match; mixture gives four equal outcomes.', 'A device-independent Bell test requires more than this comparison.']),
       ('No instantaneous message', ['Individual outcomes are random.', 'Unannounced local operations do not change distant local statistics.', 'Using shared correlations still requires a protocol and classical communication.'])
     ]),
dict(id='04-computing', title='Computing, simulation and hybrid algorithms', time=45,
     lead='Follow a complete quantum-classical calculation and see exactly where measurement, optimisation and comparison enter.',
     outcomes=['Explain the role of gates, preparation and readout in a circuit.', 'Describe the variational quantum eigensolver (VQE) loop.', 'Identify the conditions missing from a blanket quantum-advantage claim.'],
     sources=[('FYS5419 week 4: gates and simple Hamiltonians','doc/src/week4/week4.do.txt'),('FYS5419 week 5: VQE and the variational principle','doc/src/week5/week5.do.txt'),('FYS5419 week 6: finite-shot measurements','doc/src/week6/week6.do.txt')],
     sections=[
       section('A circuit is a controlled experiment',
         'A circuit specifies state preparation, an ordered sequence of gates, and measurements. An ideal gate is a reversible transformation of the quantum state. Real gates are physical control operations with limited accuracy. Measurement settings determine which quantities can be estimated.',
         'Digital quantum simulation represents dynamics using sequences of gates. Analogue quantum simulation instead engineers a physical system whose interactions reproduce selected features of a target model. Both approaches need calibration and validation; neither bypasses the need to define the observable of interest.'),
       section('A small energy problem',
         'The Hamiltonian is the operator representing energy. For a simple one-qubit model, combine a Z contribution with half an X contribution. Prepare a trial state using a rotation about the y axis. The rotation angle controls the relative weights of |0> and |1>.',
         'The exact expectation value is a smooth function of the angle. Its minimum is minus the square root of 1.25, about -1.118 in the chosen energy units. This example is deliberately easy to solve classically, so we can check every step of a hybrid workflow.',
         equation=('ℋ = Z + 0.5X;  E(θ) = cos θ + 0.5 sin θ;  E₀ = −√1.25',r'\mathcal H=Z+\tfrac12X,\quad |\psi(\theta)\rangle=\cos(\theta/2)|0\rangle+\sin(\theta/2)|1\rangle,\\ E(\theta)=\cos\theta+\tfrac12\sin\theta,\qquad E_0=-\sqrt{1.25}.'),
         technical='For this ansatz a minimum is theta = pi + arctan(0.5), modulo 2 pi. H denotes a Hadamard gate elsewhere; the calligraphic H in the equations denotes the Hamiltonian. X and Z are Pauli observables with outcomes +1 and -1.'),
       section('The VQE loop',
         'Choose an angle and prepare the trial state. Estimate the Z expectation by repeated Z measurements. Use separately prepared copies, apply H before readout, and estimate X. Combine these averages to estimate the energy. A classical optimiser then proposes another angle. Repeat until the chosen stopping criterion is met.',
         'For the coding exercise, a reproducible grid search plays the role of the classical optimiser. It is transparent and adequate for one angle. The grid-search minimum is a discretised result, not evidence that every VQE optimisation reaches the exact ground state. Larger problems introduce many parameters, measurement groups and a much harder optimisation landscape.'),
       section('What the variational principle actually guarantees',
         'For a physical normalised trial state, its exact energy expectation is at least the true ground-state energy. It provides an upper bound on the ground-state energy. Equality requires that the trial family can represent a ground state and that the search reaches it.',
         'A finite-shot estimate can fall below the exact ground-state energy through sampling fluctuations. Selecting the lowest among many noisy trials also introduces selection bias. Re-evaluate a selected parameter with independent shots, report uncertainty, and compare with the exact answer when it is available.',
         equation=('Exact expectation: E(θ) ≥ E₀',r'\langle\psi(\theta)|\mathcal H|\psi(\theta)\rangle\geq E_0.'),
         technical='For independent Z and X sampling with N_Z and N_X shots, Var(E_hat) = (1 - <Z>^2)/N_Z + 0.25(1 - <X>^2)/N_X. Noise mitigation and imperfect measurements can introduce further uncertainty or bias; the bound concerns the exact expectation for a physical state and the specified Hamiltonian.'),
       section('From the toy example to a relevant task',
         'For a proposed materials or chemistry calculation, ask how the problem is mapped to qubits, which accuracy is needed, how many measurement repetitions and optimisation steps are required, and which classical solver provides the reference. Include data preparation, hardware access and post-processing in cost and runtime.',
         'Quantum machine learning can use a similar hybrid loop, with a training loss replacing the energy. Data encoding, trainability, sample size and classical baselines then matter as well. Detailed QML, phase estimation and error-corrected algorithms belong in later technical QTAI courses; this introduction supplies the vocabulary for evaluating them.')
     ],
     takeaway='A hybrid loop is a workflow to test, not a guarantee of speed or accuracy.',
     exercises=[
       exercise('For the toy Hamiltonian, the exact energy at angle zero is 1 and at angle pi is -1. Can -1 already be the best possible energy?', 'No. The exact ground energy is about -1.118. The X term allows a lower-energy superposition. The minimum occurs at pi + arctan(0.5), about 3.605 radians.'),
       exercise('A finite-shot energy estimate is -1.14, below the exact value -1.118. Does this refute the variational principle?', 'No. The principle bounds the exact expectation, not each statistical estimator. Check the shot uncertainty and measurement assumptions. Independently evaluate the chosen parameters to avoid reporting only a lucky low fluctuation.'),
       exercise('Why measure both X and Z in the toy VQE?', 'The Hamiltonian contains both observables. Their expectation values must both be estimated. They do not share an eigenbasis, so this protocol uses different measurement settings on separately prepared copies.')
     ], lab='vqe',
     slides=[
       ('A circuit is a workflow', ['Prepare a state.', 'Apply controlled operations.', 'Choose a measurement basis.', 'Repeat enough times to estimate the output.']),
       ('A checkable energy problem', ['Hamiltonian: Z + 0.5 X.', 'Trial state: a y-axis rotation of |0>.', 'E(theta) = cos(theta) + 0.5 sin(theta).', 'Exact ground energy: -sqrt(1.25), about -1.118.']),
       ('VQE: the hybrid loop', ['Quantum: prepare and measure the trial state.', 'Classical: combine measurements into an energy estimate.', 'Classical: update parameters.', 'Repeat, then independently validate the result.']),
       ('An upper bound, with conditions', ['Exact trial-state energy is at least the ground energy.', 'The ansatz and optimiser may prevent reaching the ground state.', 'A finite-shot estimate can fluctuate below the bound.']),
       ('Ask for the whole cost', ['Encoding and state preparation.', 'Measurement shots and optimisation evaluations.', 'Noise treatment and uncertainty.', 'A strong classical baseline at equal accuracy.'])
     ]),
dict(id='05-sensing', title='Quantum sensing: turn phase into a signal', time=45,
     lead='A quantum system can measure its surroundings because an external signal changes its evolution.',
     outcomes=['Describe preparation, interrogation and readout in Ramsey sensing.', 'Explain the tradeoff between interrogation time and lost contrast.', 'Compare a Bell-pair sensor with two independent probes using matched resources.'],
     sources=[('FYS5419 sensing supplement: preparation, evolution and readout','doc/src/week5/Backup/sensing.do.txt')],
     sections=[
       section('Use the interaction instead of suppressing it',
         'A magnetic field can change the energy difference between two spin states. During a controlled waiting period this changes their relative phase. A final operation converts that phase into a difference in measurement probabilities. Repeated readout then gives information about the field.',
         'The same broad structure appears in frequency and time measurements. The sensor must couple to the desired signal, reject unwanted perturbations as far as possible, and have a calibrated readout. Sensitivity to the environment is useful only when we can distinguish signal from noise.'),
       section('A Ramsey sequence',
         'Prepare |0>, apply H to make a superposition, let a relative phase accumulate for time t, then apply H and measure. Define gamma as the angular-frequency shift per unit field, so the signal phase is gamma times B times t. With this convention there is no extra Planck constant in that expression.',
         'For the chosen readout convention, the ideal probability of outcome 1 is (1 - cos(phi))/2. A known reference phase lets us work near a steep part of the curve. Around phi = pi/2, a small change in field gives a first-order change in probability. A single probability does not determine an unrestricted field uniquely: the fringe is periodic and needs calibration, a prior range or multiple interrogation settings.',
         equation=('φ = γBt;  P(1) = [1 − cos φ]/2',r'\phi=\gamma Bt,\qquad P(1)=\frac{1-\cos\phi}{2}.'),
         technical='For M independent ideal repetitions at quadrature, local error propagation gives delta B approximately 1/(|gamma| t sqrt(M)). This is a local precision statement about a calibrated operating point, not a global field-estimation guarantee.'),
       section('Longer is not always better',
         'A longer interrogation accumulates more signal phase, but coherence can decay during the wait. A simple teaching model uses a contrast C(t) = exp(-t/T2). T2 is a chosen effective coherence time in this model, not a universal device constant. Real Ramsey decay can have another functional form and is often described with T2-star.',
         'At quadrature, reduced contrast worsens local precision by a factor 1/C. For fixed repetition count, the model sensitivity is best at t = T2. For fixed total interrogation time and negligible reset/readout overhead, the number of repetitions is approximately T/t; the optimum becomes t = T2/2. The constraint changes the answer.',
         equation=('P(1) = [1 − C cos φ]/2;  δB ≈ 1/(|γ|tC√M)',r'P(1)=\frac{1-C\cos\phi}{2},\qquad \delta B\simeq\frac{1}{|\gamma|tC\sqrt M}.'),
         technical='For a total time budget including dead time t_d, M is approximately T/(t+t_d). The optimum then depends on t_d as well as the measured coherence model. The lab uses dimensionless time t/T2 and shows a local-precision comparison at a calibrated quadrature point.'),
       section('A Bell pair as a sensing resource',
         'Prepare (|00> + |11>)/sqrt(2). If both qubits acquire the same signal phase, the relative phase of the pair becomes twice the single-qubit phase. Measure X on both qubits and combine the results into their parity, the product of the two plus-or-minus outcomes. Its ideal mean is cos(2 phi).',
         'At locally optimal operating points, one ideal Bell pair per round gives phase uncertainty 1/(2 sqrt(M)) after M rounds. Two independent ideal qubits per round give 1/sqrt(2M). Thus the Bell pair improves local precision by sqrt(2) for the same number of qubit interrogations, under ideal preparation and readout. This advantage is conditional, not automatic.',
         equation=('⟨X ⊗ X⟩Bell = cos(2φ)',r'\langle X\otimes X\rangle_{\rm Bell}=\cos(2\phi).'),
         technical='Under independent dephasing with single-qubit visibility C, the Bell coherence in this simple model is C^2. Local phase errors become 1/(2 C^2 sqrt(M)) for Bell pairs and 1/(C sqrt(2M)) for independent probes. At the same t and M, Bell pairs help only for C > 1/sqrt(2). Preparation overhead, correlated noise and different optimisation constraints can change the comparison.'),
       section('Translate sensitivity into a useful specification',
         'A useful sensor specification includes accuracy, precision, bandwidth, dynamic range, spatial resolution, drift, operating conditions and calibration. An impressive ideal sensitivity may not survive an unshielded environment or the distance from the target.',
         'Use the sensing lab to change interrogation time and contrast. Then compare two independent probes with one Bell pair at equal qubit count and equal repetitions. Discuss what changes if preparing entanglement takes additional time. The goal is to state the resource assumptions before claiming an improvement.')
     ],
     takeaway='Sensing gains depend on signal coupling, contrast and the resource budget.',
     exercises=[
       exercise('Why operate near a fringe slope rather than at the top of a cosine fringe?', 'Near quadrature, the probability changes linearly with a small phase shift, allowing local inference. At the extremum the first derivative vanishes and the sign of a small shift is ambiguous; the simple linear error-propagation formula is not appropriate there.'),
       exercise('For C = exp(-t/T2), find the best t with fixed M, and with fixed total time and negligible overhead.', 'For fixed M, minimise exp(t/T2)/t, giving t = T2. For fixed total time T, M = T/t and the objective is exp(t/T2)/sqrt(t), giving t = T2/2.'),
       exercise('With single-qubit contrast C = 0.6, do Bell pairs beat two independent probes in the stated independent-dephasing model at equal t and M?', 'No. The Bell/independent uncertainty ratio is 1/(sqrt(2) C), about 1.18. Bell pairs are worse in this model. With C = 1, the ratio is 1/sqrt(2), giving the ideal sqrt(2) improvement.')
     ], lab='sensing',
     slides=[
       ('Turn an interaction into a measurement', ['Prepare a superposition.', 'Let the signal accumulate relative phase.', 'Convert phase into a readout probability.', 'Repeat and infer the physical quantity.']),
       ('Ramsey sensing', ['Signal phase: phi = gamma B t.', 'Our readout gives P(1) = (1 - cos(phi))/2.', 'A calibrated reference phase selects a useful operating point.', 'Periodicity limits unambiguous inference.']),
       ('Time versus contrast', ['Model: C(t) = exp(-t/T2).', 'Longer time increases phase but reduces contrast.', 'Fixed repetitions: optimum t = T2.', 'Fixed total time, no overhead: optimum t = T2/2.']),
       ('A Bell-pair comparison', ['The pair acquires relative phase 2 phi.', 'Ideal local gain: sqrt(2) over two independent probes.', 'Compare equal qubit interrogations and repetitions.', 'Independent dephasing reduces Bell contrast to C^2.']),
       ('A useful sensor needs more than sensitivity', ['Calibration and systematic error.', 'Bandwidth and dynamic range.', 'Spatial resolution and target distance.', 'Drift, preparation time and operating environment.'])
     ]),
dict(id='06-readiness', title='Noise, hardware and an informed next step', time=45,
     lead='Bring the physics back to a practical decision: what should we learn, measure or test next?',
     outcomes=['Distinguish sampling noise, decoherence and systematic errors.', 'Explain physical versus logical qubits without equating qubit count with capability.', 'Write a small feasibility brief with a baseline and stopping rule.'],
     sources=[('FYS5419 week 1: platforms, requirements and limitations','doc/src/week1/week1.do.txt'),('FYS5419 weeks 5-6: measurement resources and hybrid workflows','doc/src/week6/week6.do.txt')],
     sections=[
       section('Different errors need different responses',
         'Finite-shot uncertainty is statistical variation from limited measurements. Decoherence changes the state through uncontrolled interactions with the environment. Gate errors alter the intended operation. Readout errors misidentify the outcome. Calibration drift makes the experiment change over time.',
         'Increasing shot count reduces independent sampling uncertainty. It does not automatically reverse decoherence or remove systematic bias. Report what was measured, how often, in which settings and under which calibrations. A high-confidence estimate of the wrong quantity is still wrong.'),
       section('Hardware is a set of tradeoffs',
         'Superconducting circuits use engineered electrical degrees of freedom; trapped ions and neutral atoms use selected atomic states; semiconductor spin devices use spins in solid-state structures; photonic approaches encode information in modes or properties of light. These are examples, not a ranking or exhaustive list.',
         'Useful comparison asks about connectivity, gate and readout performance, reset, loss, leakage, coherence, control overhead and the circuit or sensing protocol actually required. The same number of physical qubits can support very different experiments. A platform should be assessed against the intended workload with dated, reproducible evidence.'),
       section('Physical and logical qubits',
         'A physical qubit is a controlled device-level quantum system. A logical qubit is information encoded across physical systems so that selected errors can be detected and corrected. Error-correction measurements extract information about errors without directly reading out the protected logical state.',
         'The encoding is not a collection of perfect copies of an arbitrary unknown state; quantum states cannot in general be cloned. Protection requires extra physical resources, reliable operations, repeated checks and a decoding procedure. Error mitigation is different: it uses additional measurements or modelling to reduce bias in estimated outputs without providing full fault-tolerant protection.'),
       section('From a benchmark to a claim',
         'Specify the task family, instance sizes, accuracy and success probability. Count all relevant work, including classical preprocessing, data encoding, training or optimisation, queue or access time when relevant, repetitions and post-processing. State which costs the benchmark includes.',
         'Compare against an appropriate classical implementation with comparable tuning effort. A small model that is solved successfully validates a workflow, but cannot establish a useful scaling advantage. A performance claim should identify the regime and assumptions where the evidence applies.'),
       section('Make a feasibility decision',
         'A sensible next step may be learning the foundations, carrying out a classical reference calculation, testing a sensor under realistic conditions or building a small hybrid prototype. Choose the smallest experiment that resolves the most important uncertainty.',
         'Write a brief with seven entries: problem and output; baseline; quantum mechanism; resources and access; target metric; main uncertainty; and a go/no-go criterion. A negative result can be useful when it prevents a larger unsupported investment. The capstone asks you to defend this brief to another group.')
     ],
     takeaway='Ask what the next experiment would establish, and what result would stop the project.',
     exercises=[
       exercise('A field estimate is very repeatable but offset by a calibration error. Will a hundred times more shots solve the problem?', 'It reduces independent sampling standard error by roughly a factor of ten but does not remove the offset. Calibration, reference measurements and a model for the systematic error are needed.'),
       exercise('A device has more physical qubits than a competing device. What additional evidence is needed to compare a target algorithm?', 'Circuit connectivity and compilation cost; usable gate and readout error rates; coherence and leakage; repetitions; error treatment; logical resources if applicable; total runtime; and achieved task accuracy. Qubit count alone is insufficient.'),
       exercise('Draft a stopping rule for the toy energy experiment used as a training prototype.', 'Example: independently evaluate the chosen state with a predeclared shot budget; require agreement with the exact energy within a specified tolerance and uncertainty criterion. If it fails, investigate preparation, measurement and sampling before increasing problem size. Passing confirms this small workflow, not a computational advantage.')
     ], lab=None,
     slides=[
       ('Name the source of uncertainty', ['Sampling fluctuations: limited repetitions.', 'Decoherence: unwanted environmental interactions.', 'Gate and readout errors: imperfect operations.', 'Drift: the experiment changes over time.']),
       ('Compare hardware by the task', ['Connectivity and gate requirements.', 'Readout, reset, coherence and leakage.', 'Control overhead and usable circuit depth.', 'No universal ranking from physical-qubit count.']),
       ('Physical versus logical', ['Physical qubits implement the device.', 'Logical qubits encode protected information.', 'Error correction needs redundancy, checks and decoding.', 'Error mitigation is a different strategy.']),
       ('A claim needs a boundary', ['Task family and instance sizes.', 'Accuracy and success probability.', 'Complete resource accounting.', 'A credible classical or established baseline.']),
       ('Your next experiment', ['What uncertainty would it resolve?', 'What is the smallest useful test?', 'What would count as success?', 'What result would make you stop or change direction?'])
     ])
]

AGENDA = [('09:00-09:15','Welcome and diagnostic questions'),('09:15-10:00','What quantum technologies are for'),('10:00-10:45','Qubits, measurement and interference'),('10:45-11:00','Break'),('11:00-11:45','Two qubits and entanglement'),('11:45-12:30','Computing, simulation and hybrid algorithms'),('12:30-13:15','Lunch'),('13:15-14:00','Quantum sensing'),('14:00-14:15','Break'),('14:15-15:00','Noise, hardware and an informed next step'),('15:00-15:30','Capstone feasibility brief'),('15:30-15:45','Exit questions and discussion')]

CAPSTONE = [
 'Problem and output: define one physical measurement or computational result that matters.',
 'Baseline: name an established approach and its measured or estimated performance.',
 'Quantum mechanism: explain which state, interference effect, correlation or algorithm is relevant.',
 'Resources: list preparation, operations, repetitions, access, calibration and classical processing.',
 'Metric: state the accuracy, runtime, sensitivity or other quantity used to judge success.',
 'Main uncertainty: identify what the proposed experiment must resolve.',
 'Go/no-go rule: specify what result justifies continuing and what result changes the plan.'
]

GLOSSARY = [
 ('Amplitude','A complex coefficient in a quantum-state description; its squared magnitude contributes a measurement probability.'),
 ('Basis','The reference states used to describe a state or define measurement outcomes.'),
 ('Coherence','The phase relationships that permit interference in a specified basis.'),
 ('Entanglement','A joint-state property that cannot be represented as a classical mixture of product states.'),
 ('Expectation value','The average of an observable over repeated ideal preparations, weighted by the outcome probabilities.'),
 ('Hamiltonian','The operator representing energy and generating time evolution.'),
 ('Interference','The effect of adding amplitudes so relative phases change observable probabilities.'),
 ('Logical qubit','Quantum information encoded using physical systems and an error-correction scheme.'),
 ('Mixed state','A state described by a density matrix that is not a rank-one pure-state projector.'),
 ('Observable','A measurable physical quantity represented by a Hermitian operator.'),
 ('Pure state','A state represented by a single normalised state vector, up to an overall phase.'),
 ('Shot','One repetition of a specified preparation, operation and measurement sequence.'),
 ('Superposition','A linear combination of basis states, with amplitudes and relative phases.'),
 ('VQE','A variational quantum eigensolver: a hybrid approach to estimating low energies by optimising a trial state.')
]
