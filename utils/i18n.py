import streamlit as st

LANG_OPTIONS = {"EN": "en", "ID": "id"}

TRANSLATIONS = {
    
    "nav_overview": {"en": "Overview", "id": "Ringkasan"},
    "nav_vectors": {"en": "Vector Operations", "id": "Operasi Vektor"},
    "nav_transformations": {"en": "Geometric Transformations", "id": "Transformasi Geometri"},
    "nav_practice": {"en": "Practice Mode", "id": "Mode Latihan"},
    "nav_more": {"en": "More", "id": "Lainnya"},
    "glossary_btn": {"en": "Glossary (ID/EN)", "id": "Glosarium (ID/EN)"},
    "footer_sub": {
        "en": "Industrial Engineering, President University",
        "id": "Teknik Industri, President University",
    },
    "footer_built": {"en": "Built with Streamlit", "id": "Dibuat dengan Streamlit"},

    
    "prac_title": {"en": "Practice Mode", "id": "Mode Latihan"},
    "prac_cfg_title": {"en": "Configure Your Practice Quiz", "id": "Atur Kuis Latihan"},
    "prac_cfg_desc": {
        "en": (
            "Choose a specific topic or practice with a random mix. "
            "Your score, performance charts, hints, and step-by-step explanations "
            "will be shown after you finish the attempt."
        ),
        "id": (
            "Pilih topik tertentu atau latihan campuran acak. "
            "Skor, grafik performa, petunjuk (hint), dan pembahasan langkah demi langkah "
            "akan ditampilkan setelah kamu menyelesaikan kuis."
        ),
    },
    "prac_topic": {"en": "Topic", "id": "Topik"},
    "prac_mixed": {"en": "Mixed Topics", "id": "Campuran Semua Topik"},
    "prac_difficulty": {"en": "Difficulty", "id": "Tingkat Kesulitan"},
    "prac_num_q": {"en": "Number of Questions", "id": "Jumlah Soal"},
    "prac_start": {"en": "Start Attempt", "id": "Mulai Kuis"},
    "prac_back_menu": {"en": "Back to Menu", "id": "Kembali ke Menu"},
    "prac_hint": {"en": "Show Hint", "id": "Tampilkan Hint"},
    "prac_prev": {"en": "← Previous", "id": "← Sebelumnya"},
    "prac_next": {"en": "Next →", "id": "Berikutnya →"},
    "prac_finish": {"en": "Finish Attempt", "id": "Selesai & Nilai"},
    "prac_summary": {"en": "Attempt Summary", "id": "Ringkasan Hasil"},
    "prac_score": {"en": "Final Score", "id": "Skor Akhir"},
    "prac_accuracy": {"en": "Accuracy", "id": "Akurasi"},
    "prac_retry": {"en": "Retry Same Setup", "id": "Ulangi Pengaturan Sama"},
    "prac_review": {"en": "Question Review & Explanations", "id": "Review Soal & Pembahasan"},

    
    "gf_title": {"en": "Go further", "id": "Lebih lanjut"},
    "gf_sub": {
        "en": "Extended Calculations & Exports",
        "id": "Perhitungan Lanjutan & Ekspor",
    },
    "gf_copy_latex": {"en": "Copy LaTeX", "id": "Salin LaTeX"},
    "gf_export": {"en": "Export", "id": "Ekspor"},
    "gf_expander": {
        "en": "Explain this calculation step by step",
        "id": "Jelaskan perhitungan ini langkah demi langkah",
    },
    "step_formula": {"en": "Formula", "id": "Rumus"},
    "step_calc": {"en": "Numerical Calculation", "id": "Perhitungan Numerik"},
    "step_result": {"en": "Result", "id": "Hasil"},
    "step_interp": {"en": "Interpretation", "id": "Interpretasi"},
}


def init_lang() -> None:
    
    if "lang" not in st.session_state or st.session_state["lang"] not in ("en", "id"):
        url_lang = st.query_params.get("lang", "en").lower()
        st.session_state["lang"] = url_lang if url_lang in ("en", "id") else "en"


def get_lang() -> str:
    init_lang()
    return st.session_state["lang"]


def set_lang(lang_code: str) -> None:
    code = lang_code if lang_code in ("en", "id") else "en"
    st.session_state["lang"] = code
    st.query_params["lang"] = code


def t(key: str, default: str = "") -> str:
    
    lang = get_lang()
    entry = TRANSLATIONS.get(key)
    if not entry:
        return default or key
    return entry.get(lang, entry.get("en", default or key))

TRANSFORMATION_NOTES = {
    "en": {
        "homogeneous": (
            "2×2 matrices represent linear maps that keep the origin fixed. "
            "Translation shifts the origin, so 3×3 homogeneous coordinates "
            "(tx, ty in the last column) are used to unify translation and composition."
        ),
        "angle_convention": (
            "In standard Cartesian coordinates (Y-up), positive angles rotate "
            "counter-clockwise; in image pixel coordinates (Y-down), visual direction "
            "follows the image axes."
        ),
        "inverse_mapping": (
            "Inverse mapping samples source pixels from the inverse transform so "
            "output images avoid holes; expanding the canvas is only needed if "
            "bounding boxes are explicitly recomputed."
        ),
    },
    "id": {
        "homogeneous": (
            "Matriks 2×2 mewakili transformasi linear dengan titik asal tetap. "
            "Translasi menggeser titik asal, sehingga koordinat homogen 3×3 "
            "(tx, ty di kolom terakhir) dipakai untuk menyatukan translasi dan komposisi."
        ),
        "angle_convention": (
            "Pada koordinat Kartesius standar (sumbu-Y ke atas), sudut positif berputar "
            "berlawanan arah jarum jam; pada koordinat piksel (sumbu-Y ke bawah), "
            "arah visual mengikuti sumbu citra."
        ),
        "inverse_mapping": (
            "Inverse mapping mengambil piksel asal dari transformasi balikan agar "
            "hasil tidak berlubang; pembesaran kanvas hanya berlaku jika batas "
            "bounding box dihitung ulang."
        ),
    },
}


def get_transformation_notes(lang: str = "en") -> dict[str, str]:
    return TRANSFORMATION_NOTES.get("id" if lang == "id" else "en", TRANSFORMATION_NOTES["en"])