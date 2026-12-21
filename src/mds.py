import numpy as np

# Hitung B = -1/2 * J D^2 J.
def double_center(D):
    n = D.shape[0]
    J = np.eye(n) - np.ones((n, n)) / n
    return -0.5 * J @ (D ** 2) @ J

# MDS memakai SVD
def mds_svd(D, k=2):
    B = double_center(D)
    U, S, Vt = np.linalg.svd(B)

    # Tanda nilai eigen ke-i = tanda dari u_i . v_i
    signs = np.sign(np.sum(U * Vt.T, axis=0))
    signs[signs == 0] = 1
    eig_from_svd = S * signs

    # Pilih k komponen dengan nilai eigen POSITIF terbesar.
    positive = [i for i in range(len(S)) if eig_from_svd[i] > 1e-12]
    chosen = positive[:k]
    X = U[:, chosen] * np.sqrt(S[chosen])

    eigvals = np.sort(eig_from_svd)[::-1]
    #  X : koordinat (n x k), eigvals: semua nilai eigen B, B: matriks hasil pemusatan ganda
    return X, eigvals, B

# Cek nilai eigen dari SVD sama dengan np.linalg.eigh
def verify_with_eigh(B, eigvals_svd):
    eig_direct = np.sort(np.linalg.eigvalsh(B))[::-1]
    return float(np.max(np.abs(eig_direct - eigvals_svd)))  # selisih maksimum

# Ringkasan seberapa baik peta mewakiliki data, explained: eigen positif, negatif: eigen negatif
def variance_summary(eigvals, k=2):
    pos = eigvals[eigvals > 0]
    neg = eigvals[eigvals < 0]
    explained = pos[:k].sum() / pos.sum()
    per_component = pos[:k] / pos.sum()
    negative = np.abs(neg).sum() / np.abs(eigvals).sum()
    return {
        "explained": float(explained),
        "per_component": per_component.tolist(),
        "negative_ratio": float(negative),
        "n_positive": int(len(pos)),
        "n_negative": int(len(neg)),
    }
