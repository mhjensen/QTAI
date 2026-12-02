"""Small, transparent simulations for QTAI course 3.

Qubit 0 is the LEFTMOST tensor factor and bit. Energies and probabilities
are exact simulator outputs unless a function explicitly samples shots.
Adapted from M. Hjorth-Jensen's FYS5419 and QuantumComputing textbook.
"""
from itertools import product
from pathlib import Path
import json
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize

PAULI = {'I': np.eye(2, dtype=complex),
         'X': np.array([[0, 1], [1, 0]], complex),
         'Y': np.array([[0, -1j], [1j, 0]], complex),
         'Z': np.diag([1, -1]).astype(complex)}


def bits(n):
    return np.array(list(product([0, 1], repeat=n)), dtype=int)


def pauli(label):
    result = np.array([[1]], complex)
    for letter in label:
        result = np.kron(result, PAULI[letter])
    return result


def matrix(terms):
    return sum(float(c) * pauli(label) for label, c in terms)


def expectation(psi, h):
    return float(np.vdot(psi, h @ psi).real)


def sector(h, n_ones):
    n = int(np.log2(len(h)))
    indices = np.flatnonzero(bits(n).sum(axis=1) == n_ones)
    values, vectors = np.linalg.eigh(h[np.ix_(indices, indices)])
    state = np.zeros(len(h), complex)
    state[indices] = vectors[:, 0]
    return float(values[0]), state, indices


def rotation_y(theta):
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    return np.array([[c, -s], [s, c]], complex)


def optimize_state(h, state, n_params, restarts=4, seed=5419):
    """Fixed-budget multistart BFGS; count ALL objective calls and report failures."""
    rng = np.random.default_rng(seed)
    runs, best, total = [], None, 0
    for k in range(restarts):
        history = []
        def objective(theta):
            energy = expectation(state(theta), h)
            history.append(energy)
            return energy
        x0 = rng.uniform(-np.pi, np.pi, n_params)
        result = minimize(objective, x0, method='BFGS',
                          options={'gtol': 1e-7, 'maxiter': 250})
        run = {'energy': float(result.fun), 'theta': result.x.tolist(),
               'nfev': int(result.nfev), 'success': bool(result.success),
               'message': str(result.message), 'history': history}
        runs.append(run)
        total += result.nfev
        if best is None or result.fun < best['energy']:
            best = run
    return {**best, 'total_nfev': int(total), 'runs': runs, 'seed': seed}


def sample_energy(terms, psi, shots=4096, seed=5419):
    """Independent projective Pauli measurements; shots PER nonidentity term.

    Sampling the +/-1 spectral distribution is equivalent to ideal basis
    rotations and parity measurement. It is not a gate-noise model.
    Returns observed energy, exact-model SE, plug-in SE and total shots.
    """
    rng = np.random.default_rng(seed)
    energy, variance, plugin_variance, total = 0., 0., 0., 0
    for label, coefficient in terms:
        if set(label) == {'I'}:
            energy += coefficient
            continue
        mean = np.clip(expectation(psi, pauli(label)), -1., 1.)
        observed = 2 * rng.binomial(shots, (1 + mean) / 2) / shots - 1
        energy += coefficient * observed
        variance += coefficient**2 * (1 - mean**2) / shots
        plugin_variance += coefficient**2 * (1 - observed**2) / max(shots - 1, 1)
        total += shots
    return {'energy': float(energy), 'model_standard_error': float(np.sqrt(variance)),
            'estimated_standard_error': float(np.sqrt(plugin_variance)),
            'shots_per_term': shots, 'total_shots': total}


def load_h2(data_dir=None):
    base = Path(data_dir) if data_dir else Path(__file__).resolve().parent / 'data'
    data = json.loads((base / 'h2_sto3g.json').read_text())
    return data, matrix(data['electronic_terms'])


def h2_state(theta):
    """One double-excitation angle, HF |1010> and excited |0101>.

    Exact ground-state manifold for this inversion-symmetric minimal-basis
    H2 fixture; this completeness is NOT generic for molecular systems.
    """
    psi = np.zeros(16, complex)
    psi[10], psi[5] = np.cos(theta[0]), np.sin(theta[0])
    return psi


def annihilate(n, orbital):
    """Jordan-Wigner: a_p = Z_0 ... Z_(p-1) (X_p+iY_p)/2."""
    out = np.array([[1]], complex)
    for q in range(n):
        op = PAULI['Z'] if q < orbital else PAULI['I']
        if q == orbital:
            op = (PAULI['X'] + 1j * PAULI['Y']) / 2
        out = np.kron(out, op)
    return out


def hubbard_dimer(t=1., u=4.):
    """Sites (0up, 0down, 1up, 1down); open boundary, no chemical potential."""
    a = [annihilate(4, p) for p in range(4)]
    occupation = [x.conj().T @ x for x in a]
    h = sum(-t * (a[i].conj().T @ a[j] + a[j].conj().T @ a[i])
            for i, j in [(0, 2), (1, 3)])
    return h + u * (occupation[0] @ occupation[1] + occupation[2] @ occupation[3])


