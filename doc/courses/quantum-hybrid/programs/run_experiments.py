"""Execute all course reference experiments and save auditable results.

Run from an extracted teaching package: python run_experiments.py
The website build reads the saved JSON; no reported value is hand-entered.
"""
import os
os.environ.setdefault('QSHARP_PYTHON_TELEMETRY', 'none')
os.environ.setdefault('MPLCONFIGDIR', '/tmp/qtai-hybrid-mpl')
os.environ.setdefault('XDG_CACHE_HOME', '/tmp/qtai-hybrid-cache')
from pathlib import Path
from importlib.metadata import version
import argparse, json, platform, time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from hybrid_core import *


def framework_check():
    from qiskit import QuantumCircuit
    from qiskit.circuit import Parameter
    from qiskit.quantum_info import Statevector, SparsePauliOp
    from qiskit.primitives import StatevectorEstimator, StatevectorSampler
    import qdk
    from qdk import qsharp
    qsharp.init()
    qsharp.eval((Path(__file__).parent / 'frameworks.qs').read_text())
    qc = QuantumCircuit(2)
    qc.x(0)
    order = Statevector(qc).probabilities_dict()
    assert order == {'01': 1.}
    qdk_order = qsharp.run(qdk.code.CourseOrder, 1, seed=5419)[0]
    assert qdk_order == [qsharp.Result.One, qsharp.Result.Zero]
    bell = QuantumCircuit(2)
    bell.h(0)
    bell.cx(0, 1)
    bell.measure_all()
    counts = StatevectorSampler(seed=5419).run([bell], shots=4096).result()[0].data.meas.get_counts()
    assert set(counts) == {'00', '11'}
    qdk_counts = {}
    for shot in qsharp.run(qdk.code.CourseBell, 4096, seed=5419):
        label = ''.join('1' if x == qsharp.Result.One else '0' for x in shot)
        qdk_counts[label] = qdk_counts.get(label, 0) + 1
    assert set(qdk_counts) == {'00', '11'}
    angle = Parameter('theta')
    ansatz = QuantumCircuit(1)
    ansatz.ry(angle, 0)
    operator = SparsePauliOp.from_list([('I', 2.), ('Z', 1.), ('X', .2)])
    estimator = StatevectorEstimator()
    def qiskit_energy(x):
        return float(estimator.run([(ansatz, operator, x)]).result()[0].data.evs)
    h = matrix([('I', 2.), ('Z', 1.), ('X', .2)])
    def qdk_energy(x):
        event = qsharp.run(qdk.code.CourseOneState, 1, float(x[0]), save_events=True)[0]
        psi = np.array(event['dumps'][0].as_dense_state())
        return expectation(psi, h)
    exact = 2 - np.sqrt(1.04)
    engines = {'numpy': lambda x: expectation(rotation_y(x[0])[:, 0], h),
               'qiskit': qiskit_energy, 'qdk': qdk_energy}
    energies = {}
    for name, objective in engines.items():
        result = minimize(objective, [2.5], method='BFGS', options={'gtol': 1e-7})
        assert abs(result.fun - exact) < 1e-8, name
        energies[name] = {'energy': float(result.fun), 'theta': result.x.tolist(),
                          'nfev': result.nfev, 'success': bool(result.success)}
    theta = energies['qdk']['theta'][0]
    qdk_sample = 2.
    for axis, coefficient in [(qsharp.Pauli.Z, 1.), (qsharp.Pauli.X, .2)]:
        outcomes = qsharp.run(qdk.code.CourseOneTerm, 4096, theta, axis, seed=5419)
        qdk_sample += coefficient * np.mean([1 if v == qsharp.Result.Zero else -1 for v in outcomes])
    return {'exact_energy': float(exact), 'engines': energies,
            'qiskit_bell_counts': counts, 'qdk_bell_counts': qdk_counts,
            'bell_shots': 4096, 'qdk_shot_energy': float(qdk_sample),
            'qdk_energy_total_shots': 8192, 'ordering_check': 'passed'}


