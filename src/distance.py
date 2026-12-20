import numpy as np

# Jumlah minimum operasi ganti, sisip, hapus untuk mengubah kata a ke b
def levenshtein(a, b):
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a                      # supaya baris lebih pendek
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(
                prev[j] + 1,             # hapus huruf dari a
                curr[j - 1] + 1,         # sisipkan huruf ke a
                prev[j - 1] + cost,      # ganti huruf (atau sama)
            ))
        prev = curr
    return prev[-1] 


_cache = {}

# levenshtein / panjang kata terpanjang
def ldn(a, b):
    """Levenshtein ternormalisasi, nilainya antara 0 (sama) dan 1."""
    key = (a, b) if a <= b else (b, a)
    if key not in _cache:
        _cache[key] = levenshtein(a, b) / max(len(a), len(b))
    return _cache[key]

# rata-rata LDN dari semua konsep yang dimiliki kedua bahasa
def concept_ldn(words_a, words_b):
    """Jarak untuk satu konsep. Kalau ada sinonim, ambil pasangan
    kata yang PALING mirip (LDN terkecil)."""
    return min(ldn(x, y) for x in words_a for y in words_b)


def language_distance(lex_a, lex_b, method="ldn"):
    shared = sorted(set(lex_a) & set(lex_b))
    if not shared:
        return np.nan, 0

    same_meaning = [concept_ldn(lex_a[c], lex_b[c]) for c in shared]
    dist = float(np.mean(same_meaning))

    if method == "ldnd":
        # Rata-rata LDN antar konsep BERBEDA (misal 'mata' vs 'air').
        diff_meaning = [
            concept_ldn(lex_a[c1], lex_b[c2])
            for c1 in shared for c2 in shared if c1 != c2
        ]
        dist = dist / float(np.mean(diff_meaning))

    return dist, len(shared)

# matriks n x n berisi jarak semua pasangan bahasa
def distance_matrix(lexicon, lang_ids, method="ldn"):
    n = len(lang_ids)
    D = np.zeros((n, n))
    shared = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(i + 1, n):
            d, k = language_distance(lexicon[lang_ids[i]],
                                     lexicon[lang_ids[j]], method)
            D[i, j] = D[j, i] = d
            shared[i, j] = shared[j, i] = k
    return D, shared