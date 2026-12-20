# Penerapan SVD untuk Memetakan Kekerabatan Bahasa Daerah di Indonesia

Program pendukung makalah IF2123 Aljabar Linier dan Geometri, ITB.

Program ini menghitung kemiripan 98 bahasa daerah di Indonesia dari 40 kata
dasar dengan jarak Levenshtein, lalu memetakannya ke 2D dengan classical MDS
berbasis SVD. Hasilnya divalidasi dengan klasifikasi Glottolog.

## Cara menjalankan

```bash
pip install -r requirements.txt
python main.py
```

Hasil (grafik, CSV, dan ringkasan angka) tersimpan di folder `output/`.

## Sumber data

Wichmann, S., Holman, E. W., Brown, C. H., Dryer, M. S., & Ran, Q. (eds.). 2025.
*The ASJP Database* (versi 21). https://github.com/lexibank/asjp (CC-BY-4.0).

Folder `data/` hanya berisi potongan data untuk 98 bahasa dan 40 konsep yang
dipakai. Klasifikasi bahasa dari Glottolog (https://glottolog.org).