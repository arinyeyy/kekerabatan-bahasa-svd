# Daftar bahasa yang dianalisis.
# Kunci  = nama wilayah (dipakai untuk warna plot "per wilayah").
# Nilai  = daftar ID bahasa sesuai kolom `ID` di languages.csv ASJP.
SELECTED_LANGUAGES = {
    "Sumatra": [
        "ACEH", "GAYO", "KARO_BATAK", "TOBA_BATAK", "NIAS_SOUTHERN",
        "SIMALUR", "MENTAWAI", "MINANGKABAU", "KERINCI_2", "JAMBI_MALAY",
        "MUSI", "REJANG", "ENGGANO", "LAMPUNG", "KOMERING",
    ],
    "Jawa-Bali-NTB": [
        "INDONESIAN", "SUNDANESE", "YOGYAKARTA", "TENGGER_NGADAS",
        "MADURESE", "BALI", "SASAK", "SUMBAWA",
    ],
    "Kalimantan": [
        "BANJARESE_MALAY", "MALAY_TENGGARONG_KUTAI", "SALAKO_BADAMEA",
        "MUALANG", "JANGKANG", "KAPUAS_KAHAYAN", "KADORIH", "SAMIHIM",
        "LAWANGAN", "TUNJUNG", "KAYAN_KAYAN_RIVER",
    ],
    "Sulawesi": [
        "BUGINESE", "MAKASAR", "MANDAR", "SADAN", "KAILI_UNDE", "BAREE",
        "TOLAKI_ASERA", "MUNA", "WOLIO", "TUKANG_BESI_NORTHERN",
        "GORONTALO", "MONGONDOW", "TONTEMBOAN", "TOMBULU", "SANGIR",
        "INDONESIAN_BAJAU",
    ],
    "Nusa Tenggara": [
        "BIMA", "MANGGARAI", "NGADHA", "ENDE", "SIKA",
        "LAMAHOLOT_ILE_MANDIRI", "KEDANG", "KAMBERA", "GAURA_NGGAURA",
        "SAVU", "DHAO", "UAB_METO", "KLON", "ABUI", "BUNAQ",
    ],
    "Maluku": [
        "BURU_MASARETE", "SULA", "ASILULU", "SAPARUA_OUW", "TULEHU",
        "ALUNE", "BOBOT", "AMBON_MALEIS", "KEI", "YAMDENA", "SELARU",
        "TERNATE", "TIDORE", "GALELA",
    ],
    "Papua": [
        "BIAK", "WANDAMEN", "BUTLEH", "LANI", "DANI_UPPER_GRAND_VALLEY",
        "PASS_VALLEY_YALI", "KAPAUKU", "MONI_4", "ASMAT_CENTRAL_2",
        "KAMORO_2", "SENTANI", "MARIND", "NINATIE_MUYU", "MEYAH", "HATAM",
        "ABUN", "TEHIT", "BAUZI", "AMBADAIRU",
    ],
}

# Jumlah dimensi peta hasil MDS (2 = peta datar).
N_COMPONENTS = 2

# Buang kata yang ditandai sebagai kata serapan (kolom `Loan` di ASJP).
EXCLUDE_LOANWORDS = True

# Minimal jumlah kata yang dimiliki BERSAMA oleh dua bahasa agar jaraknya dianggap sah
MIN_SHARED_CONCEPTS = 15

# Simbol pengubah (modifier) dalam ASJPcode yang dihapus sebelum menghitung jarak
ASJP_MODIFIERS = '*"~$ -'

# Ukuran gambar dan resolusi file plot.
FIGURE_DPI = 200