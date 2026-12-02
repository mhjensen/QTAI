#!/usr/bin/env python3
"""Create the optional six-experiment notebook without notebook dependencies."""
from pathlib import Path
import json
import uuid

root=Path(__file__).resolve().parents[1]
out=root/'doc/web/courses/quantum-introduction/downloads/QTAI_quantum_experiments.ipynb'
cells=[]
def md(s):
    cells.append(dict(cell_type='markdown',id=uuid.uuid5(uuid.NAMESPACE_URL,s).hex[:12],metadata={},source=s.strip()+'\n'))
def code(s):
    cells.append(dict(cell_type='code',id=uuid.uuid5(uuid.NAMESPACE_URL,s).hex[:12],metadata={},source=s.strip()+'\n',execution_count=None,outputs=[]))

md(r'''
# A clear introduction to quantum technologies
## Six small computational experiments
**Morten Hjorth-Jensen / QTAI · 1 December 2026**

Adapted from [FYS5419](https://github.com/CompPhysics/QuantumComputingMachineLearning), weeks 1–6 and the sensing supplement. The core QTAI course needs no programming; this notebook is an optional bridge to the technical courses.

Run all cells in order with Python 3 and NumPy. In a notebook environment, IPython displays the inline SVG plots. No Qiskit, PennyLane, cloud account or quantum hardware is used. The code simulates stated models and cannot establish quantum advantage. The fixed seed makes sampling reproducible; change it to explore fluctuations.

Conventions: $|0\rangle=(1,0)^T$; two-qubit order is $|00\rangle,|01\rangle,|10\rangle,|11\rangle$ with A on the left. $H$ denotes Hadamard; `hamiltonian` denotes the energy operator. Angles in code are radians.
''')
code(r'''
import numpy as np
from IPython.display import display, SVG
from html import escape

rng = np.random.default_rng(5419)
ket0 = np.array([1, 0], dtype=complex)
ket1 = np.array([0, 1], dtype=complex)
I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
CNOT = np.array([[1,0,0,0], [0,1,0,0], [0,0,0,1], [0,0,1,0]], dtype=complex)

def density(psi):
    return np.outer(psi, psi.conj())

def expect(psi, operator):
    return float(np.vdot(psi, operator @ psi).real)

def ry(theta):
    c, s = np.cos(theta/2), np.sin(theta/2)
    return np.array([[c, -s], [s, c]], dtype=complex)

def check_density(rho):
    assert np.allclose(rho, rho.conj().T)
    assert np.isclose(np.trace(rho), 1)
    assert np.linalg.eigvalsh(rho).min() > -1e-12

def line_plot(x, series, title, xlabel, ylabel):
    """Small, dependency-light SVG chart, with axes and a labelled legend."""
    x = np.asarray(x)
    values = np.concatenate([np.asarray(v) for _, v in series])
    ymin, ymax = float(values.min()), float(values.max())
    padding = max((ymax-ymin)*0.08, 0.05)
    ymin -= padding; ymax += padding
    xp = lambda v: 75 + 620*(v-x.min())/(x.max()-x.min())
    yp = lambda v: 295 - 230*(v-ymin)/(ymax-ymin)
    palette = ['#216963','#9a4d25','#4e5b9f']
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="400" viewBox="0 0 760 400" role="img">',
             '<rect width="760" height="400" fill="white"/>',
             f'<text x="75" y="30" font-size="20" fill="#15343d">{escape(title)}</text>']
    for value in np.linspace(ymin,ymax,5):
        parts.append(f'<line x1="75" x2="695" y1="{yp(value)}" y2="{yp(value)}" stroke="#dde7e3"/>')
        parts.append(f'<text x="65" y="{yp(value)+5}" text-anchor="end" font-size="13">{value:.2f}</text>')
    for value in np.linspace(x.min(),x.max(),5):
        parts.append(f'<text x="{xp(value)}" y="318" text-anchor="middle" font-size="13">{value:.2f}</text>')
    for j,(name,y) in enumerate(series):
        points = ' '.join(f'{xp(a):.2f},{yp(b):.2f}' for a,b in zip(x,y))
        parts.append(f'<polyline points="{points}" fill="none" stroke="{palette[j]}" stroke-width="2.5"/>')
        parts.append(f'<text x="{75+j*215}" y="380" font-size="13" fill="{palette[j]}">{escape(name)}</text>')
    parts.append(f'<text x="385" y="346" text-anchor="middle" font-size="15">{escape(xlabel)}</text>')
    parts.append(f'<text transform="translate(20 190) rotate(-90)" text-anchor="middle" font-size="15">{escape(ylabel)}</text>')
    parts.append('</svg>')
    display(SVG(''.join(parts)))

assert np.allclose(H @ H, I)
assert np.allclose(CNOT.conj().T @ CNOT, np.eye(4))
print('Conventions and gates checked. NumPy version:', np.__version__)
''')
md(r'''
## 1. Prepare and measure a qubit
For $|\psi\rangle=\sqrt{3}|0\rangle/2+|1\rangle/2$, the exact probability of 1 is $1/4$.

**Predict:** should 400 shots always give exactly 100 ones? The sampling standard error of the observed fraction is $\sqrt{p(1-p)/N}$. This concerns independent sampling, not calibration bias.
''')
code(r'''
psi = np.array([np.sqrt(3)/2, 0.5], dtype=complex)
p1 = abs(psi[1])**2
assert np.isclose(np.vdot(psi,psi),1)
for shots in [100, 400, 1600]:
    ones = rng.binomial(shots,p1)
    se = np.sqrt(p1*(1-p1)/shots)
    print(f'{shots:4d} shots: {ones:4d} ones; observed {ones/shots:.4f}; exact SE {se:.4f}')
assert np.isclose(p1,0.25)
''')
md('''**Exercise:** increase the shot count by a factor of four and compare the error scale. **Answer:** the sampling standard error halves. An individual estimate can still be farther from the true value by chance. The expected count at 400 shots is 100, with count standard deviation about 8.66.''')
md(r'''
## 2. Interference and an incoherent mixture
Apply $H$, a phase gate $P(\phi)=\mathrm{diag}(1,e^{i\phi})$, and $H$ again. The output is $P(1)=\sin^2(\phi/2)$.

Compare the coherent plus state with $I/2$. In Z they are both 50:50; after H their probabilities differ. A dephased state with visibility $v$ gives $(1-v\cos\phi)/2$.
''')
code(r'''
phases = np.linspace(0,2*np.pi,241)
p_matrix = []
for phi in phases:
    phase_gate = np.diag([1,np.exp(1j*phi)])
    state = H @ phase_gate @ H @ ket0
    p_matrix.append(abs(state[1])**2)
assert np.allclose(p_matrix,np.sin(phases/2)**2)
plus = H @ ket0
mixed = I/2
assert np.isclose((H @ density(plus) @ H)[1,1],0)
assert np.isclose((H @ mixed @ H)[1,1],0.5)
visibility = 0.4
rho = np.array([[0.5,0.5*visibility], [0.5*visibility,0.5]],dtype=complex)
check_density(rho)
line_plot(phases, [('Coherent',np.array(p_matrix)),('Visibility 0.4',(1-visibility*np.cos(phases))/2),('Mixture',np.full_like(phases,0.5))],
          'Phase becomes a probability','Relative phase (radians)','Probability of 1')
print('At phases 0, pi/2, pi: coherent P(1) = 0, 0.5, 1.')
''')
md('''**Exercise:** remove the final Hadamard. **Answer:** every phase then gives P(1)=1/2 for the coherent state; phase becomes observable only through a suitable subsequent operation or measurement basis.''')
md(r'''
## 3. Bell state: global purity and local uncertainty
Prepare $|\Phi^+\rangle=\mathrm{CNOT}(H\otimes I)|00\rangle$.

Compare its density matrix with the separable mixture $(|00\rangle\langle00|+|11\rangle\langle11|)/2$. Compute joint and reduced purities and both Z- and X-basis distributions. This distinguishes the two specified models; it is not a device-independent Bell test.
''')
code(r'''
bell = CNOT @ np.kron(H,I) @ np.kron(ket0,ket0)
rho_bell = density(bell)
rho_classical = np.diag([0.5,0,0,0.5]).astype(complex)
rho_A = np.trace(rho_bell.reshape(2,2,2,2),axis1=1,axis2=3)
for rho in [rho_bell,rho_classical,rho_A]: check_density(rho)
purity = lambda rho: float(np.trace(rho@rho).real)
assert np.isclose(purity(rho_bell),1)
assert np.allclose(rho_A,I/2)
assert np.isclose(purity(rho_A),0.5)
XX_basis = np.kron(H,H)
for name,rho in [('Bell',rho_bell),('Classical mixture',rho_classical)]:
    z_probs = np.diag(rho).real
    x_probs = np.diag(XX_basis @ rho @ XX_basis.conj().T).real
    print(name, '\n  Z (00,01,10,11):',z_probs, '\n  X (++,+-,-+,--):',np.round(x_probs,8))
assert np.allclose(np.diag(XX_basis@rho_classical@XX_basis),0.25)
print('Bell joint purity:',purity(rho_bell),'| reduced purity:',purity(rho_A))
''')
md('''**Exercise:** does random local readout imply a mixed joint state? **Answer:** no. The Bell pair is globally pure, with mixed reduced states. The classical 00/11 mixture is mixed and separable. These are distinct preparations even though their Z histograms coincide.''')
md(r'''
## 4. A transparent VQE workflow
Use $\mathcal H=Z+0.5X$ and $|\psi(\theta)\rangle=R_y(\theta)|0\rangle$. Then $E(\theta)=\cos\theta+0.5\sin\theta$ and $E_0=-\sqrt{1.25}$.

A grid search is our simple classical optimiser. The exact curve first checks the ansatz. We then emulate separate X and Z measurements. The number of shots is **per observable per angle**; total measurement cost is counted explicitly. This is a teaching example with a trivial classical solution, not a speedup experiment.
''')
code(r'''
hamiltonian = Z + 0.5*X
ground = np.linalg.eigvalsh(hamiltonian)[0]
angles = np.linspace(0,2*np.pi,181)
energies = np.array([expect(ry(t)@ket0,hamiltonian) for t in angles])
assert np.allclose(energies,np.cos(angles)+0.5*np.sin(angles))
assert np.isclose(ground,-np.sqrt(1.25))
assert energies.min() >= ground-1e-12

def sampled_energy(theta,shots,rng):
    mean_z,mean_x = np.cos(theta),np.sin(theta)
    # Outcome +1 maps to bit 0; outcome -1 maps to bit 1.
    plus_z = rng.binomial(shots,(1+mean_z)/2)
    plus_x = rng.binomial(shots,(1+mean_x)/2)
    estimate = (2*plus_z/shots-1)+0.5*(2*plus_x/shots-1)
    # Exact model variance, valid for these independent measurement settings.
    se = np.sqrt((1-mean_z**2)/shots + 0.25*(1-mean_x**2)/shots)
    return estimate,se

shots = 500
noisy = np.array([sampled_energy(t,shots,rng)[0] for t in angles])
chosen = angles[np.argmin(noisy)]
validation_shots = 20000
validation,se = sampled_energy(chosen,validation_shots,rng)
print(f'Exact ground: {ground:.6f}; exact grid minimum: {energies.min():.6f}')
print(f'Lowest search estimate: {noisy.min():.6f}; selected angle: {chosen:.6f}')
print(f'Independent re-evaluation: {validation:.6f} +/- {se:.6f} (one model standard error)')
print(f'Exact energy of selected state: {expect(ry(chosen)@ket0,hamiltonian):.6f}')
print('Total shots, including validation:',2*len(angles)*shots+2*validation_shots)
line_plot(angles,[('Exact energy',energies),('Finite-shot estimate',noisy),('Ground energy',np.full_like(angles,ground))],
          'A hybrid energy search','Trial angle (radians)','Energy (model units)')
''')
md('''**Exercise:** why may the lowest sampled value be below the true ground energy? **Answer:** finite sampling fluctuates, and selecting the minimum favours downward fluctuations. The variational bound applies to the exact expectation of a physical trial state. Independent validation separates parameter selection from final evaluation; a model-based standard error is not a guarantee about unmodelled hardware bias.''')
md(r'''
## 5. Ramsey sensing: the resource budget changes the optimum
Use signal phase $\phi=\gamma Bt$ with gamma in angular-frequency units per field. With contrast $C=e^{-t/T_2}$, $P(1)=(1-C\cos\phi)/2$.

Near calibrated quadrature, $\delta B\simeq1/(|\gamma|tC\sqrt M)$. For fixed repetitions M, minimise $e^x/x$, where $x=t/T_2$. For fixed total interrogation time and negligible dead time, minimise $e^x/\sqrt{x}$. The optima are x=1 and x=1/2 respectively. These local formulas require a known operating region and do not solve global fringe ambiguity.
''')
code(r'''
time = np.linspace(0.05,3,591)
fixed_M = np.exp(time)/time
fixed_T = np.exp(time)/np.sqrt(time)
assert abs(time[np.argmin(fixed_M)]-1) < 0.006
assert abs(time[np.argmin(fixed_T)]-0.5) < 0.006
line_plot(time,[('Fixed repetitions',fixed_M/np.e),('Fixed total time',fixed_T/(np.exp(0.5)/np.sqrt(0.5)))],
          'Interrogation time versus lost contrast','t / T2','Uncertainty / own optimum')
print('Optimum t/T2, fixed M:',time[np.argmin(fixed_M)])
print('Optimum t/T2, fixed total time:',time[np.argmin(fixed_T)])
''')
md('''**Exercise:** include a reset/readout dead time d, in units of T2. **Answer:** for fixed total time, minimise exp(x) sqrt(x+d)/x; the optimal x lies between 0.5 and 1 for nonnegative d. Measure the actual contrast and dead time before using the model as a device specification.''')
md(r'''
## 6. Bell-pair sensing with equal resources
One Bell pair and two independent qubits each use **two probes per round**. At locally optimal operating points and M rounds, ideal phase uncertainties are $1/(2\sqrt M)$ and $1/\sqrt{2M}$ respectively.

Under independent dephasing, the Bell visibility is $C^2$ while each independent probe has visibility C. The Bell/independent uncertainty ratio is $1/(\sqrt2 C)$ at the same t and M. A ratio below one favours the Bell pair. We omit preparation overhead and assume both qubits acquire the same phase. Correlated noise or a different signal coupling changes this model.
''')
code(r'''
phases = np.linspace(0,2*np.pi,101)
parities = []
for phi in phases:
    phase_gate = np.diag([1,np.exp(1j*phi)])
    state = np.kron(phase_gate,phase_gate)@bell
    parities.append(expect(state,np.kron(X,X)))
assert np.allclose(parities,np.cos(2*phases))

contrast = np.linspace(0.25,1,151)
ratio = 1/(np.sqrt(2)*contrast)
line_plot(contrast,[('Bell / independent',ratio),('Equal precision',np.ones_like(contrast))],
          'When does a Bell pair help?','Single-qubit contrast C','Local uncertainty ratio')
for C in [1,0.8,0.6]:
    print(f'C={C:.1f}: Bell / independent = {1/(np.sqrt(2)*C):.3f}')
print('Threshold contrast:',1/np.sqrt(2))
assert np.isclose(1/(np.sqrt(2)*(1/np.sqrt(2))),1)
print('All numerical consistency checks passed.')
''')
md('''**Exercise:** identify two assumptions that might remove the ideal benefit. **Answer:** extra entangling preparation time and loss of Bell coherence can offset the gain; correlated or nonidentical noise and uncertain field range can also change it. Compare the full protocol at the same total resources, rather than comparing only the doubled phase.

## A next experiment
Choose one course use case. State the output, baseline, quantum mechanism, preparation/readout resources, metric, main uncertainty and stopping rule. Use the numerical examples as checks on your reasoning, not as a commercial performance forecast.

## Sources and attribution
Physics foundation: Morten Hjorth-Jensen, FYS5419, weeks 1–6 and `doc/src/week5/Backup/sensing.do.txt`. This notebook uses new small implementations and explicit corrections described in the course source map. Further reading: [Degen, Reinhard and Cappellaro, Quantum sensing (2017)](https://arxiv.org/abs/1611.02427). Original external resources retain their own licence terms.
''')
out.write_text(json.dumps(dict(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.9'},'qtai':{'edition':'2026-12-01','source':'FYS5419','execution':'Run all cells in order'}},nbformat=4,nbformat_minor=5),indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
print('Created',out)
