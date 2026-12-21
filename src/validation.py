import numpy as np
import pandas as pd

# Ubah string 'A,B,C' menjadi list ['A', 'B', 'C']
def parse_path(classification):
    if not isinstance(classification, str) or not classification:
        return []
    return classification.split(",")

# Jumlah level awal yang sama pada dua jalur klasifikasi
def shared_depth(path_a, path_b):
    depth = 0
    for a, b in zip(path_a, path_b):
        if a != b:
            break
        depth += 1
    return depth

# Matriks n x n berisi kedalaman bersama tiap pasangan bahasa
def depth_matrix(paths):
    n = len(paths)
    M = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(i + 1, n):
            M[i, j] = M[j, i] = shared_depth(paths[i], paths[j])
    return M

# Ambil elemen di atas diagonal (setiap pasangan dihitung sekali)
def upper(M):
    i, j = np.triu_indices_from(M, k=1)
    return M[i, j]


def pearson(x, y):
    return float(np.corrcoef(x, y)[0, 1])

# Korelasi Spearman = korelasi Pearson dari peringkat data
def spearman(x, y):
    rx = pd.Series(x).rank().to_numpy()
    ry = pd.Series(y).rank().to_numpy()
    return pearson(rx, ry)

# Persentase bahasa yang tetangga terdekatnya satu kelompok (sama di level pertama glottolog)
def nearest_neighbor_agreement(D, paths, level):
    n = D.shape[0]
    hits, total, misses = 0, 0, []
    for i in range(n):
        if len(paths[i]) < level:
            continue
        d = D[i].copy()
        d[i] = np.inf
        j = int(np.argmin(d))
        total += 1
        if paths[i][:level] == paths[j][:level]:
            hits += 1
        else:
            misses.append((i, j))
    pct = 100.0 * hits / total if total else float("nan")
    return pct, total, misses

# Rata-rata jarak di dalam kelompok vs antar kelompok
def within_between(D, labels):
    labels = np.asarray(labels)
    same = labels[:, None] == labels[None, :]
    mask = np.triu(np.ones_like(D, dtype=bool), k=1)
    return float(D[same & mask].mean()), float(D[~same & mask].mean())

# Jarak geografis (km) antar semua titik dengan rumus haversine
def haversine_matrix(lat, lon):
    lat = np.radians(np.asarray(lat, dtype=float))
    lon = np.radians(np.asarray(lon, dtype=float))
    dlat = lat[:, None] - lat[None, :]
    dlon = lon[:, None] - lon[None, :]
    a = (np.sin(dlat / 2) ** 2
         + np.cos(lat[:, None]) * np.cos(lat[None, :]) * np.sin(dlon / 2) ** 2)
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))

# Bandingkan jarak asli D dengan jarak Euclidean antar titik di peta
def map_distortion(D, X):
    diff = X[:, None, :] - X[None, :, :]
    D_map = np.sqrt((diff ** 2).sum(axis=-1))
    return pearson(upper(D), upper(D_map)), D_map