def hubbard_state(theta):
    # Singlet and symmetric double occupancy in the stated Fock convention.
    singlet, doublon = np.zeros(16, complex), np.zeros(16, complex)
    singlet[9], singlet[6] = 1 / np.sqrt(2), -1 / np.sqrt(2)
    doublon[12] = doublon[3] = 1 / np.sqrt(2)
    return np.cos(theta[0]) * singlet + np.sin(theta[0]) * doublon


def pairing_terms(levels=4, g=1., spacing=1.):
    """Textbook normalization: H = 2 sum eps_p n_p - (g/2) sum P+_p P_q.

    Seniority-zero encoding, one qubit per PAIR level; |1> means occupied.
    """
    terms = []
    for p in range(levels):
        c = spacing * p - g / 4
        terms.append(('I' * levels, c))
        label = ['I'] * levels
        label[p] = 'Z'
        terms.append((''.join(label), -c))
        for q in range(p + 1, levels):
            for letter in 'XY':
                label = ['I'] * levels
                label[p] = label[q] = letter
                terms.append((''.join(label), -g / 4))
    # Combine equal identity terms for honest measurement counting.
    merged = {}
    for label, c in terms:
        merged[label] = merged.get(label, 0.) + c
    return [(label, c) for label, c in merged.items() if abs(c) > 1e-14]


def pairing_state(theta):
    """Four real pair-exchange rotations from |1100>, no number leakage."""
    psi = np.zeros(16, complex)
    psi[12] = 1
    for angle, (i, a) in zip(theta, [(0, 2), (0, 3), (1, 2), (1, 3)]):
        for k, occupations in enumerate(bits(4)):
            if occupations[i] == 1 and occupations[a] == 0:
                j = k ^ (1 << (3 - i)) ^ (1 << (3 - a))
                c, s = np.cos(angle), np.sin(angle)
                vi, vj = psi[k], psi[j]
                psi[k], psi[j] = c * vi - s * vj, s * vi + c * vj
    return psi


def qubo_ising(q, offset=0.):
    """Symmetric Q convention: C=x^T Q x+offset; each cross term occurs twice."""
    q = np.asarray(q, float)
    assert np.allclose(q, q.T)
    j = np.triu(q, 1) / 2
    h = -q.sum(axis=1) / 2
    constant = offset + np.trace(q) / 2 + np.triu(q, 1).sum() / 2
    return h, j, float(constant)


def qubo_costs(q, offset=0.):
    x = bits(len(q))
    return np.einsum('bi,ij,bj->b', x, q, x) + offset


def ising_costs(h, j, constant=0.):
    z = 1 - 2 * bits(len(h))
    return z @ h + np.einsum('bi,ij,bj->b', z, j, z) + constant


def maxcut_qubo(n, edges):
    q = np.zeros((n, n))
    for i, j in edges:
        q[i, i] -= 1
        q[j, j] -= 1
        q[i, j] += 1
        q[j, i] += 1
    return q


def portfolio_qubo(mu, covariance, risk=1., penalty=.3, k=2):
    n = len(mu)
    q = risk * np.asarray(covariance) + penalty * np.ones((n, n))
    q[np.diag_indices(n)] += -np.asarray(mu) - 2 * penalty * k
    return q, penalty * k**2


def qaoa_state(angles, costs):
    """Apply cost then mixer in each layer: exp(-i beta sum X) exp(-i gamma C).

    Angles = [gamma_0,...,gamma_(p-1),beta_0,...,beta_(p-1)]. Minimize cost.
    """
    p, n = len(angles) // 2, int(np.log2(len(costs)))
    psi = np.ones(len(costs), complex) / np.sqrt(len(costs))
    indices = np.arange(len(costs))
    for gamma, beta in zip(angles[:p], angles[p:]):
        psi *= np.exp(-1j * gamma * costs)
        for q in range(n):
            psi = np.cos(beta) * psi - 1j * np.sin(beta) * psi[indices ^ (1 << (n - q - 1))]
    return psi


def optimize_qaoa(costs, p=1, restarts=6, seed=5419):
    """Training uses exact expectations; finite-shot readout is separate."""
    return optimize_state(np.diag(costs), lambda a: qaoa_state(a, costs),
                          2 * p, restarts, seed)


def selection_metrics(probabilities, raw_costs, feasible):
    feasible = np.asarray(feasible, bool)
    optimum = np.min(raw_costs[feasible])
    optimal = feasible & np.isclose(raw_costs, optimum, atol=1e-10, rtol=0)
    pf = float(np.sum(probabilities[feasible]))
    return {'feasible_probability': pf,
            'optimal_feasible_probability': float(np.sum(probabilities[optimal])),
            'conditional_feasible_cost': float(probabilities[feasible] @ raw_costs[feasible] / pf) if pf else None,
            'best_feasible_cost': float(optimum)}


def sample_distribution(probabilities, shots=4096, seed=5419):
    counts = np.random.default_rng(seed).multinomial(shots, probabilities)
    return counts


SYNTHETIC_MU = np.array([.12, .10, .08, .15])
SYNTHETIC_COV = np.array([[.100, .020, .010, .030], [.020, .080, .020, .010],
                          [.010, .020, .060, .020], [.030, .010, .020, .090]])
