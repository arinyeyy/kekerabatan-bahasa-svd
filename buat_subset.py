"""
buat_subset.py
Membuat potongan data ASJP berisi hanya bahasa dan konsep yang dipakai.

Sebelum menjalankan, taruh tiga file dari folder cldf/ data ASJP lengkap
(languages.csv, forms.csv, parameters.csv) langsung di folder data_lengkap/.

Cara menjalankan (dari folder utama repo):
    python buat_subset.py
"""
from pathlib import Path

import pandas as pd

from src.config import SELECTED_LANGUAGES

SUMBER = Path("data_asli")           # berisi 3 file CSV data lengkap
TUJUAN = Path("data/asjp/cldf")         # subset yang di-upload ke GitHub
TUJUAN.mkdir(parents=True, exist_ok=True)

# Semua ID bahasa dari config.py, digabung jadi satu list
ids = [i for daftar in SELECTED_LANGUAGES.values() for i in daftar]

languages = pd.read_csv(SUMBER / "languages.csv")
parameters = pd.read_csv(SUMBER / "parameters.csv")
forms = pd.read_csv(SUMBER / "forms.csv", low_memory=False)

# 40 konsep inti ASJP ditandai '*' di depan namanya
konsep_inti = parameters[parameters["Name"].str.startswith("*")]["ID"]

languages_sub = languages[languages["ID"].isin(ids)]
forms_sub = forms[forms["Language_ID"].isin(ids)
                  & forms["Parameter_ID"].isin(konsep_inti)]

languages_sub.to_csv(TUJUAN / "languages.csv", index=False)
parameters.to_csv(TUJUAN / "parameters.csv", index=False)
forms_sub.to_csv(TUJUAN / "forms.csv", index=False)

print(f"Bahasa : {len(languages)} -> {len(languages_sub)}")
print(f"Kata   : {len(forms)} -> {len(forms_sub)}")
print(f"Subset data tersimpan di {TUJUAN}")