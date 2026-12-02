#!/usr/bin/env python3
"""Generate the five executable, self-contained-package course 3 notebooks."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'doc/web/courses/quantum-hybrid/downloads'
OUT.mkdir(parents=True, exist_ok=True)

def md(text):
    return {'cell_type': 'markdown', 'metadata': {}, 'source': text.replace(r'\n', '\n')}

def code(text):
    return {'cell_type': 'code', 'metadata': {}, 'source': text.strip()+'\n', 'execution_count': None, 'outputs': []}

def write(name, cells):
    notebook = {'nbformat': 4, 'nbformat_minor': 5,
                'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                             'language_info': {'name': 'python'},
                             'qtai': {'course': 3, 'source': 'FYS5419, QuantumComputing and BookFYS5419', 'date': '2026-12-02'}},
                'cells': cells}
    for i, cell in enumerate(cells):
        cell['id'] = f'cell-{i:03d}'
    (OUT/name).write_text(json.dumps(notebook, indent=1)+'\n')

SETUP = '''from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from hybrid_core import *
np.set_printoptions(precision=8, suppress=True)
print("Working directory:", Path.cwd())
assert Path("data/h2_sto3g.json").exists(), "Extract the full package and open this notebook in that folder."
'''

write('01_qiskit_qdk.ipynb', [
 md(r'# 1. NumPy, Qiskit and Microsoft QDK\n\nQTAI course 3 · Adapted from `appendix1.tex` and `Notebooks/appendixA/appendix1.ipynb`.\n\nExtract the complete package first. Use the environment in README.md. All executions are local; no credentials or cloud jobs are required. We compare identical physics, explicitly test bit order, and separate exact simulator states from finite-shot measurements.'),
 code(SETUP),
 md(r'## A matrix calculation you can inspect\nFor $H=2I+Z+0.2X$, an $R_y(\theta)$ circuit has $E(\theta)=2+\cos\theta+0.2\sin\theta$. The exact minimum is $2-\sqrt{1.04}$. Qubit 0 is the leftmost factor in our NumPy code.'),
 code('''from scipy.optimize import minimize
terms = [('I', 2.), ('Z', 1.), ('X', .2)]
h = matrix(terms)
energy = lambda x: expectation(rotation_y(x[0])[:, 0], h)
own = minimize(energy, [2.5], method='BFGS')
exact = 2 - np.sqrt(1.04)
print("NumPy:", own.fun, "Exact:", exact)
assert abs(own.fun-exact) < 1e-8
test_angle = .37
shift = (energy([test_angle+np.pi/2])-energy([test_angle-np.pi/2]))/2
analytic = -np.sin(test_angle)+.2*np.cos(test_angle)
assert abs(shift-analytic) < 1e-12
print("Parameter-shift derivative:", shift)'''),
 md(r'## Qiskit: circuits and V2 primitives\nAn asymmetric state reveals bit order; a Bell state cannot. StatevectorEstimator at default precision zero gives exact expectations here. StatevectorSampler returns finite-shot counts.'),
 code('''import qiskit
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import Statevector, SparsePauliOp
from qiskit.primitives import StatevectorEstimator, StatevectorSampler
print("Qiskit", qiskit.__version__)
order = QuantumCircuit(2); order.x(0)
print("X on qubit 0:", Statevector(order).probabilities_dict())
assert Statevector(order).probabilities_dict() == {'01': 1.}
bell = QuantumCircuit(2); bell.h(0); bell.cx(0,1)
print("Bell YY:", Statevector(bell).expectation_value(SparsePauliOp('YY')).real)
bell.measure_all()
counts = StatevectorSampler(seed=5419).run([bell], shots=4096).result()[0].data.meas.get_counts()
print("Bell Z counts:", counts)
assert set(counts) == {'00', '11'}
theta = Parameter('theta')
qc = QuantumCircuit(1); qc.ry(theta,0)
estimator = StatevectorEstimator()
observable = SparsePauliOp.from_list(terms)
def qiskit_energy(x):
    return float(estimator.run([(qc,observable,x)]).result()[0].data.evs)
ibm = minimize(qiskit_energy, [2.5], method='BFGS')
print("Qiskit VQE:", ibm.fun)
assert abs(ibm.fun-exact) < 1e-8'''),
 md(r'## QDK: allocate, prepare, measure and reset\nRead the short Q# source printed below. Result arrays are decoded in register order. The exact VQE comparison uses `DumpMachine`, a simulator diagnostic unavailable on hardware. The following cell also performs genuine finite-shot Pauli readout at the optimized angle.'),
 code('''import os
os.environ.setdefault('QSHARP_PYTHON_TELEMETRY', 'none')
import qdk
from qdk import qsharp
from importlib.metadata import version
print("QDK", version('qdk'))
source = Path('frameworks.qs').read_text()
print(source)
qsharp.init(); qsharp.eval(source)
to_bits = lambda values: ''.join('1' if v == qsharp.Result.One else '0' for v in values)
print("QDK X on qubit 0:", to_bits(qsharp.run(qdk.code.CourseOrder,1,seed=5419)[0]))
assert to_bits(qsharp.run(qdk.code.CourseOrder,1,seed=5419)[0]) == '10'
from collections import Counter
print("QDK Bell counts:", Counter(to_bits(s) for s in qsharp.run(qdk.code.CourseBell,4096,seed=5419)))
def qdk_energy(x):
    event = qsharp.run(qdk.code.CourseOneState,1,float(x[0]),save_events=True)[0]
    psi = np.array(event['dumps'][0].as_dense_state())
    return expectation(psi,h)
microsoft = minimize(qdk_energy,[2.5],method='BFGS')
assert abs(microsoft.fun-exact) < 1e-8
print("QDK VQE:", microsoft.fun)
sampled_energy = 2.
for axis, coefficient, seed in [(qsharp.Pauli.Z,1.,5419),(qsharp.Pauli.X,.2,5420)]:
    outcomes = qsharp.run(qdk.code.CourseOneTerm,4096,float(microsoft.x[0]),axis,seed=seed)
    sampled_energy += coefficient*np.mean([1 if v == qsharp.Result.Zero else -1 for v in outcomes])
print("QDK sampled energy:", sampled_energy, "using 8192 total shots")'''),
 md(r'## Exercise and interpretation\n1. Repeat with 256 and 16,384 shots per term. Which quantities change?\n2. Prepare a Bell state and measure XX as well as ZZ. Explain why a Z histogram alone is insufficient.\n3. Compare the three exact energies and report the maximum discrepancy.\n\nThe result validates small circuits and framework conventions. It is not a hardware speedup or a noisy-optimization study.'),
 code('''print("Maximum framework discrepancy:", max(abs(v-exact) for v in [own.fun,ibm.fun,microsoft.fun]))
for shots in [256,1024,4096,16384]:
    print(sample_energy(terms, rotation_y(own.x[0])[:,0], shots))''')
])

write('02_molecular_vqe.ipynb', [
 md(r'# 2. Molecular VQE: H2 in STO-3G\n\nQTAI course 3 · Textbook chapters 3, 4 and 7, with a newly generated PySCF/Qiskit Nature fixture.\n\nGeometry: 0.735 angstrom; charge 0; two electrons; four spin orbitals. All energies are Hartree. The fixture contains the electronic Hamiltonian; nuclear repulsion is added separately. Exact means exact **within this finite basis**.'),
 code(SETUP),
 md(r'## Inspect the mapping and the sector\nOur spin-orbital order is alpha-0, alpha-1, beta-0, beta-1. The Hartree-Fock occupation is 1010. Verify the reference determinant against PySCF and diagonalize the two-electron sector.'),
 code('''data, h = load_h2()
print(data)
electronic_exact, exact_state, indices = sector(h,2)
nuclear = data['nuclear_repulsion_hartree']
hf = expectation(h2_state([0.]),h)+nuclear
assert abs(hf-data['hartree_fock_total_hartree']) < 1e-9
print("HF total:",hf,"Exact total:",electronic_exact+nuclear)
print("Two-electron sector dimension:",len(indices))
assert np.allclose(h,h.conj().T)'''),
 md(r'## A single double excitation\nUse $|\psi(\theta)\rangle=\cos\theta|1010\rangle+\sin\theta|0101\rangle$. This spans the ground-state block of this particular minimal-basis problem. It is not a general molecular ansatz.'),
 code('''result = optimize_state(h,h2_state,1)
assert abs(result['energy']-electronic_exact) < 1e-8
print("VQE total:",result['energy']+nuclear)
print("Correlation energy recovered:",result['energy']+nuclear-hf)
print("All-start objective calls:",result['total_nfev'])
print("Optimizer statuses:",[(r['success'],r['message']) for r in result['runs']])
plt.plot(np.array(result['history'])+nuclear,label='Best restart')
plt.axhline(electronic_exact+nuclear,color='black',ls='--',label='Exact STO-3G')
plt.xlabel('Objective evaluation'); plt.ylabel('Total energy (Hartree)'); plt.legend(); plt.show()'''),
 md(r'## Realize the same excitation in Qiskit\nThe Hermitian generator $G=i(|0101\rangle\langle1010|-|1010\rangle\langle0101|)$ gives $\exp(-i\theta G)|1010\rangle$. Convert matrices and labels between bit conventions. For this generator the nonzero Pauli components commute, so the evolution synthesis represents the desired rotation.'),
 code('''from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import PauliEvolutionGate
from qiskit.quantum_info import Statevector, SparsePauliOp
permutation = np.array([int(f'{i:04b}'[::-1],2) for i in range(16)])
g = np.zeros((16,16),complex); g[5,10]=1j; g[10,5]=-1j
generator = SparsePauliOp.from_operator(g[np.ix_(permutation,permutation)])
qc = QuantumCircuit(4); qc.x(0); qc.x(2)
qc.append(PauliEvolutionGate(generator,time=float(result['theta'][0])),range(4))
qiskit_state = Statevector(qc).data[permutation]
fidelity = abs(np.vdot(h2_state(result['theta']),qiskit_state))**2
assert abs(fidelity-1) < 1e-10
observable = SparsePauliOp.from_list([(label[::-1],coefficient) for label,coefficient in data['electronic_terms']])
print("Qiskit electronic energy:",Statevector(qc).expectation_value(observable).real)
compiled = transpile(qc,basis_gates=['rz','sx','x','cx'],optimization_level=1,seed_transpiler=5419)
print("All-to-all basis compilation; no device routing:",dict(compiled.count_ops()))
print("State fidelity:",fidelity)'''),
 md(r'## Sampling uncertainty\nThe next cell samples independent Pauli observables **after** exact-expectation optimization. There is no gate-noise model. Shots are per nonidentity term, so report the total as well. Known identity and nuclear offsets cost no shots.'),
 code('''psi = h2_state(result['theta'])
for shots in [256,1024,4096,16384]:
    measured = sample_energy(data['electronic_terms'],psi,shots,seed=5419)
    print({**measured,'total_energy':measured['energy']+nuclear})
means = [sample_energy(data['electronic_terms'],psi,1024,seed)['energy'] for seed in range(200)]
model_se = sample_energy(data['electronic_terms'],psi,1024)['model_standard_error']
print("Empirical SD (200 runs):",np.std(means,ddof=1),"Model SE:",model_se)'''),
 md(r'## Extension\nRun `python regenerate_h2.py` only if the optional chemistry packages are installed. For a bond scan, modify the geometry and save each fixture under a new name. Compare energy differences as well as absolute values. Keep the basis, mapping, units, ansatz and shot budget explicit. The current notebook does not claim a dissociation curve or a chemically converged prediction.')
])

write('03_many_body.ipynb', [
 md(r'# 3. Hubbard, pairing and time evolution\n\nQTAI course 3 · FYS5419 weeks 7-8 and textbook chapters 3-7 / Appendix A.\n\nUse exact sectors, fermionic signs, known limits and particle-number checks. Units: hopping t=1 for the Hubbard model; level spacing=1 for pairing.'),
 code(SETUP),
 md(r'## Jordan-Wigner and the Hubbard dimer\nCheck the anticommutators explicitly. With two electrons on two sites, the ground energy is $(U-\sqrt{U^2+16t^2})/2$. The state is a rotation between a singly occupied singlet and a symmetric doublon.'),
 code('''a = [annihilate(4,p) for p in range(4)]
for i in range(4):
    for j in range(4):
        assert np.allclose(a[i]@a[j].conj().T+a[j].conj().T@a[i], np.eye(16)*(i==j))
print("All canonical anticommutators passed")
energies=[]
for u in [0.,1.,2.,4.,8.]:
    h=hubbard_dimer(u=u)
    exact,_,_=sector(h,2)
    analytic=(u-np.sqrt(u*u+16))/2
    vqe=optimize_state(h,hubbard_state,1)
    assert abs(exact-analytic)<1e-10 and abs(vqe['energy']-exact)<1e-8
    print("U/t",u,"exact",exact,"VQE",vqe['energy'])
    energies.append(exact)
plt.plot([0,1,2,4,8],energies,'o-'); plt.xlabel('U/t'); plt.ylabel('Ground energy / t'); plt.show()'''),
 md(r'## Four levels and two pairs\nTextbook normalization: $H=2\sum_p\epsilon_p n_p-(g/2)\sum_{pq}P_p^\dagger P_q$. Compact encoding is valid in the seniority-zero subspace without pair breaking. Our four pair-exchange rotations preserve pair number but are not a complete variational family.'),
 code('''terms=pairing_terms(levels=4,g=1.,spacing=1.)
h=matrix(terms)
exact,_,_=sector(h,2)
assert abs(exact-.6355484736)<1e-9
vqe=optimize_state(h,pairing_state,4,restarts=6)
psi=pairing_state(vqe['theta'])
outside=bits(4).sum(axis=1)!=2
leakage=float((abs(psi[outside])**2).sum())
assert leakage<1e-12 and vqe['energy']>=exact-1e-10
print("Exact:",exact,"VQE:",vqe['energy'],"Gap:",vqe['energy']-exact,"Leakage:",leakage)
print("All-start evaluations:",vqe['total_nfev'])
print("Each start:",[(r['energy'],r['success']) for r in vqe['runs']])'''),
 md(r'## Dynamics and product-formula error\nAt U=4, split H into hopping A and interaction B. Apply $e^{-iA\Delta t}e^{-iB\Delta t}$ repeatedly to the singlet. Remember that the rightmost matrix acts first. Compare with exact evolution at fixed total time; no device noise is included.'),
 code('''from scipy.linalg import expm
total_time=1.
h=hubbard_dimer(u=4.)
hop=hubbard_dimer(u=0.)
interaction=h-hop
initial=hubbard_state([0.])
reference=expm(-1j*total_time*h)@initial
errors=[]
for steps in [1,2,4,8,16,32]:
    dt=total_time/steps
    step=expm(-1j*dt*hop)@expm(-1j*dt*interaction)
    approximate=np.linalg.matrix_power(step,steps)@initial
    infidelity=max(0.,1-abs(np.vdot(reference,approximate))**2)
    errors.append(infidelity)
    print(steps,infidelity)
assert errors[-1]<errors[0]
plt.loglog([1,2,4,8,16,32],errors,'o-'); plt.xlabel('Product-formula steps'); plt.ylabel('State infidelity'); plt.show()'''),
 md(r'## Exercises\n1. Change U/t and inspect double occupancy, not just energy.\n2. Add a layer of pair exchanges, count the new parameters and compare optimizer budgets.\n3. Identify which mapping fails when pair-breaking terms are added.\n4. Compare first- and second-order product formulas at equal numbers of elementary exponentials.\n\nDo not interpret exact small-system simulation timing as a quantum-hardware runtime.')
])

write('04_qaoa_maxcut.ipynb', [
 md(r'# 4. QAOA from QUBO to measured bit strings\n\nQTAI course 3 · BookFYS5419 chapter 10.\n\nWe minimize a symmetric-Q objective $x^TQx+c_0$. For MaxCut the cost is **minus** the cut. A layer applies cost then mixer, with $R_x(2\beta)$ mixer gates.'),
 code(SETUP),
 md(r'## Audit every bit string before optimizing'),
 code('''q=np.array([[1.,-2.],[-2.,1.]])
direct=qubo_costs(q)
mapped=ising_costs(*qubo_ising(q))
assert np.allclose(direct,mapped)
for x,c,e in zip(bits(2),direct,mapped): print(x,c,e)
edges=[(0,1),(1,2),(2,3),(3,0)]
q=maxcut_qubo(4,edges)
costs=qubo_costs(q)
assert np.allclose(costs,ising_costs(*qubo_ising(q)))
print("Exact cut:",-costs.min(),"Uniform mean cut:",-costs.mean())'''),
 md(r'## A sign check with one edge and a depth comparison on C4'),
 code('''edge=qubo_costs(maxcut_qubo(2,[(0,1)]))
edge_state=qaoa_state([-np.pi/2,np.pi/8],edge)
assert np.isclose(abs(edge_state)**2@edge,-1.)
runs={}
for p in [1,2]:
    result=optimize_qaoa(costs,p,seed=5419)
    probabilities=abs(qaoa_state(result['theta'],costs))**2
    runs[p]=(result,probabilities)
    print("p",p,"Expected cut",-result['energy'],"P(optimal)",probabilities[costs==costs.min()].sum(),"Evaluations",result['total_nfev'])
assert abs(runs[1][0]['energy']+3)<1e-7
assert abs(runs[2][0]['energy']+4)<1e-6'''),
 md(r'## Build the same p=1 circuit in Qiskit\nIdentity offsets create only global phase during evolution, but remain in the reported cost. Reverse the state-vector ordering before comparison.'),
 code('''from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
fields,couplings,constant=qubo_ising(q)
gamma,beta=runs[1][0]['theta']
qc=QuantumCircuit(4); qc.h(range(4))
for i,field in enumerate(fields): qc.rz(2*gamma*field,i)
for i in range(4):
    for j in range(i+1,4):
        if couplings[i,j]: qc.rzz(2*gamma*couplings[i,j],i,j)
for i in range(4): qc.rx(2*beta,i)
permutation=np.array([int(f'{i:04b}'[::-1],2) for i in range(16)])
state=Statevector(qc).data[permutation]
fidelity=abs(np.vdot(state,qaoa_state([gamma,beta],costs)))**2
assert abs(fidelity-1)<1e-10
print("Framework state fidelity (global phase ignored):",fidelity)'''),
 md(r'## Finite shots and best observed solutions\nTraining above used exact expectations. Now sample the final state and evaluate each bit string classically.'),
 code('''result,probabilities=runs[1]
shots=4096
counts=sample_distribution(probabilities,shots)
for x,c,count in zip(bits(4),costs,counts):
    if count: print(''.join(map(str,x)),"cut",-c,"count",count)
s=probabilities[costs==costs.min()].sum()
print("Expected probability of at least one optimum in 10 shots:",1-(1-s)**10)
plt.bar(range(16),probabilities); plt.xticks(range(16),[format(i,'04b') for i in range(16)],rotation=90)
plt.ylabel('Probability'); plt.xlabel('Bit string (qubit 0 first)'); plt.tight_layout(); plt.show()'''),
 md(r'## Exercises\n1. Add a diagonal edge and rerun all classical checks.\n2. Compare several seeds at equal optimization budgets.\n3. Check a finite-difference gradient of gamma; explain why a naive global pi/2 parameter shift need not agree.\n4. Report expected cut, probability of an optimal solution and best observed cut separately.')
])

write('05_portfolio_qaoa.ipynb', [
 md(r'# 5. Constrained portfolio selection\n\nQTAI course 3 · Adapted from BookFYS5419 chapter 10 and `portfolio.py`.\n\nThis is an optimization laboratory using a fixed model. Binary x selects K equal units; this is a cardinality constraint, not a general currency budget. The synthetic data are the primary reproducible experiment.'),
 code(SETUP),
 md(r'## Build the objective and exact feasible reference\n$C=-\mu^Tx+\lambda x^T\Sigma x+A(\sum x-K)^2$. Symmetric Q counts off-diagonal terms twice. Keep the constant $AK^2$.'),
 code('''mu,covariance=SYNTHETIC_MU,SYNTHETIC_COV
assert np.linalg.eigvalsh(covariance).min()>0
x=bits(4); k=2; risk=1.; feasible=x.sum(axis=1)==k
raw=-x@mu+risk*np.einsum('bi,ij,bj->b',x,covariance,x)
for index in np.flatnonzero(feasible)[np.argsort(raw[feasible])]: print(x[index],raw[index])
uniform=np.full(16,1/16)
print("Uniform register:",selection_metrics(uniform,raw,feasible))
feasible_uniform=feasible/feasible.sum()
print("Uniform feasible baseline:",selection_metrics(feasible_uniform,raw,feasible))
assert feasible.sum()==6'''),
 md(r'## Penalty sufficiency is different from finite-depth feasibility'),
 code('''violation=(x.sum(axis=1)-k)**2
f_ref=raw[feasible].min()
threshold=max(0.,np.max((f_ref-raw[~feasible])/violation[~feasible]))
print("A strictly larger than this bound suffices on this enumerated instance:",threshold)
for penalty in [0.,.03,.3,1.]:
    q,offset=portfolio_qubo(mu,covariance,risk,penalty,k)
    costs=qubo_costs(q,offset)
    assert np.allclose(costs,raw+penalty*violation)
    assert np.allclose(costs,ising_costs(*qubo_ising(q,offset)))
    ground=np.isclose(costs,costs.min(),atol=1e-10,rtol=0)
    print("A",penalty,"ground strings",x[ground],"all feasible",feasible[ground].all())'''),
 md(r'## QAOA probabilities and finite-shot decisions\nOptimize the penalized expectation, then report raw objective quality on feasible strings. Do not hide discarded samples. The results are local ideal simulations, with 4,096 separately drawn final readouts.'),
 code('''q,offset=portfolio_qubo(mu,covariance,risk,.3,k)
costs=qubo_costs(q,offset)
for p in [1,2,3]:
    result=optimize_qaoa(costs,p,restarts=8)
    probabilities=abs(qaoa_state(result['theta'],costs))**2
    counts=sample_distribution(probabilities,4096)
    found=(counts>0)&feasible
    print("Depth",p,"penalized expectation",result['energy'],"objective calls",result['total_nfev'])
    print("Exact distribution:",selection_metrics(probabilities,raw,feasible))
    print("Sampled distribution:",selection_metrics(counts/counts.sum(),raw,feasible))
    print("Discarded infeasible shots:",int(counts[~feasible].sum()),"best observed feasible cost:",float(raw[found].min()) if found.any() else None)'''),
 md(r'## Archival price matrix: input-construction extension\nThe copied source header describes weekly adjusted closing prices of AAPL, MSFT, AMZN and GOOG in 2020-2023. There is **no date column**. We preserve the data but do not claim a verified frequency, coverage or backtest. Statistics below use adjacent-row log returns with no annualization. No live prices or financial recommendations are involved.'),
 code('''prices=np.loadtxt('data/archival_prices.csv',delimiter=',',comments='#')
assert prices.ndim==2 and prices.shape[1]==4 and (prices>0).all()
returns=np.diff(np.log(prices),axis=0)
mu_archive=returns.mean(axis=0)
cov_archive=np.cov(returns,rowvar=False,ddof=1)
print("Rows:",len(prices),"Adjacent-row observations:",len(returns))
print("Per-row mean log returns:",mu_archive)
print("Covariance:",cov_archive)
archive_raw=-x@mu_archive+np.einsum('bi,ij,bj->b',x,cov_archive,x)
archive_penalty=float(np.ptp(archive_raw)+1e-6)
archive_q,archive_offset=portfolio_qubo(mu_archive,cov_archive,1.,archive_penalty,k)
archive_costs=qubo_costs(archive_q,archive_offset)
assert np.allclose(archive_costs,archive_raw+archive_penalty*violation)
print("All six feasible historical-input model costs:")
for index in np.flatnonzero(feasible)[np.argsort(archive_raw[feasible])]: print(x[index],archive_raw[index])
print("Penalty used only as a model-construction demonstration:",archive_penalty)'''),
 md(r'## Exercises\n1. Replace equal-unit positions by equal-capital weights x/K and derive the rescaled risk trade-off.\n2. Change expected returns slightly and check whether the exact selected pair changes.\n3. Compare penalty choices at a fixed optimization budget.\n4. Design a chronological evaluation protocol for a separate, timestamped dataset, including estimation uncertainty and transaction costs.\n\nA good solution to a fixed QUBO validates neither the input forecasts nor real-world investment performance.')
])
print('Built five course 3 notebooks.')
