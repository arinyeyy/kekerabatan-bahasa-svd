import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.config import FIGURE_DPI

PALETTE = ["#1f77b4", "#d62728", "#2ca02c", "#ff7f0e", "#9467bd",
           "#8c564b", "#e377c2", "#17becf", "#7f7f7f", "#bcbd22"]


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=FIGURE_DPI)
    plt.close(fig)

# Scatter plot peta 2D, titik diwarnai sesuai groups
def plot_map(X, labels, groups, title, path, var=None):
    fig, ax = plt.subplots(figsize=(12, 9))
    unique = list(dict.fromkeys(groups))
    for idx, g in enumerate(unique):
        m = np.array([x == g for x in groups])
        ax.scatter(X[m, 0], X[m, 1], s=40, color=PALETTE[idx % len(PALETTE)],
                   label=f"{g} ({m.sum()})", edgecolor="white", linewidth=0.5)
    for (x, y), name in zip(X, labels):
        ax.annotate(name, (x, y), fontsize=6, alpha=0.8,
                    xytext=(3, 2), textcoords="offset points")
    xl, yl = "Dimensi 1", "Dimensi 2"
    if var is not None:
        xl += f" ({var[0]*100:.1f}%)"
        yl += f" ({var[1]*100:.1f}%)"
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(title)
    ax.axhline(0, color="#ddd", lw=0.8, zorder=0)
    ax.axvline(0, color="#ddd", lw=0.8, zorder=0)
    ax.legend(fontsize=8, loc="best")
    _save(fig, path)

# Grafik nilai eigen (scree plot) termasuk yang negatif
def plot_eigenvalues(eigvals, path, top=20):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    shown = eigvals[:top]
    colors = ["#1f77b4" if v > 0 else "#d62728" for v in shown]
    axes[0].bar(range(1, len(shown) + 1), shown, color=colors)
    axes[0].set_xticks(range(1, len(shown) + 1))
    axes[0].set_title(f"{top} nilai eigen terbesar dari B")
    axes[0].set_xlabel("Komponen ke-")
    axes[0].set_ylabel("Nilai eigen")

    colors_all = ["#1f77b4" if v > 0 else "#d62728" for v in eigvals]
    axes[1].bar(range(1, len(eigvals) + 1), eigvals, color=colors_all)
    axes[1].axhline(0, color="black", lw=0.8)
    axes[1].set_title("Semua nilai eigen (merah = negatif)")
    axes[1].set_xlabel("Komponen ke-")
    _save(fig, path)

# Heatmap matriks jarak, baris diurutkan sesuai klasifikasi
def plot_heatmap(D, labels, order, path):
    Dp = D[np.ix_(order, order)]
    names = [labels[i] for i in order]
    fig, ax = plt.subplots(figsize=(13, 11))
    im = ax.imshow(Dp, cmap="viridis")
    ax.set_xticks(range(len(names)))
    ax.set_yticks(range(len(names)))
    ax.set_xticklabels(names, rotation=90, fontsize=4.5)
    ax.set_yticklabels(names, fontsize=4.5)
    ax.set_title("Matriks jarak leksikal (diurutkan menurut klasifikasi Glottolog)")
    fig.colorbar(im, ax=ax, shrink=0.8, label="Jarak (makin terang = makin berbeda)")
    _save(fig, path)

# Boxplot jarak untuk tiap nilai kedalaman bersama
def plot_depth_vs_distance(depths, dists, path, rho=None):
    levels = sorted(set(depths))
    data = [dists[depths == lv] for lv in levels]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.boxplot(data, showfliers=False)
    ax.set_xticks(range(1, len(levels) + 1))
    ax.set_xticklabels([f"{lv}\n(n={len(d)})" for lv, d in zip(levels, data)])
    ax.set_xlabel("Kedalaman bersama pada silsilah Glottolog")
    ax.set_ylabel("Jarak leksikal")
    title = "Makin dekat kekerabatan menurut ahli, makin kecil jarak hitungan"
    if rho is not None:
        title += f"\nSpearman rho = {rho:.3f}"
    ax.set_title(title)
    _save(fig, path)

# Scatter jarak geografis vs jarak leksikal
def plot_geo_vs_distance(geo, dist, same_family, path, r=None):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(geo[~same_family], dist[~same_family], s=4, alpha=0.3,
               color="#d62728", label="beda keluarga")
    ax.scatter(geo[same_family], dist[same_family], s=4, alpha=0.3,
               color="#1f77b4", label="satu keluarga")
    ax.set_xlabel("Jarak geografis (km)")
    ax.set_ylabel("Jarak leksikal")
    title = "Jarak geografis vs jarak leksikal"
    if r is not None:
        title += f" (Spearman rho = {r:.3f})"
    ax.set_title(title)
    ax.legend(markerscale=4)
    _save(fig, path)
