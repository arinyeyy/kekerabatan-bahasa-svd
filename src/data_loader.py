from pathlib import Path
import pandas as pd
from src.config import ASJP_MODIFIERS

def find_cldf_dir(data_dir):
    data_dir = Path(data_dir)
    candidates = sorted(data_dir.glob("**/cldf/languages.csv"))
    if not candidates:
        raise FileNotFoundError(
            f"File languages.csv tidak ditemukan di '{data_dir}'.\n"
        )
    return candidates[0].parent

# Baca tiga file CSV utama ASJP
def load_asjp(cldf_dir):
    cldf_dir = Path(cldf_dir)
    languages = pd.read_csv(cldf_dir / "languages.csv")
    parameters = pd.read_csv(cldf_dir / "parameters.csv")
    forms = pd.read_csv(
        cldf_dir / "forms.csv",
        usecols=["Language_ID", "Parameter_ID", "Form", "Loan"],
        low_memory=False,
    )
    return languages, parameters, forms

# 40 Konsep inti asjp ditandai "*"
def asjp40_concepts(parameters):
    core = parameters[parameters["Name"].str.startswith("*")]
    return {int(r.ID): r.Name.lstrip("*") for r in core.itertuples()}

# Ambil baris bahasa yang ada di config.py dan tambahkan kolom region.
def select_languages(languages, selected):
    rows = []
    missing = []
    for region, ids in selected.items():
        for lang_id in ids:
            match = languages[languages["ID"] == lang_id]
            if match.empty:
                missing.append(lang_id)
                continue
            row = match.iloc[0].copy()
            row["Region"] = region
            rows.append(row)

    if missing:
        print(f"ID berikut tidak ada di data dan dilewati: {missing}")

    result = pd.DataFrame(rows).reset_index(drop=True)
    # Nama tampilan: pakai nama Glottolog; kalau kosong pakai ID.
    result["Label"] = result["Glottolog_Name"].fillna(result["ID"])
    return result

# Bersihkan satu kata ASJPcode: hapus simbol pengubah dan spasi.
def clean_form(form):
    if not isinstance(form, str):
        return ""
    for ch in ASJP_MODIFIERS:
        form = form.replace(ch, "")
    return form

# Bikin kamus 40 konsep inti dari 98 bahasa di config tanpa kata serapan
def build_lexicon(forms, lang_ids, concept_ids, exclude_loans=True):
    df = forms[
        forms["Language_ID"].isin(lang_ids)
        & forms["Parameter_ID"].isin(concept_ids)
    ].copy()

    n_loans = int(df["Loan"].fillna(False).astype(bool).sum())
    if exclude_loans:
        df = df[~df["Loan"].fillna(False).astype(bool)]

    df["Clean"] = df["Form"].map(clean_form)
    df = df[df["Clean"].str.len() > 0]

    lexicon = {lang: {} for lang in lang_ids}
    for row in df.itertuples():
        words = lexicon[row.Language_ID].setdefault(int(row.Parameter_ID), [])
        if row.Clean not in words:
            words.append(row.Clean)

    return lexicon, n_loans