"""Canonical authored lessons for QTAI course 3; build HTML, workbook and slides."""
TITLE = 'Quantum computing & hybrid algorithms'
DATE = '2 December 2026'
TAGLINE = 'From molecular energies to constrained optimization.'

def section(title, paragraphs, equation=None):
    return dict(title=title, paragraphs=paragraphs, equation=equation)

def exercise(question, answer):
    return dict(question=question, answer=answer)

MODULES = [
dict(id='01-circuits', title='States, circuits and useful questions', day=1,
 lead='Start with a quantity you need, and a classical calculation you can trust.',
 outcomes=['Translate a two-qubit circuit into amplitudes and measurement probabilities.',
           'Separate a state-vector calculation from an experiment with shots.',
           'Specify an energy or optimization task before choosing an algorithm.'],
 sources=['FYS5419 weeks 1-4', 'QuantumComputing chapter 2'],
 sections=[
 section('Two application tracks, one hybrid pattern', [
  'In materials science the starting point is a physical model: a molecular electronic Hamiltonian, a lattice of interacting electrons, or an effective pairing interaction. We may want an energy difference, a correlation function, or a response to an external perturbation. In optimization the starting point is a cost, a set of admissible decisions, and a criterion for selecting a useful solution. The quantum state is an intermediate representation in both cases.',
  'This course develops both tracks on instances small enough to solve classically. A classical computer chooses circuit parameters, a circuit prepares a state, measurements estimate a cost, and the classical optimizer updates the parameters. First understand every step on a laptop. A large state space alone does not imply that a quantum algorithm prepares a useful state efficiently or reveals its amplitudes cheaply.']),
 section('Amplitudes, tensor products and conventions', [
  'A normalized state of n qubits has 2 to the power n complex amplitudes. Measurement in the computational basis returns one bit string, with probability equal to the squared modulus of its amplitude. Our NumPy implementation puts qubit 0 on the left: the basis is ordered 00, 01, 10, 11 for two qubits. Applying X to qubit 0 of 00 therefore produces 10.',
  'Use matrix multiplication and tensor products to check a small circuit before relying on a framework diagram. Unitary gates preserve norm. Global phase cannot change any measurement probability, while relative phase can change the outcome of later interference. A simulator stores amplitudes explicitly; hardware does not provide an instruction that prints them.'],
  ('|ψ⟩ = Σₓ aₓ|x⟩;  Σₓ |aₓ|² = 1;  Pr(x) = |aₓ|²', r'|\psi\rangle=\sum_x a_x|x\rangle,\qquad \sum_x|a_x|^2=1,\qquad p(x)=|a_x|^2')),
 section('A Bell state is a useful diagnostic', [
  'Apply H to qubit 0, then a controlled X from qubit 0 to qubit 1. Starting from 00 gives the equal superposition of 00 and 11. Ideal Z-basis samples contain only these two strings. This detects control-target and measurement-wiring mistakes, but a classically correlated mixture would give the same Z-basis histogram.',
  'To distinguish coherence, also measure correlations in complementary bases. The Bell state has XX and ZZ expectations of +1 and YY expectation of -1. The incoherent 00/11 mixture has no XX correlation. For a Y measurement, apply S-dagger first, then H, then measure Z; the combined matrix acting on the state is H times S-dagger. This temporal order matters.']),
 section('What the three-day course actually tests', [
  'The molecular exercise uses H2 in a specified minimal orbital basis. The many-body exercises use a half-filled Hubbard dimer and a four-level pairing model. The optimization exercise starts with the four-vertex cycle and continues with exactly-two-of-four asset selection. Every example includes an exact reference within its stated model.',
  'Small exact simulations test algebra, software conventions, ansatz restrictions, and sampling statistics. They do not establish a useful advantage over classical computation. The final brief asks what additional evidence would be needed for a larger chemistry, materials, or optimization project.'])],
 exercises=[
 exercise('What is the output of H on qubit 0 followed by CNOT(0,1), starting from 00?',
          'The state is (|00> + |11>)/sqrt(2). Each of these two strings has probability 1/2; the other two have probability zero. A finite sample need not contain equal counts.'),
 exercise('Can a 00/11 histogram alone establish entanglement?',
          'No. The equal classical mixture of 00 and 11 has the same histogram. An additional basis measurement, such as XX, distinguishes that mixture from the ideal Bell state.'),
 exercise('A simulated 30-qubit state has about one billion amplitudes. Can a hardware run return all of them in one shot?',
          'No. A computational-basis shot returns 30 classical bits. Recovering a general state requires many settings and samples; the exponential amplitude count is also a cost for a classical state-vector simulator.')],
 takeaway='Define the observable, the model and the reference calculation before discussing advantage.',
 notebook='01_qiskit_qdk.ipynb'),

dict(id='02-tools', title='The same calculation in Qiskit and QDK', day=1,
 lead='Use Appendix A to move from transparent matrices to tested quantum software.',
 outcomes=['Run Bell-state samples with Qiskit and Microsoft QDK locally.',
           'Check qubit order explicitly and convert Pauli labels correctly.',
           'Reproduce a one-qubit VQE energy in three implementations.'],
 sources=['QuantumComputing appendix1.tex, sections A.1-A.5', 'Notebooks/appendixA/appendix1.ipynb'],
 sections=[
 section('A small, reproducible environment', [
  'Extract the complete teaching package and follow its README. The core notebooks need NumPy, SciPy and Matplotlib; the introductory tools notebook additionally needs Qiskit and qdk. JupyterLab provides the notebook interface. The optional molecular-regeneration script uses PySCF and Qiskit Nature. A requirements file records versions used for this iteration.',
  'These lessons run on local simulators without IBM or Azure credentials. The QDK is the Quantum Development Kit; Q# is its quantum programming language, and Python drives the experiment. The notebook uses from qdk import qsharp. It sets the telemetry opt-out environment variable before importing QDK, as in the appendix.']),
 section('Build, sample and estimate in Qiskit', [
  'QuantumCircuit describes a circuit. Statevector is useful for debugging exact amplitudes and probabilities. StatevectorSampler produces finite-shot bit-string counts, and StatevectorEstimator evaluates observables represented as SparsePauliOp objects. With unitary circuits and default precision zero, the estimator computes exact expectations in a local simulation.',
  'A measured circuit is passed to the sampler; an unmeasured circuit and a Pauli observable are passed to the estimator. The notebook uses V2-style run inputs and reads data.meas.get_counts() for the measured circuit. The exact estimator is not a substitute for counting the measurement settings and shots needed on hardware.']),
 section('Q# operations and safe qubit reuse', [
  'A Q# operation allocates qubits with use, applies gates, and returns classical results or diagnostic events. MResetEachZ measures a register and resets it before release. Qsharp.run repeats the operation for a chosen number of shots; the notebook maps Zero to +1 and One to -1 for Pauli expectation values.',
  'For the exact debugging calculation, the Q# operation calls DumpMachine and Python reads the simulator amplitudes. The notebook labels this route explicitly as simulator-only. A second calculation uses Pauli measurements in Q# at fixed optimized angles, so learners can see the difference between exact optimization and finite-shot readout.']),
 section('Never infer bit order from a symmetric Bell state', [
  'A Bell state is unchanged by swapping its two qubits, so it cannot reveal an endian error. Instead prepare X on qubit 0 only. Our NumPy labels and QDK result arrays in register order identify 10; Qiskit state-vector labels identify 01. Qiskit Pauli labels likewise put qubit 0 at the right end. Reverse a complete label when translating our leftmost-qubit convention.',
  'The shared one-qubit benchmark is H = 2I + Z + 0.2X, with an Ry angle. Its exact ground energy is 2 minus the square root of 1.04. NumPy, Qiskit and QDK must agree at that value before the application laboratories begin. The supplied validation also checks an asymmetric state, not just a Bell histogram.'],
  ('E(θ) = 2 + cos θ + 0.2 sin θ;  E₀ = 2 − √1.04', r'E(\theta)=2+\cos\theta+0.2\sin\theta,\qquad E_0=2-\sqrt{1.04}'))],
 exercises=[
 exercise('What operator does the Qiskit label XZ describe?',
          'X acts on qubit 1 and Z on qubit 0. In our leftmost-qubit-0 convention the same physical operator has label ZX. Build an asymmetric test to verify the translation.'),
 exercise('Why is reading DumpMachine unsuitable as a hardware energy estimator?',
          'It exposes the internal state of a classical simulator. Hardware provides measurement results; an energy estimate must be assembled from observables measured over shots.'),
 exercise('What is the ground energy of 2I + Z + 0.2X, and why can Ry represent its ground state?',
          'The eigenvalues are 2 plus or minus sqrt(1.04), so the ground energy is approximately 0.9801960973. The Hamiltonian is real and its one-qubit ground eigenvector can be chosen real; Ry spans all real normalized one-qubit states up to global phase.')],
 takeaway='The same Hamiltonian and the same state convention must underlie every software comparison.',
 notebook='01_qiskit_qdk.ipynb'),

dict(id='03-mapping', title='From electrons and spins to qubits', day=1,
 lead='Choose a physical model, preserve its symmetries, and account for the mapping.',
 outcomes=['Explain the Jordan-Wigner parity string and test fermionic anticommutation.',
           'Build a Pauli Hamiltonian and identify the relevant particle-number sector.',
           'Distinguish a compact model encoding from a generic electronic-structure mapping.'],
 sources=['FYS5419 week 8', 'QuantumComputing chapters 3-4'],
 sections=[
 section('The approximation comes before the quantum computer', [
  'A molecular calculation begins with fixed nuclei, a basis of spatial orbitals, a choice of active orbitals and electrons, and one- and two-electron integrals. The Born-Oppenheimer electronic Hamiltonian omits nuclear motion. A finite basis and an active-space truncation introduce errors that remain even if the mapped Hamiltonian is solved exactly.',
  'Our H2 fixture is generated at a bond length of 0.735 angstrom with STO-3G, zero charge, and singlet input. There are two spatial orbitals, four spin orbitals, and two electrons. The fixture records the electronic Pauli coefficients, nuclear-repulsion constant, and Hartree-Fock total energy. It is an inspectable teaching system, not a quantitatively complete materials calculation.']),
 section('The fermionic algebra fixes the signs', [
  'An occupation qubit records whether a spin orbital is empty or occupied. Fermionic creation and annihilation operators must anticommute on distinct orbitals. A local X or Y operator alone would commute with operators on other qubits, giving the wrong physics. The Jordan-Wigner Z string supplies the sign from occupied preceding orbitals.',
  'We use occupation 0 for empty and 1 for occupied. An annihilation operator is the parity string times (X+iY)/2; its adjoint creates a particle. The executable checks evaluate every anticommutator for four orbitals, then verify the mapped Hamiltonian is Hermitian and restrict the reference diagonalization to the intended sector.'],
  ('aₚ = (∏ⱼ<ₚ Zⱼ)(Xₚ + iYₚ)/2;  {aₚ,a†q} = δₚq I', r'a_p=\left(\prod_{j<p} Z_j\right)\frac{X_p+iY_p}{2},\qquad \{a_p,a_q^\dagger\}=\delta_{pq}I')),
 section('A Pauli sum is both a representation and a measurement plan', [
  'Any Hermitian qubit Hamiltonian can be expanded in tensor products of I, X, Y and Z. The coefficient of a string is its trace overlap with the Hamiltonian divided by the Hilbert-space dimension. Chemistry mappings can generate many strings, so the number of qubits does not by itself describe the measurement cost.',
  'Separate identity offsets from measured terms. The nuclear repulsion in a fixed-geometry molecular calculation is a known scalar; it shifts total energies but not the electronic eigenvectors. Grouping simultaneously measurable strings may reduce the number of settings, but correlated estimates must then be included in the energy variance. The initial notebook measures strings independently for clarity.'],
  ('H = Σₗ cₗPₗ;  cₗ = Tr(PₗH)/2ⁿ', r'H=\sum_\ell c_\ell P_\ell,\qquad c_\ell=2^{-n}\operatorname{Tr}(P_\ell H)')),
 section('Symmetries and compact encodings', [
  'Particle number, spin projections, or parity can restrict the physical sector. A variational state outside that sector may have a lower energy but solve the wrong problem. Preserve the symmetry in the circuit when practical, or monitor it explicitly. A full-register ground energy and a fixed-particle-number ground energy are not interchangeable references.',
  'The textbook pairing exercise permits one qubit per doubly degenerate level in the seniority-zero subspace: each level is empty or contains a pair. Four levels then need four qubits instead of eight spin-orbital occupation qubits. This reduction is exact only while pair breaking is excluded. It cannot be transferred unchanged to a generic molecule.'])],
 exercises=[
 exercise('How many occupation qubits and two-electron basis states are needed for four spin orbitals?',
          'The direct mapping uses four qubits and has 16 register basis states. The two-electron sector contains binomial(4,2) = 6 configurations. Additional spin symmetries may reduce a chosen block further.'),
 exercise('Why can an identity contribution be removed during optimization but not when reporting energies?',
          'It does not change eigenstates or gradients. It does shift every eigenvalue. Omitting a nuclear or QUBO offset from the final number changes the quantity being compared.'),
 exercise('What invalidates the one-qubit-per-pair-level encoding?',
          'Terms that create singly occupied levels leave the seniority-zero subspace. The compact register cannot represent those configurations; an enlarged mapping or a justified effective Hamiltonian is required.')],
 takeaway='A smaller register is useful only if it still represents the physical problem you intend to solve.',
 notebook='03_many_body.ipynb'),

dict(id='04-vqe', title='VQE, gradients and measurement budgets', day=2,
 lead='Optimize a physically motivated state and report the cost of estimating its energy.',
 outcomes=['Derive the variational objective and distinguish ansatz error from optimization error.',
           'Use parameter shifts with the correct generator assumptions.',
           'Compute an energy uncertainty from independent Pauli samples.'],
 sources=['FYS5419 weeks 5-7', 'QuantumComputing chapter 7', 'QuantumComputing appendix1.tex, section A.5'],
 sections=[
 section('The variational loop', [
  'Prepare a normalized trial state U(theta)|reference>, estimate its Hamiltonian expectation, and minimize that expectation classically. For exact expectations the variational principle bounds the energy from below by the lowest eigenvalue in the accessible sector. The useful output includes the energy, parameter values, symmetry checks and a record of the optimization budget.',
  'An optimizer can fail even when the ansatz contains the exact state. Conversely, perfect optimization cannot overcome an ansatz that omits necessary correlations. The notebooks use several seeded starts and count objective calls across all starts. They record optimizer status as well as the best value; numerical precision warnings are not silently discarded.'],
  ('E(θ) = ⟨ψ(θ)|H|ψ(θ)⟩ ≥ E₀', r'E(\theta)=\langle\psi(\theta)|H|\psi(\theta)\rangle\ge E_0')),
 section('From UCC to structured circuits', [
  'Unitary coupled cluster starts from an exponential of excitation minus de-excitation operators. Truncating the excitation rank and factorizing the exponential determine the ansatz. A product of excitation rotations is a circuit choice; its order can matter when generators do not commute. A hardware-efficient Ry/CNOT circuit may be shorter to specify but need not preserve particle number.',
  'The H2 exercise uses one double-excitation angle in a symmetry block where it can reach the exact ground state. The pairing exercise uses four number-preserving exchange rotations from a filled reference. Its residual energy error provides a useful contrast: a convincing VQE course should show the limitations of a restricted ansatz as well as a case where the answer is exact.']),
 section('Gradients: identify the actual gate parameter', [
  'For a single independent parameter in exp(-i theta P/2), where P is a Pauli string, the derivative of an expectation is half the difference of two evaluations shifted by plus and minus pi/2. A parameter appearing in several gates needs a sum of derivatives of those occurrences or a generalized shift rule.',
  'Do not apply this two-evaluation formula directly to an entire QAOA cost layer: its generator is a sum with more than two eigenvalues. Similarly, the H2 notebook parameter theta mixes determinants with cos(theta) and sin(theta), so the corresponding Pauli-gate rotation angle is not automatically theta. The tools notebook verifies the simple rule on a genuine Ry angle against an analytic derivative.'],
  ('∂E/∂θ = [E(θ + π/2) − E(θ − π/2)]/2', r'\frac{\partial E}{\partial\theta}=\frac{E(\theta+\pi/2)-E(\theta-\pi/2)}{2}')),
 section('Energy uncertainty and the real workload', [
  'Each Pauli measurement returns +1 or -1. With independent sampling of each nonidentity term, the energy variance is the sum of coefficient squared times (1 minus expectation squared) divided by that term\'s shot count. Increasing shots reduces sampling error, but does not remove ansatz bias, calibration drift or coherent gate errors.',
  'The supplied experiments optimize exact simulated expectations and sample the final state afterward. They therefore measure readout sampling error, not the behavior of a noisy optimizer. A sampled energy can fall below the exact ground energy through statistical fluctuations. Report an uncertainty and the preparation and measurement workload instead of treating such a fluctuation as a better variational state.'],
  ('Var(Ê) = Σₗ cₗ²(1 − ⟨Pₗ⟩²)/Sₗ', r'\operatorname{Var}(\widehat E)=\sum_\ell\frac{c_\ell^2(1-\langle P_\ell\rangle^2)}{S_\ell}'))],
 exercises=[
 exercise('For 8 independent Ry parameters, 14 separately measured terms and 1,024 shots per term, how many shots does a full parameter-shift gradient require?',
          'Two shifts times 8 parameters times 14 settings times 1,024 shots = 229,376 shots. This excludes unshifted energies, line searches, extra restarts, validation and mitigation.'),
 exercise('Can a finite-shot estimate lower than the exact ground energy violate the variational principle?',
          'The exact expectation of a normalized state cannot do so in the stated sector. A finite-sample estimator can fluctuate below it. Compare the discrepancy with sampling uncertainty and inspect any estimator bias.'),
 exercise('Why does a shared QAOA gamma generally not obey the simple two-evaluation Ry shift rule?',
          'It controls a sum of Pauli generators, usually with several distinct eigenvalues. Differentiate each gate occurrence with its coefficient or use a valid generalized rule; shifting the whole layer by pi/2 is generally incorrect.')],
 takeaway='Report model error, ansatz error, optimization behavior and measurement uncertainty separately.',
 notebook='02_molecular_vqe.ipynb'),

dict(id='05-chemistry', title='Quantum chemistry: an H₂ calculation end to end', day=2,
 lead='Connect molecular input, mapped integrals, a variational circuit and total energy.',
 outcomes=['Read a molecular Hamiltonian fixture with documented units and ordering.',
           'Compare Hartree-Fock, VQE and exact diagonalization in the same basis.',
           'Identify what must change before studying a material or larger molecule.'],
 sources=['QuantumComputing chapters 3, 4 and 7', 'Qiskit Nature electronic-structure documentation'],
 sections=[
 section('A reproducible molecular input', [
  'The fixture is generated with PySCF through Qiskit Nature, then mapped with Jordan-Wigner. It records all 15 electronic Pauli terms in our leftmost-qubit convention. The spin-orbital order is alpha orbital 0, alpha orbital 1, beta orbital 0, beta orbital 1. Hartree-Fock occupancy is therefore 1010 in our labels.',
  'The Python regeneration script makes the molecular specification explicit and can reproduce the fixture locally. The ordinary lesson reads the bundled JSON, so it can run without a quantum-chemistry installation or a network connection. This is useful in a classroom and also prevents a changed upstream driver from silently changing the reference calculation.']),
 section('The double-excitation state', [
  'In this minimal-basis, inversion-symmetric example, the relevant ground state lies in the span of the Hartree-Fock determinant 1010 and the doubly excited determinant 0101. We choose cos(theta) times the first determinant plus sin(theta) times the second. The sign and optimal angle follow from the mapped Hamiltonian rather than being assumed.',
  'A normalized superposition of two determinants is easy to simulate, but state preparation must also be realizable by gates. The notebook constructs its Hermitian excitation generator, maps it to Pauli operators, and applies a Qiskit PauliEvolutionGate to the Hartree-Fock circuit. It verifies the resulting state against NumPy after converting bit order. This example is deliberately small enough to inspect.'],
  ('|ψ(θ)⟩ = cos θ |1010⟩ + sin θ |0101⟩', r'|\psi(\theta)\rangle=\cos\theta\,|1010\rangle+\sin\theta\,|0101\rangle')),
 section('Three energies that must be named', [
  'The electronic energy is the expectation of the electronic Hamiltonian. The total Born-Oppenheimer energy at this fixed geometry adds nuclear repulsion. The Hartree-Fock total energy is the reference-determinant expectation plus the same offset. The exact total energy here means exact diagonalization within STO-3G and the two-electron sector, not the exact energy of nature.',
  'The measured-results page shows the actual reference, VQE result, correlation-energy recovery and objective history. The notebook verifies both the Hartree-Fock value from the driver and the equality of the optimized one-angle energy with the sector reference. At this size a classical diagonalization is the sensible solver; its role is also to make every quantum-algorithm claim testable.'],
  ('Etotal = Eelectronic + Enuclear;  Ecorr = Eexact − EHF', r'E_{\mathrm{total}}=E_{\mathrm{electronic}}+E_{\mathrm{nuclear}},\qquad E_{\mathrm{corr}}=E_{\mathrm{exact}}-E_{\mathrm{HF}}')),
 section('From a molecule to a materials question', [
  'A larger problem needs a defensible choice of geometry, orbital basis, active space, embedding or periodic treatment, and observables. A useful energy difference may require several geometries or spin states, consistent convergence, and tighter precision than an absolute-energy demonstration suggests. Strong correlation may invalidate a single-reference picture.',
  'Compare against appropriate classical methods: Hartree-Fock is a starting point, while coupled cluster, selected configuration interaction, tensor networks, or quantum Monte Carlo may be more relevant competitors depending on the system. Specify the accuracy target and why it changes a scientific decision. The often-used chemical-accuracy scale is not a universal certificate that a materials prediction is reliable.'])],
 exercises=[
 exercise('Why must the same nuclear-repulsion constant be added to both VQE and exact electronic energies?',
          'Both use the same fixed geometry. The constant is part of the total molecular energy and cancels in their difference. Comparing one total energy with one electronic energy creates an artificial discrepancy.'),
 exercise('Does exact recovery of the H2/STO-3G reference establish a scalable chemistry advantage?',
          'No. It validates this small mapped model and circuit. Larger systems need a more expressive ansatz, many more measurements and comparison with strong classical solvers, as well as control of basis and active-space errors.'),
 exercise('Propose one scientifically meaningful extension of the notebook.',
          'Generate the same molecular model at several bond lengths, use consistent units and basis, compare VQE with exact references at each point, and inspect both absolute energies and energy differences. Track the ansatz, optimizer budget and shot uncertainty throughout.')],
 takeaway='An accurate solution of a small mapped Hamiltonian is one step in a larger physical modelling chain.',
 notebook='02_molecular_vqe.ipynb'),

dict(id='06-many-body', title='Correlations in Hubbard and pairing models', day=2,
 lead='Use conservation laws and exact limits to test the physics of a variational state.',
 outcomes=['Build and solve the half-filled Hubbard dimer with explicit fermionic signs.',
           'Reproduce the textbook four-level pairing reference.',
           'Interpret a nonzero VQE residual without confusing it with particle-number leakage.'],
 sources=['FYS5419 weeks 7-8', 'QuantumComputing chapters 3, 4 and 7', 'QuantumComputing appendix1.tex, section A.6'],
 sections=[
 section('The Hubbard dimer as a materials model', [
  'The Hubbard Hamiltonian balances hopping between sites against an on-site repulsion between opposite spins. It is an effective model of correlated electrons; the hopping and interaction parameters are inputs, not automatically ab initio predictions. Our two-site, two-electron example uses orbital order site-0-up, site-0-down, site-1-up, site-1-down.',
  'The code builds the hopping with Jordan-Wigner creation and annihilation matrices. It diagonalizes the six-dimensional two-electron sector and compares against the analytic singlet energy. At zero interaction the energy is -2t. At large positive U the energy approaches -4t squared divided by U, reflecting virtual hopping rather than real double occupancy.'],
  ('E₀ = [U − √(U² + 16t²)]/2', r'H=-t\sum_\sigma(a^\dagger_{0\sigma}a_{1\sigma}+\mathrm{h.c.})+U\sum_i n_{i\uparrow}n_{i\downarrow},\qquad E_0=\frac{U-\sqrt{U^2+16t^2}}{2}')),
 section('A symmetry-adapted two-state ansatz', [
  'In the chosen Fock ordering the singly occupied singlet is (1001 minus 0110)/sqrt(2), and the symmetric doublon state is (1100 plus 0011)/sqrt(2). A real rotation between these states spans the ground-state block. The notebook verifies the matrix elements and energy across several U/t values.',
  'This very small ansatz succeeds because we have solved a substantial part of the physics first. For a larger lattice one must justify which correlations the chosen circuit retains. Number preservation does not guarantee a good energy, and a good energy alone does not establish that all correlation functions or excitation properties are accurate.']),
 section('The pairing model and its normalization', [
  'Follow the textbook convention H = 2 sum epsilon-p n-p minus (g/2) sum P-p-dagger P-q. The factor of one half matters when comparing published pairing conventions. We use four equally spaced levels, spacing one, coupling g = 1, two pairs, and no pair-breaking term. Each qubit describes the occupancy of a pair level.',
  'The compact Pauli Hamiltonian contains diagonal I-Z terms and XX+YY exchange terms. It commutes with the pair-number operator. The exact ground energy in the two-pair sector is about 0.6355484736 in units of the level spacing. The test checks this textbook reference directly, as well as the circuit\'s zero probability outside the two-pair sector.'],
  ('H = Σₚ(εₚ − g/4)(I − Zₚ) − (g/4)Σₚ<q(XₚXq + YₚYq)', r'H=\sum_p(\epsilon_p-g/4)(I-Z_p)-\frac{g}{4}\sum_{p<q}(X_pX_q+Y_pY_q)')),
 section('A useful failure: a restricted circuit leaves a gap', [
  'Starting from pair occupancy 1100, the circuit applies four real exchange rotations linking initially filled and empty levels. The circuit preserves pair number exactly, but it is only a restricted family of states. The executed optimization reports a small positive residual above the exact reference, with the optimizer starts and evaluations recorded.',
  'Use this residual as a diagnostic rather than hiding it by rounding. Try an additional layer, a changed excitation order, or an adaptive operator pool, while recording additional parameters, gates and optimizer work. ADAPT-VQE adds operators according to a gradient criterion, but selection itself requires measurements and a stopping rule. The laboratory extension is to assess whether the improvement is worth that cost.'])],
 exercises=[
 exercise('Evaluate the Hubbard ground energy at U=4t with t=1.',
          'The result is (4-sqrt(32))/2 = -0.8284271247. A two-electron sector calculation and the singlet/doublon variational ansatz should agree with this number.'),
 exercise('Why is a VQE result from the full register not necessarily a valid pairing reference?',
          'The physical problem fixes two pairs. The full register includes other pair numbers and may have a lower energy in another sector. Compare states and reference eigenvalues in the same sector.'),
 exercise('A circuit has zero pair-number leakage but a positive residual energy. What should you test next?',
          'Check multiple optimizer starts and tighter convergence, then enlarge or alter the ansatz. Also verify the mapped Hamiltonian and coupling convention. Symmetry conservation alone does not make a circuit complete.')],
 takeaway='Exact limits and conserved quantities expose errors that a plausible energy curve can conceal.',
 notebook='03_many_body.ipynb'),

dict(id='07-qaoa', title='QUBO, Ising and QAOA', day=3,
 lead='Derive the cost Hamiltonian before tuning its alternating circuit.',
 outcomes=['Convert a symmetric QUBO matrix to an Ising Hamiltonian including its constant.',
           'Build the cost and mixer layers with a consistent minimization convention.',
           'Compare expected cost, best samples and optimal-solution probability.'],
 sources=['FYS5419 QAOA material in week 12', 'BookFYS5419 chapter 10, sections 10.2-10.5', 'QuantumComputing chapter 7'],
 sections=[
 section('One QUBO convention, explicitly stated', [
  'We minimize C(x) = x-transpose Q x plus an offset, with x consisting of zeros and ones and Q symmetric. A diagonal element gives a linear term because a binary variable squared equals itself. An off-diagonal entry occurs twice in the matrix expression. Mixing this convention with an upper-triangular QUBO convention creates a factor-of-two error.',
  'Substitute x-i = (1-z-i)/2, then replace each spin by a Z operator. The notebook verifies all bit strings: direct objective values, QUBO values and Ising eigenvalues must agree including the offset. This is inexpensive on four bits and catches sign and normalization errors before any optimizer runs.'],
  ('Jᵢⱼ = Qᵢⱼ/2 (i<j);  hᵢ = −ΣⱼQᵢⱼ/2;  c = c₀ + Tr Q/2 + Σᵢ<ⱼQᵢⱼ/2', r'J_{ij}=\frac{Q_{ij}}2\ (i<j),\quad h_i=-\frac12\sum_jQ_{ij},\quad c=c_0+\frac12\operatorname{Tr}Q+\frac12\sum_{i<j}Q_{ij}')),
 section('Cost then mixer, with a declared sign', [
  'Start in the uniform plus state. In each layer apply exp(-i gamma H-C), then exp(-i beta sum X). Repeat p times and minimize the expected cost. The chronological order is cost then mixer; matrix products act on the state from the right. With this convention each mixer gate is Rx(2 beta), and a ZZ term of coefficient J uses RZZ(2 gamma J).',
  'For MaxCut, cost is minus the number of cut edges. The optimum therefore has the most negative cost. Maximizing the positive cut would require adjusting the objective and sign convention consistently. The single-edge validation uses gamma = -pi/2 and beta = pi/8 and obtains cut probability one.'],
  ('|ψₗ⟩ = e^(−iβₗΣX) e^(−iγₗHc) |ψₗ₋₁⟩;  |ψ₀⟩ = |+⟩⊗ⁿ', r'|\psi_\ell\rangle=e^{-i\beta_\ell\sum_iX_i}e^{-i\gamma_\ell H_C}|\psi_{\ell-1}\rangle,\qquad |\psi_0\rangle=|+\rangle^{\otimes n}')),
 section('The four-cycle benchmark', [
  'The four-vertex cycle has an exact maximum cut of four edges and a uniform-random expected cut of two. The optimized p=1 QAOA expectation is three, while a suitable p=2 circuit can reach four in an ideal simulation. The course records actual optimization results, distributions, seeds, and evaluations rather than asserting that every random start finds those optima.',
  'Expected cut is not the cut of every sampled string. Inspect the probability of an optimal string and the distribution of cuts. For an independently repeated sampler with optimal probability s, the probability of seeing at least one optimum in S shots is 1 minus (1-s) to the power S. In a larger instance, knowing whether a sampled string is globally optimal may itself be hard.']),
 section('Depth, constraints and what QAOA does not guarantee', [
  'Increasing p enlarges the ideal variational family: append a layer with zero angles to recover the shallower state. The globally optimized ideal objective therefore cannot worsen. A finite classical search or a noisy device may nevertheless perform worse at greater depth. More layers add entangling gates, parameters and repeated circuit evaluations.',
  'The transverse-X mixer explores all bit strings and does not preserve a fixed Hamming weight. A penalty can discourage violations but does not remove them from finite-depth samples. A number-preserving XY mixer with a feasible initial state is an alternative; the design and preparation costs then belong in the comparison. General hard optimization problems do not become efficiently solved merely by expressing them as an Ising model.'])],
 exercises=[
 exercise('Map C(x)=x1+x2-4x1x2 to Ising form using symmetric Q.',
          'Use Q=[[1,-2],[-2,1]]. The result is C = 0.5 Z1 + 0.5 Z2 - Z1 Z2 with zero constant. Its values at 00,01,10,11 are 0,1,1,-2.'),
 exercise('With our minimization convention, what rotation implements exp(-i gamma J ZiZj)?',
          'RZZ(2 gamma J), or CNOT(i,j), RZ(2 gamma J) on j, then CNOT(i,j). The rotation convention is exp(-i angle ZiZj/2).'),
 exercise('If p=2 gives a worse trained objective than p=1, has the variational nesting argument failed?',
          'No. It concerns the global ideal optimum. The optimizer may find a local minimum, use an insufficient budget, or encounter noise. Initialize the deeper circuit with the shallower parameters and an appended zero layer as one diagnostic.')],
 takeaway='Validate the objective and sign convention, then inspect the distribution rather than a single score.',
 notebook='04_qaoa_maxcut.ipynb'),

dict(id='08-finance', title='Portfolio selection as constrained optimization', day=3,
 lead='Use the textbook finance example to distinguish optimization quality from financial prediction.',
 outcomes=['Derive a cardinality-constrained mean-variance selection QUBO.',
           'Check penalty sufficiency and report feasible-solution statistics.',
           'Explain the limits of archival returns and in-sample portfolio experiments.'],
 sources=['BookFYS5419 chapter 10, portfolio section', 'BookFYS5419 BookPrograms/chapter10/portfolio.py and sp500_weekly.csv'],
 sections=[
 section('Define what a binary asset decision means', [
  'Let x-i indicate selection of asset i. The textbook objective combines negative expected return with a covariance-based risk term and a penalty for selecting a number other than K. The main laboratory uses the textbook\'s four-asset synthetic mean vector and covariance, K=2, and a stated risk coefficient. All data are included and no live market data are fetched.',
  'With binary variables this is an equal-unit selection model: the sum of x is a cardinality constraint. It is not an arbitrary currency budget when asset prices differ. If selected assets instead receive equal capital weights x/K, the return term is divided by K and the covariance term by K squared. That changes the effective risk trade-off unless the coefficient is rescaled.'],
  ('C(x) = −μᵀx + λxᵀΣx + A(Σᵢxᵢ − K)²', r'C(x)=-\mu^Tx+\lambda x^T\Sigma x+A\left(\sum_i x_i-K\right)^2')),
 section('Derive and audit the penalty', [
  'Expanding the square gives Q = lambda Sigma + A 11-transpose, then adds -mu-i - 2AK to each diagonal. The constant is AK squared. Verify the unpenalized cost and constraint violation separately for every bit string. A small penalty can leave an infeasible string as a global ground state; a very large penalty can make optimization focus almost entirely on feasibility.',
  'For a known feasible reference cost f-ref, a sufficient penalty satisfies A greater than the largest positive value of (f-ref minus f(x)) divided by the squared violation over infeasible strings. Exhaustive enumeration makes that bound accessible here; it is not available cheaply in every large instance. Even a sufficient penalty only makes ground states feasible, not every sample from an approximate QAOA state.'],
  ('Q = λΣ + A11ᵀ + diag(−μ − 2AK1);  c₀ = AK²', r'Q=\lambda\Sigma+A\mathbf1\mathbf1^T+\operatorname{diag}(-\mu-2AK\mathbf1),\qquad c_0=AK^2')),
 section('Compare feasible decisions with feasible decisions', [
  'Only six of the sixteen strings select exactly two assets. Enumerating these six provides the exact constrained optimum. The report includes penalized expected cost, probability of feasibility, probability of the optimal feasible choice, expected raw cost conditional on feasibility, and the best feasible choice actually observed in 4,096 sampled readouts.',
  'Report how many samples are discarded by postselection. A uniform sampler over all strings has feasibility probability 6/16; a classical sampler that chooses two assets directly has probability one. Both are useful controls, and neither should be confused with a strong large-scale optimization baseline. For larger instances compare with established mixed-integer methods, relaxations and appropriate classical heuristics under stated budgets.']),
 section('Use archival price data honestly', [
  'A second part of the notebook reads the price matrix bundled with BookFYS5419. Its header describes weekly adjusted closing prices for AAPL, MSFT, AMZN and GOOG in 2020-2023, but the file contains no date column. The course preserves the file and its source hash. It computes adjacent-row log returns without assuming a verified calendar or multiplying by 52.',
  'This extension demonstrates how estimated means and covariances enter the optimization. It is not a validated historical backtest or a return forecast. A credible financial study would need verified dates and adjustments, a training window, chronological out-of-sample evaluation, transaction costs, selection-bias controls, and sensitivity to uncertain means and covariances. Those modelling issues are separate from whether QAOA finds a good solution to a fixed QUBO.'])],
 exercises=[
 exercise('How many feasible choices are there for exactly two of four assets, and what is uniform-register feasibility?',
          'There are binomial(4,2)=6 choices among 16 register states, giving 0.375. A uniform distribution on the feasible set itself has feasibility one and optimal probability equal to the fraction of feasible choices that tie for the optimum.'),
 exercise('Does a large penalty guarantee that every finite-depth QAOA sample is feasible?',
          'No. A sufficient penalty can ensure feasible ground states, but an approximate prepared state has support on excited and infeasible strings. Report its feasible probability, or design a constraint-preserving mixer and initial state.'),
 exercise('Why do we avoid annualizing the archival matrix by a factor of 52?',
          'The file has no dates, so regular weekly spacing and coverage cannot be verified from it. Adjacent-row statistics are a reproducible teaching input; an annualized financial interpretation needs a validated sampling calendar.')],
 takeaway='An optimizer solves the specified model; it does not validate the return estimates or the investment decision.',
 notebook='05_portfolio_qaoa.ipynb'),

dict(id='09-resources', title='Simulation, phase estimation and a credible next step', day=3,
 lead='Place hybrid algorithms in the wider quantum-computing toolbox and defend an experiment.',
 outcomes=['Explain how Hamiltonian simulation and phase estimation differ from VQE.',
           'Separate logical resources, physical resources and measured hardware costs.',
           'Write a feasibility brief with baselines, uncertainty and a stopping rule.'],
 sources=['FYS5419 weeks 9-11', 'QuantumComputing chapters 5-8', 'QuantumComputing appendix1.tex, hardware sections'],
 sections=[
 section('Time evolution: another use of the same Pauli Hamiltonian', [
  'Real-time dynamics applies exp(-itH) to an initial state and measures observables at selected times. A product formula approximates the evolution by exponentials of Hamiltonian terms. Noncommuting terms produce a discretization error; the time step, term ordering and formula order matter. Measurement, state preparation and simulation error must all be budgeted.',
  'The many-body notebook compares exact Hubbard-dimer evolution with first-order splitting into hopping and interaction. At U=4, where these parts do not commute, it evaluates state fidelity as the number of time steps increases. This makes the simulation trade-off concrete before discussing controlled evolutions in phase estimation.'],
  ('e^(−it(A+B)) ≈ [e^(−itA/r)e^(−itB/r)]ʳ', r'e^{-it(A+B)}\approx\left(e^{-itA/r}e^{-itB/r}\right)^r')),
 section('Phase estimation and energy resolution', [
  'Quantum phase estimation extracts the phase of an eigenvalue of a controlled unitary, commonly a time-evolution operator. An input with overlap on several eigenstates produces different phases with their corresponding weights. Accurate phase readout does not automatically prepare the desired ground state with high probability.',
  'With U = exp(-itH), the phase represents minus energy times t modulo 2pi. Choose an energy shift and time scale to avoid aliasing over the spectral interval of interest. Resolving an energy difference delta-E requires long coherent evolution of order 1/delta-E, with additional precision and success-probability considerations. VQE trades much of this coherent-depth requirement for repeated measurements and a classical search.'],
  ('φ = −Et/(2π) mod 1;  ΔE ≈ 2π/(t·2ᵐ)', r'\phi=-\frac{Et}{2\pi}\pmod 1,\qquad \Delta E\approx\frac{2\pi}{t\,2^m}')),
 section('From local tests to a device or resource estimate', [
  'A device run requires compilation to the target connectivity and native gates, observable-layout handling, shot allocation, and a record of device and calibration conditions. Routing can add two-qubit gates. Gate counts before compilation and gate counts after compilation answer different questions. Error mitigation also consumes samples and can change estimator bias and variance.',
  'QDK provides tools for resource analysis, but an estimate depends on an explicit algorithm, error target, gate model and hardware assumptions. Distinguish logical-qubit and logical-gate counts from physical qubits and runtime under error correction. The course supplies local executable examples; it does not submit paid jobs or turn simulator timings into hardware performance claims.']),
 section('The final feasibility brief', [
  'Choose one materials, molecular or optimization question. State the physical or decision model, input size and units, observable or solution metric, admissible sector or constraints, and an appropriate classical reference. Describe the quantum circuit, optimization budget, precision target, sampling plan and largest unresolved assumption.',
  'Give a criterion that would justify continuing and a result that would justify stopping or changing approach. For a chemistry study this might be reliable energy differences at a specified accuracy compared with a competitive classical method. For an optimization study it might be feasible solution quality and time-to-solution across a defined instance family, including the training and sampling cost. A technically successful demonstration and a practically useful workflow are distinct milestones.'])],
 exercises=[
 exercise('Why does increasing the number of product-formula steps generally improve accuracy but increase cost?',
          'Each step reduces the error associated with noncommuting terms, at fixed total time, while adding another sequence of gates. The trade-off must include device noise, which can increase with circuit depth.'),
 exercise('If an input has squared ground-state overlap 0.01, what does a precise phase-estimation readout guarantee?',
          'It can resolve an eigenphase accurately conditional on the eigencomponent sampled. Without further preparation or amplification the ground component still occurs with probability about one percent; precision alone does not solve the overlap problem.'),
 exercise('Name the minimum evidence needed before a small QAOA result supports a practical optimization claim.',
          'A defined instance family, strong classical comparators, honest parameter-selection and runtime budgets, feasible-solution quality, success probabilities, uncertainty across instances and runs, and end-to-end costs including preparation, compilation, optimization and sampling.')],
 takeaway='The next experiment should resolve a scientific or computational uncertainty, with a clear decision rule.',
 notebook='03_many_body.ipynb')
]

