import argparse
import time
from pathlib import Path
import numpy as np
import pandas as pd

from src import config
from src.data_loader import (asjp40_concepts, build_lexicon, find_cldf_dir, load_asjp, select_languages)
from src.distance import distance_matrix
from src.mds import mds_svd, variance_summary, verify_with_eigh
from src.validation import (depth_matrix, haversine_matrix, map_distortion, nearest_neighbor_agreement, parse_path, spearman, upper, within_between)
from src.visualization import (plot_depth_vs_distance, plot_eigenvalues, plot_geo_vs_distance, plot_heatmap, plot_map)

# Sederhanakan nama keluarga bahasa untuk warna plot
def family_group(family):
    if family == "Austronesian":
        return "Austronesia"
    if family == "Nuclear Trans New Guinea":
        return "Trans New Guinea"
    if family in ("Timor-Alor-Pantar", "North Halmahera"):
        return family
    return "Papua lainnya"


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--method", choices=["ldn", "ldnd"], default="ldn")
    parser.add_argument("--include-loans", action="store_true")
    args = parser.parse_args()

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    report = []                       # baris-baris ringkasan hasil

    def log(text=""):
        print(text)
        report.append(text)

    log("[1] Membaca data ASJP ...")
    cldf = find_cldf_dir(args.data_dir)
    languages, parameters, forms = load_asjp(cldf)
    concepts = asjp40_concepts(parameters)
    langs = select_languages(languages, config.SELECTED_LANGUAGES)
    ids = langs["ID"].tolist()
    labels = langs["Label"].tolist()
    paths = [parse_path(c) for c in langs["classification_glottolog"]]
    log(f"    Folder data      : {cldf}")
    log(f"    Konsep inti      : {len(concepts)}")
    log(f"    Bahasa dipilih   : {len(ids)}")

    log("\n[2] Membentuk daftar kata ...")
    exclude = config.EXCLUDE_LOANWORDS and not args.include_loans
    lexicon, n_loans = build_lexicon(forms, ids, list(concepts), exclude)
    coverage = [len(lexicon[i]) for i in ids]
    log(f"    Kata serapan     : {n_loans} "
        f"({'dibuang' if exclude else 'diikutkan'})")
    log(f"    Konsep per bahasa: min {min(coverage)}, "
        f"median {int(np.median(coverage))}, maks {max(coverage)}")

    log(f"\n[3] Menghitung matriks jarak ({args.method.upper()}) ...")
    t0 = time.time()
    D, shared = distance_matrix(lexicon, ids, args.method)
    min_shared = int(upper(shared).min())
    log(f"    Ukuran matriks   : {D.shape[0]} x {D.shape[1]}")
    log(f"    Waktu            : {time.time() - t0:.1f} detik")
    log(f"    Konsep bersama minimum antar pasangan: {min_shared}")
    if min_shared < config.MIN_SHARED_CONCEPTS:
        log("    [peringatan] ada pasangan dengan konsep bersama sedikit")
    iu = np.triu_indices_from(D, k=1)
    closest = np.argmin(D[iu])
    farthest = np.argmax(D[iu])
    log(f"    Pasangan termirip: {labels[iu[0][closest]]} - "
        f"{labels[iu[1][closest]]} ({D[iu][closest]:.3f})")
    log(f"    Pasangan terjauh : {labels[iu[0][farthest]]} - "
        f"{labels[iu[1][farthest]]} ({D[iu][farthest]:.3f})")

    log("\n[4] Classical MDS dengan SVD ...")
    X, eigvals, B = mds_svd(D, config.N_COMPONENTS)
    err = verify_with_eigh(B, eigvals)
    var = variance_summary(eigvals, config.N_COMPONENTS)
    r_map, _ = map_distortion(D, X)
    log(f"    Selisih nilai eigen SVD vs eigh : {err:.2e} (harus ~0)")
    log(f"    5 nilai eigen terbesar          : "
        f"{np.round(eigvals[:5], 4).tolist()}")
    log(f"    Nilai eigen positif / negatif   : "
        f"{var['n_positive']} / {var['n_negative']}")
    log(f"    Porsi massa nilai eigen negatif : {var['negative_ratio']*100:.1f}%")
    log(f"    Variansi ditangkap 2 dimensi    : {var['explained']*100:.1f}% "
        f"(dim1 {var['per_component'][0]*100:.1f}%, "
        f"dim2 {var['per_component'][1]*100:.1f}%)")
    log(f"    Korelasi jarak asli vs jarak peta 2D: {r_map:.3f}")

    log("\n[5] Validasi ...")
    depths = depth_matrix(paths)
    rho_depth = spearman(upper(depths), upper(D))
    log(f"    Spearman (kedalaman silsilah vs jarak): {rho_depth:.3f} "
        "(negatif = sesuai harapan)")
    log("    Rata-rata jarak per kedalaman bersama:")
    for lv in sorted(set(upper(depths))):
        m = upper(depths) == lv
        log(f"      kedalaman {lv}: {upper(D)[m].mean():.3f}  (n={m.sum()})")

    family = [p[0] if p else "?" for p in paths]
    w, b = within_between(D, family)
    log(f"    Jarak rata-rata dalam keluarga : {w:.3f}")
    log(f"    Jarak rata-rata antar keluarga : {b:.3f}")

    log("    Kecocokan tetangga terdekat (matriks jarak asli):")
    nn_misses = {}
    for level in (1, 2, 3, 4):
        pct, total, misses = nearest_neighbor_agreement(D, paths, level)
        nn_misses[level] = misses
        log(f"      level {level}: {pct:5.1f}%  dari {total} bahasa")
    log("    Contoh yang meleset pada level 3 (bahasa -> tetangga terdekat):")
    for i, j in nn_misses[3][:12]:
        log(f"      {labels[i]:<28} -> {labels[j]:<28} "
            f"(jarak {D[i, j]:.3f}, kedalaman bersama {depths[i, j]})")

    geo = haversine_matrix(langs["Latitude"], langs["Longitude"])
    rho_geo = spearman(upper(geo), upper(D))
    log(f"    Spearman (jarak geografis vs jarak leksikal): {rho_geo:.3f}")

    log("\n[6] Menyimpan hasil ke folder output/ ...")
    groups_family = [family_group(f) for f in langs["Family"]]
    plot_map(X, labels, groups_family,
             "Peta kekerabatan bahasa (classical MDS via SVD), warna = keluarga bahasa",
             out / "peta_2d_keluarga.png", var["per_component"])
    plot_map(X, labels, langs["Region"].tolist(),
             "Peta kekerabatan bahasa (classical MDS via SVD), warna = wilayah",
             out / "peta_2d_wilayah.png", var["per_component"])

    an = np.array([f == "Austronesian" for f in langs["Family"]])
    an_idx = np.where(an)[0]
    X_an, eig_an, _ = mds_svd(D[np.ix_(an_idx, an_idx)], 2)
    var_an = variance_summary(eig_an, 2)
    plot_map(X_an, [labels[i] for i in an_idx],
             langs.loc[an, "Region"].tolist(),
             "Bahasa Austronesia saja (MDS ulang), warna = wilayah",
             out / "peta_2d_austronesia.png", var_an["per_component"])

    plot_eigenvalues(eigvals, out / "nilai_eigen.png")
    order = np.argsort(langs["classification_glottolog"].fillna("").to_numpy())
    plot_heatmap(D, labels, order, out / "heatmap_jarak.png")
    plot_depth_vs_distance(upper(depths), upper(D),
                           out / "kedalaman_vs_jarak.png", rho_depth)
    same_fam = upper(np.array(family)[:, None] == np.array(family)[None, :])
    plot_geo_vs_distance(upper(geo), upper(D), same_fam,
                         out / "geografi_vs_jarak.png", rho_geo)

    pd.DataFrame(D, index=ids, columns=ids).round(4).to_csv(out / "matriks_jarak.csv")
    coords = langs[["ID", "Label", "Region", "Family",
                    "classification_glottolog", "Latitude", "Longitude"]].copy()
    coords["Dim1"], coords["Dim2"] = X[:, 0], X[:, 1]
    coords["Jumlah_konsep"] = coverage
    coords.to_csv(out / "koordinat_mds.csv", index=False)
    (out / "ringkasan_hasil.txt").write_text("\n".join(report), encoding="utf-8")
    print("    Selesai. Lihat folder output/.")

main()