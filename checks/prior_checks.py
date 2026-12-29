"""Section 9 with a fixed receiver marginal, including shared separable states."""
from itertools import product, permutations
import numpy as np
if not __debug__:
    raise SystemExit('Enable assertions')


def rank(a, b):
    m = len(a)
    unseen = set(range(m))
    rank = m
    while unseen:
        rank -= 1
        j = next(iter(unseen))
        while j in unseen:
            unseen.remove(j)
            j = a.index(b[j])
    return rank


for m in range(2, 8):
    queries = np.array(list(product(range(2), repeat=m)))
    kernel_count = 0
    for a in permutations(range(m)):
        ker = (queries[:, a] == queries).all(axis=1)
        for parity in range(2):
            p = ker[queries.sum(1) % 2 == parity].mean()
            kernel_count += int(p != 2.0 ** (-rank(list(range(m)), a)))
    assert bool(kernel_count) == (m % 2 == 0)
    if m == 4:
        assert kernel_count == 18
    print('m', m, 'parity-slice deviations (even m only)', kernel_count)


rng = np.random.default_rng(2082)


def cn(a, b):
    return rng.normal(size=(a, b)) + 1j * rng.normal(size=(a, b))


def powers(A, e):
    l, V = np.linalg.eigh(A)
    keep = l > 1e-11
    return V[:, keep] * l[keep] ** e @ V[:, keep].conj().T


def dmat(X):
    A = X @ X.conj().T
    return A / A.trace()


def opnorm(A):
    return np.abs(np.linalg.eigvalsh(A)).sum()


def psd(A):
    assert np.linalg.eigvalsh(A).min() > -1e-08
m = 3
L = list(permutations(range(m)))
n = len(L)
queries = np.array(list(product(range(2), repeat=m)))
D = np.array([[sum((i != j for i, j in zip(a, b))) for a in L] for b in L])
K = np.array([[2.0 ** (-rank(a, b)) for a in L] for b in L])
for model in ['single', 'separable', 'quantum', 'compressed']:
    for repeat in range(20):
        q = 2

        def fields():
            if model == 'single':
                return (np.array([dmat(cn(q, 1)) for a in L]), np.eye(q))
            if model == 'separable':
                Bob = [dmat(cn(4, 1)) for j in range(4)]
                return (np.array([sum((np.kron(dmat(cn(2, 1)), M) for M in Bob)) / 4 for a in L]),
                        np.kron(np.eye(q), sum(Bob) / 4))
            # bipartite pure state shared on Alice(q*multiplicity) and Bob(b)
            # Local isometries on Alice and trace over private memory
            b = 4
            t = 4 if model == 'quantum' else 1
            v = cn(q * t, b)
            v /= np.linalg.norm(v)
            bob = v.T @ v.conj()

            def state():
                u, r = np.linalg.qr(cn(q * t, q * t))
                u = u * (np.diag(r) / np.abs(np.diag(r)))
                return dmat((u @ v).reshape(t, q * b).T)
            return (np.array([state() for a in L]), q * np.kron(np.eye(q), bob))
        X, T = fields()
        # The same Bob marginal is needed for every hidden permutation.
        bdim = T.shape[0] // q
        for x in X:
            psd(T - x)
            output = np.trace(x.reshape(q, bdim, q, bdim), axis1=0, axis2=2)
            factor = q if model in ('quantum', 'compressed') else 1
            assert np.allclose(T, factor * np.kron(np.eye(q), output))
        assert np.isclose(T.trace().real, q * factor)
        p = rng.uniform(size=n)
        p /= p.sum()
        R = np.einsum('i,ijk->jk', p, X)
        Q = powers(R, -0.5)
        V = powers(R, -0.25)
        E = p[:, None, None] * (Q @ X @ Q)
        psd(np.eye(len(T)) - E.sum(0))
        P = np.einsum('ijk,hkj->ih', X, E)
        assert np.allclose(P.imag, 0) and np.allclose(P.sum(1), 1)
        for h in range(m + 1):
            assert (P.real * (D <= h)).sum() <= T.trace().real * max((D <= h).sum(1)) + 1e-07
        for parity in [0, 1]:
            avg = []
            for x in queries:
                for y in queries[queries.sum(1) % 2 == parity]:
                    f = np.array([(-1) ** int(x @ y[list(a)]) for a in L])
                    H = np.einsum('i,ijk->jk', f * p, X)
                    w = V @ H @ V
                    l = np.trace(w @ w).real
                    assert opnorm(H) ** 2 <= l + 1e-07
                    assert np.allclose(l, p * f @ P @ f)
                    avg.append(l)
            assert np.allclose(np.mean(avg), np.sum(p[:, None] * P * K))
    print(model, '20 ensembles passed', flush=True)