def run(data_dir, out):
    out.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    r = {'date': '2026-12-02', 'python': platform.python_version(),
         'versions': {name: version(name) for name in ['numpy', 'scipy', 'matplotlib', 'qiskit', 'qdk', 'pyscf', 'qiskit-nature']},
         'execution': 'local classical simulation; exact-expectation training, separately sampled readout',
         'frameworks': framework_check()}
    # Anticommutators test the Jordan-Wigner signs, including different modes.
    a = [annihilate(4, i) for i in range(4)]
    for i in range(4):
        for j in range(4):
            assert np.allclose(a[i] @ a[j].conj().T + a[j].conj().T @ a[i], np.eye(16) * (i == j))
    fixture, h = load_h2(data_dir)
    exact, _, _ = sector(h, 2)
    vqe = optimize_state(h, h2_state, 1)
    assert abs(vqe['energy'] - exact) < 1e-8
    nuclear = fixture['nuclear_repulsion_hartree']
    # Matrix expectation in the mapped Hartree-Fock bitstring matches PySCF.
    assert abs(expectation(h2_state([0.]), h) + nuclear - fixture['hartree_fock_total_hartree']) < 1e-9
    sampled = [sample_energy(fixture['electronic_terms'], h2_state(vqe['theta']), s) for s in [256, 1024, 4096, 16384]]
    r['h2'] = {'exact_electronic': exact, 'exact_total': exact + nuclear,
               'vqe_total': vqe['energy'] + nuclear, 'hf_total': fixture['hartree_fock_total_hartree'],
               'nuclear_repulsion': nuclear, 'vqe': vqe, 'samples': sampled}
    hubbard = []
    for u in [0., 1., 2., 4., 8.]:
        h = hubbard_dimer(u=u)
        exact, _, _ = sector(h, 2)
        analytic = (u - np.sqrt(u*u + 16)) / 2
        vqe = optimize_state(h, hubbard_state, 1)
        assert abs(exact - analytic) < 1e-10
        assert abs(vqe['energy'] - exact) < 1e-8
        hubbard.append({'u': u, 'exact': exact, 'analytic': float(analytic), 'vqe': vqe})
    r['hubbard'] = hubbard
    terms = pairing_terms()
    h = matrix(terms)
    exact, _, _ = sector(h, 2)
    assert abs(exact - .6355484736) < 1e-9
    vqe = optimize_state(h, pairing_state, 4, restarts=6)
    leakage = float(np.sum(abs(pairing_state(vqe['theta']))[bits(4).sum(axis=1) != 2]**2))
    assert leakage < 1e-12
    assert vqe['energy'] >= exact - 1e-10
    r['pairing'] = {'exact': exact, 'vqe': vqe, 'leakage': leakage,
                    'ansatz_gap': vqe['energy'] - exact}
    # Single-edge sign check: cost=-cut, beta=pi/8, gamma=-pi/2.
    edge_costs = qubo_costs(maxcut_qubo(2, [(0, 1)]))
    assert np.isclose(abs(qaoa_state([-np.pi/2, np.pi/8], edge_costs))**2 @ edge_costs, -1)
    q = maxcut_qubo(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
    costs = qubo_costs(q)
    assert np.allclose(costs, ising_costs(*qubo_ising(q)))
    cut_runs = []
    for p in [1, 2]:
        result = optimize_qaoa(costs, p)
        probs = abs(qaoa_state(result['theta'], costs))**2
        cut_runs.append({'p': p, 'optimization': result, 'expected_cut': -result['energy'],
                         'probability_optimal': float(probs[costs == costs.min()].sum()),
                         'probabilities': probs.tolist()})
    assert abs(cut_runs[0]['expected_cut'] - 3.) < 1e-7
    assert abs(cut_runs[1]['expected_cut'] - 4.) < 1e-6
    r['maxcut'] = {'exact_cut': float(-costs.min()), 'uniform_expected_cut': float(-costs.mean()), 'runs': cut_runs}
    x = bits(4)
    feasible = x.sum(axis=1) == 2
    raw = -x @ SYNTHETIC_MU + np.einsum('bi,ij,bj->b', x, SYNTHETIC_COV, x)
    rows = [{'bits': ''.join(map(str, row)), 'cost': float(cost)} for row, cost in zip(x[feasible], raw[feasible])]
    portfolio = {'assets': ['A', 'B', 'C', 'D'], 'k': 2, 'risk': 1., 'mu': SYNTHETIC_MU.tolist(),
                 'covariance': SYNTHETIC_COV.tolist(), 'feasible_table': sorted(rows, key=lambda v: v['cost']),
                 'uniform': selection_metrics(np.full(16, 1/16), raw, feasible), 'runs': [], 'penalty_study': []}
    for penalty in [0., .03, .3, 1.]:
        q, offset = portfolio_qubo(SYNTHETIC_MU, SYNTHETIC_COV, penalty=penalty)
        costs = qubo_costs(q, offset)
        assert np.allclose(costs, raw + penalty * (x.sum(axis=1)-2)**2)
        assert np.allclose(costs, ising_costs(*qubo_ising(q, offset)))
        ground = np.isclose(costs, costs.min(), rtol=0, atol=1e-10)
        portfolio['penalty_study'].append({'penalty': penalty, 'all_ground_states_feasible': bool(feasible[ground].all()),
                                          'ground_bits': [''.join(map(str, b)) for b in x[ground]]})
    q, offset = portfolio_qubo(SYNTHETIC_MU, SYNTHETIC_COV, penalty=.3)
    costs = qubo_costs(q, offset)
    for p in [1, 2, 3]:
        result = optimize_qaoa(costs, p, restarts=8)
        probabilities = abs(qaoa_state(result['theta'], costs))**2
        counts = sample_distribution(probabilities)
        sampled = counts / counts.sum()
        feasible_drawn = (counts > 0) & feasible
        portfolio['runs'].append({'p': p, 'optimization': result,
                                  'probabilities': probabilities.tolist(), 'counts': counts.tolist(),
                                  'shots': int(counts.sum()), 'metrics': selection_metrics(probabilities, raw, feasible),
                                  'sample_metrics': selection_metrics(sampled, raw, feasible),
                                  'best_observed_feasible_cost': float(raw[feasible_drawn].min()) if feasible_drawn.any() else None})
    r['portfolio'] = portfolio
    # A genuine finite-shot uncertainty study, with no optimizer noise included.
    reference = h2_state(r['h2']['vqe']['theta'])
    r['h2']['shot_repetitions'] = {}
    for shots in [256, 1024, 4096, 16384]:
        energies = [sample_energy(fixture['electronic_terms'], reference, shots, seed)['energy'] for seed in range(200)]
        r['h2']['shot_repetitions'][str(shots)] = {'repetitions': 200, 'mean': float(np.mean(energies)),
                                                'standard_deviation': float(np.std(energies, ddof=1))}
    r['elapsed_seconds'] = time.perf_counter() - started
    (out / 'results.json').write_text(json.dumps(r, indent=2) + '\n')
    plot_results(r, out)
    return r


def plot_results(r, out):
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.labelcolor': '#15343d', 'text.color': '#15343d',
                         'figure.facecolor': 'white', 'savefig.facecolor': 'white', 'svg.fonttype': 'none'})
    def save(fig, name):
        fig.tight_layout()
        for suffix in ['svg', 'pdf']:
            fig.savefig(out / f'{name}.{suffix}', bbox_inches='tight')
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    energy = r['h2']['vqe']['history']
    ax.plot(np.arange(1, len(energy)+1), np.array(energy) + r['h2']['nuclear_repulsion'], color='#216963', label='VQE: best restart')
    ax.axhline(r['h2']['hf_total'], color='#9a4d25', ls=':', label='Hartree-Fock')
    ax.axhline(r['h2']['exact_total'], color='#15343d', ls='--', label='Exact in STO-3G')
    ax.set(xlabel='Objective evaluation (including finite differences)', ylabel='Total energy (Hartree)')
    ax.legend(fontsize=9)
    save(fig, 'h2-convergence')
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    axes[0].plot([v['u'] for v in r['hubbard']], [v['exact'] for v in r['hubbard']], '-o', color='#216963', label='Exact / VQE')
    axes[0].set(xlabel='U/t', ylabel='Hubbard ground energy / t', title='Two sites, two electrons')
    axes[1].bar(['Exact', 'Pair-exchange VQE'], [r['pairing']['exact'], r['pairing']['vqe']['energy']], color=['#15343d','#216963'])
    axes[1].set(ylabel='Pairing energy / level spacing', title='Four levels, two pairs', ylim=(.62,.65))
    axes[1].text(.5, .646, f"Residual gap = {r['pairing']['ansatz_gap']:.6f}", ha='center', fontsize=9)
    save(fig, 'many-body')
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    labels = ['Uniform', 'p = 1', 'p = 2', 'p = 3']
    metrics = [r['portfolio']['uniform']] + [v['metrics'] for v in r['portfolio']['runs']]
    positions = np.arange(4)
    ax.bar(positions-.18, [m['feasible_probability'] for m in metrics], width=.36, color='#216963', label='Feasible')
    ax.bar(positions+.18, [m['optimal_feasible_probability'] for m in metrics], width=.36, color='#9a4d25', label='Optimal feasible')
    ax.set(xticks=positions, xticklabels=labels, ylim=(0,1.08), ylabel='Exact output probability', title='Synthetic four-asset selection; K = 2, penalty = 0.3')
    ax.legend(fontsize=9)
    save(fig, 'portfolio-probabilities')
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    sizes = np.array([256,1024,4096,16384])
    sd = [r['h2']['shot_repetitions'][str(n)]['standard_deviation'] for n in sizes]
    theory = [v['model_standard_error'] for v in r['h2']['samples']]
    ax.loglog(sizes, sd, 'o-', label='200 independent repetitions', color='#216963')
    ax.loglog(sizes, theory, '--', label='Independent-Pauli variance', color='#9a4d25')
    ax.set(xlabel='Shots per nonidentity Pauli term', ylabel='Electronic-energy standard deviation (Hartree)')
    ax.legend(fontsize=9)
    save(fig, 'shot-scaling')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path(__file__).parent / 'data')
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'results')
    args = parser.parse_args()
    result = run(args.data, args.output)
    print(json.dumps({key: result[key] for key in ['versions', 'elapsed_seconds']}, indent=2))
    print('All analytic, sector, mapping, framework and probability checks passed.')
