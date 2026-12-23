import streamlit as st

GLOSSARY_TERMS = [
    # Vectors
    {
        "category": "Vectors",
        "en": "Vector",
        "id": "Vektor",
        "formula": r"\mathbf{v} = \begin{pmatrix} x \\ y \end{pmatrix}",
        "def_en": "A mathematical object with both magnitude (length) and direction.",
        "def_id": "Objek matematika yang memiliki besar (panjang) sekaligus arah.",
    },
    {
        "category": "Vectors",
        "en": "Vector Addition",
        "id": "Penjumlahan Vektor",
        "formula": r"\mathbf{A} + \mathbf{B} = (a_1+b_1,\; a_2+b_2)",
        "def_en": "Combines two vectors component-by-component (head-to-tail / parallelogram rule).",
        "def_id": "Menggabungkan dua vektor per komponen (aturan ujung-ke-pangkal / jajargenjang).",
    },
    {
        "category": "Vectors",
        "en": "Scalar Multiplication",
        "id": "Perkalian Skalar",
        "formula": r"k\mathbf{A} = (k a_1,\; k a_2)",
        "def_en": "Scales a vector's length by k; reverses its direction if k < 0.",
        "def_id": "Memperbesar/memperkecil panjang vektor sebesar k; membalik arah jika k < 0.",
    },
    {
        "category": "Vectors",
        "en": "Magnitude (Norm)",
        "id": "Magnitudo / Panjang Vektor (Norm)",
        "formula": r"\|\mathbf{A}\| = \sqrt{a_1^2 + a_2^2 + \dots}",
        "def_en": "Euclidean length (distance from the origin) of a vector.",
        "def_id": "Panjang garis lurus (jarak dari titik asal) suatu vektor.",
    },
    {
        "category": "Vectors",
        "en": "Unit Vector",
        "id": "Vektor Satuan",
        "formula": r"\hat{\mathbf{u}} = \frac{\mathbf{A}}{\|\mathbf{A}\|}",
        "def_en": "A vector with magnitude exactly equal to 1, representing pure direction.",
        "def_id": "Vektor dengan panjang tepat 1 yang hanya menunjukkan arah.",
    },
    # Products & Geometry
    {
        "category": "Products & Geometry",
        "en": "Dot Product",
        "id": "Perkalian Titik (Skalar)",
        "formula": r"\mathbf{A} \cdot \mathbf{B} = \sum a_i b_i",
        "def_en": "Scalar product measuring how much two vectors align with each other.",
        "def_id": "Hasil kali skalar yang mengukur seberapa searah dua vektor.",
    },
    {
        "category": "Products & Geometry",
        "en": "Orthogonal",
        "id": "Ortogonal (Tegak Lurus)",
        "formula": r"\mathbf{A} \cdot \mathbf{B} = 0",
        "def_en": "Two vectors meeting at a 90° angle (their dot product is zero).",
        "def_id": "Dua vektor yang saling tegak lurus (membentuk sudut 90°, dot product = 0).",
    },
    {
        "category": "Products & Geometry",
        "en": "Collinear / Parallel",
        "id": "Kolinear / Sejajar",
        "formula": r"\mathbf{A} = k\mathbf{B}",
        "def_en": "Vectors lying along the same line (angle is 0° or 180°).",
        "def_id": "Vektor yang terletak pada satu garis lurus (sudut 0° atau 180°).",
    },
    {
        "category": "Products & Geometry",
        "en": "Cross Product (3D)",
        "id": "Perkalian Silang (3D)",
        "formula": r"\mathbf{A} \times \mathbf{B} \perp \mathbf{A}, \mathbf{B}",
        "def_en": "3D vector perpendicular to both inputs; its norm equals the parallelogram area.",
        "def_id": "Vektor 3D yang tegak lurus terhadap keduanya; panjangnya sama dengan luas jajargenjang.",
    },
    {
        "category": "Products & Geometry",
        "en": "Vector Projection",
        "id": "Proyeksi Vektor",
        "formula": r"\operatorname{proj}_{\mathbf{B}}(\mathbf{A}) = \frac{\mathbf{A}\cdot\mathbf{B}}{\mathbf{B}\cdot\mathbf{B}}\mathbf{B}",
        "def_en": "The orthogonal shadow of vector A onto the line spanned by vector B.",
        "def_id": "Bayangan tegak lurus vektor A pada garis arah vektor B.",
    },
    # Matrices & Transformations
    {
        "category": "Matrices & Transformations",
        "en": "Linear Transformation",
        "id": "Transformasi Linear",
        "formula": r"\mathbf{P}' = M\mathbf{P}",
        "def_en": "A mapping (rotation, scaling, shear, reflection) that preserves straight lines and origin.",
        "def_id": "Pemetaan (rotasi, skala, geser, refleksi) yang menjaga garis lurus dan titik asal.",
    },
    {
        "category": "Matrices & Transformations",
        "en": "Determinant",
        "id": "Determinan",
        "formula": r"\det(M) = ad - bc",
        "def_en": "Area scaling factor of a 2×2 matrix; negative values flip orientation.",
        "def_id": "Faktor pengali luas dari matriks 2×2; nilai negatif membalik orientasi ruang.",
    },
    {
        "category": "Matrices & Transformations",
        "en": "Singular Matrix",
        "id": "Matriks Singular",
        "formula": r"\det(M) = 0",
        "def_en": "A matrix with no inverse that collapses 2D space onto a line or point.",
        "def_id": "Matriks yang tidak memiliki invers dan memampatkan ruang 2D menjadi garis atau titik.",
    },
    {
        "category": "Matrices & Transformations",
        "en": "Shear",
        "id": "Geser (Shear)",
        "formula": r"M = \begin{pmatrix} 1 & k \\ 0 & 1 \end{pmatrix}",
        "def_en": "Slants shapes along one axis while keeping area unchanged (det = 1).",
        "def_id": "Memiringkan bentuk sepanjang satu sumbu tanpa mengubah luas (det = 1).",
    },
    {
        "category": "Matrices & Transformations",
        "en": "Basis Vectors",
        "id": "Vektor Basis",
        "formula": r"\hat{\mathbf{i}} = \begin{pmatrix}1\\0\end{pmatrix},\; \hat{\mathbf{j}} = \begin{pmatrix}0\\1\end{pmatrix}",
        "def_en": "Unit coordinate axes whose transformed columns form the matrix M.",
        "def_id": "Vektor satuan sumbu koordinat; bayangannya menjadi kolom-kolom matriks M.",
    },
]