REFERENCES = [
 ('Textbook', 'Morten Hjorth-Jensen, QuantumComputing manuscript: chapters 2-8 and Appendix A; local source snapshot used for this course.', None),
 ('FYS5419', 'Morten Hjorth-Jensen, FYS5419 course material: quantum foundations, VQE, mappings, simulation and QAOA.', 'https://github.com/CompPhysics/QuantumComputingMachineLearning'),
 ('BookFYS5419', 'Morten Hjorth-Jensen, BookFYS5419, chapter 10: QUBO, QAOA, MaxCut and portfolio selection. Local source snapshot.', None),
 ('VQE', 'Peruzzo et al., A variational eigenvalue solver on a quantum processor (2013 preprint; published 2014). Original hybrid-eigensolver experiment.', 'https://arxiv.org/abs/1304.3061'),
 ('QAOA', 'Farhi, Goldstone and Gutmann, A Quantum Approximate Optimization Algorithm (2014). Algorithm and graph-specific theoretical results.', 'https://arxiv.org/abs/1411.4028'),
 ('IBM', 'IBM Quantum, Qiskit primitives: local StatevectorEstimator and StatevectorSampler interfaces.', 'https://quantum.cloud.ibm.com/docs/en/api/qiskit/primitives'),
 ('Ordering', 'IBM Quantum, bit-ordering conventions. The notebook additionally checks the installed version explicitly.', 'https://quantum.cloud.ibm.com/docs/en/qiskit/bit-ordering'),
 ('QDK', 'Microsoft, qdk.qsharp public API and local quantum simulators.', 'https://learn.microsoft.com/en-us/python/qdk/qdk.qsharp'),
 ('QDK-install', 'Microsoft, run quantum simulations with the QDK Python package.', 'https://learn.microsoft.com/en-us/azure/quantum/install-qdk-quantum-simulators'),
 ('Chemistry', 'Qiskit Nature, electronic structure with a PySCF driver. Molecular input and mappings; numerical results here are newly generated.', 'https://qiskit-community.github.io/qiskit-nature/tutorials/01_electronic_structure.html'),
]
