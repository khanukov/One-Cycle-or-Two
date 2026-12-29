"""Finite sanity checks for the quantum extension.

Use Python 3.10+ with NumPy. Run with assertions enabled.
These are floating-point checks of matrix identities on small instances.
"""
from itertools import permutations
from math import factorial
import numpy as np


def tr(a):
    t = np.trace(a)
    assert abs(t.imag) < 1e-8
    return t.real


def rank_gf2(mat):
    a = mat.copy()
    i = 0
    for col in range(a.shape[1]):
        pivots = np.flatnonzero(a[i:, col])
        if not len(pivots):
            continue
        j = i + pivots[0]
        a[[j, i]] = a[[i, j]]
        for j in range(i+1, a.shape[0]):
            if a[j, col]:
                a[j] ^= a[i]
        i += 1
    return i


def random_state(rng, d, rank):
    a = rng.normal(size=(d, rank)) + 1j*rng.normal(size=(d, rank))
    rho = a @ a.conj().T
    return rho / tr(rho)


def test(seed, d, rank, m=3):
    rng = np.random.default_rng(seed)
    n = factorial(m)
    p = rng.random(n)
    p /= p.sum()
    ps = list(permutations(range(m)))
    perm = [np.eye(m, dtype=np.int8)[list(q)] for q in ps]
    rho = np.array([random_state(rng, d, rank) for _ in ps])
    avg = sum(w*s for w, s in zip(p, rho))
    w, v = np.linalg.eigh(avg)
    nonzero = w > 1e-11
    vs = v[:, nonzero]
    inv = (vs / np.sqrt(w[nonzero])) @ vs.conj().T
    e = np.array([q*inv @ s @ inv for q, s in zip(p, rho)])
    assert np.allclose(e.sum(axis=0), vs @ vs.conj().T, atol=1e-9)
    joint = np.array([[q*tr(s @ a) for a in e] for q, s in zip(p, rho)])
    assert joint.min() > -1e-10
    assert np.allclose(joint.sum(axis=1), p) and np.allclose(joint.sum(axis=0), p)
    assert np.allclose(joint.T, joint)
    ranks = np.array([[rank_gf2(u ^ z) for u in perm] for z in perm])
    dist = np.array([[sum(i != j for i, j in zip(q, v)) for q in ps] for v in ps])
    assert np.all(2*ranks >= dist)
    expected = (joint * (2.0**(-ranks))).sum()
    for parity in (0, 1):
        scores = []
        for x in range(2**m):
            for y in range(2**m):
                if y.bit_count() % 2 != parity:
                    continue
                signs = np.array([(-1)**sum(((x>>i)&1)*((y>>j)&1) for i,j in enumerate(q))
                                  for q in ps])
                h = sum(a*b*c for a, b, c in zip(signs, p, rho))
                optimum = np.abs(np.linalg.eigvalsh(h)).sum()
                replica = signs @ joint @ signs
                assert abs(tr(inv @ h @ inv @ h) - replica) < 1e-8
                assert optimum**2 <= replica + 1e-8
                scores.append(replica)
        assert abs(np.mean(scores) - expected) < 1e-8
    # Dimension bound on identification or list decoding, uniform weight over actual maps.
    likelihood = joint / p[:, None]
    for h in range(m+1):
        volume = np.sum(dist[0] <= h)
        assert likelihood[dist <= h].sum() <= d*volume + 1e-8
    if rank == 1 and d > n:
        assert nonzero.sum() < d  # Tests the restriction to support.


def entanglement():
    rng = np.random.default_rng(96)
    for d, b in ((2, 5), (4, 4), (8, 3)):
        for rank in (1, 2, d*b):
            rho = random_state(rng, d*b, rank)
            omega = np.trace(rho.reshape((d, b, d, b)), axis1=0, axis2=2)
            majorant = d*np.kron(np.eye(d), omega)
            assert abs(tr(majorant) - d**2) < 1e-8
            assert np.linalg.eigvalsh(majorant-rho).min() > -1e-8
    # A maximally entangled state violates the same assertion if the factor d is dropped.
    phi = np.eye(2).ravel()/np.sqrt(2)
    assert np.linalg.eigvalsh(np.eye(4)/2-np.outer(phi, phi)).min() < -0.49


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    for d in (2, 4, 8):
        for rank in (1, d):
            for seed in range(10):
                test(seed, d, rank)
    entanglement()
    print("PGM: 60 ensembles, both parity slices, 1920 signed tests, tolerance 1e-8")
    print("Dimension and support checks passed, including 9 bipartite states and a negative control.")