def render_glossary_content(key_prefix: str = "gloss") -> None:
    """Render searchable bilingual glossary (EN / ID)."""
    c1, c2 = st.columns([2, 1.3])
    with c1:
        query = st.text_input(
            "Search / Cari istilah",
            placeholder="e.g., orthogonal, determinan, dot...",
            key=f"{key_prefix}_search",
        ).strip().lower()
    with c2:
        categories = ["All"] + sorted({t["category"] for t in GLOSSARY_TERMS})
        selected_cat = st.selectbox(
            "Category",
            categories,
            key=f"{key_prefix}_cat",
        )

    filtered = [
        t for t in GLOSSARY_TERMS
        if (selected_cat == "All" or t["category"] == selected_cat)
        and (
            not query
            or query in t["en"].lower()
            or query in t["id"].lower()
            or query in t["def_en"].lower()
            or query in t["def_id"].lower()
        )
    ]

    if not filtered:
        st.info("No matching terms found / Istilah tidak ditemukan.")
        return

    for t in filtered:
        with st.container(border=True):
            st.markdown(f"**{t['en']}** · *{t['id']}*")
            st.caption(t["category"])
            st.latex(t["formula"])
            st.markdown(f"**EN:** {t['def_en']}")
            st.markdown(f"**ID:** {t['def_id']}")


def render_glossary_popover() -> None:
    """Compact popover button accessible from any page."""
    with st.popover("Glossary (ID/EN)", icon=":material/menu_book:", use_container_width=True):
        render_glossary_content(key_prefix="gloss_pop")