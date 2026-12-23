import csv
import io
import re
import numpy as np
import streamlit as st
from utils.pdf_export import generate_explanation_pdf
from utils.data_export import _clean_latex_for_word, render_data_export
from utils.i18n import get_lang, t
from utils.share_link import APP_BASE_URL, build_share_url

def _fmt(val: float, decimals: int = 3) -> str:
    if abs(val) < 1e-10:
        return "0"
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    return f"{val:.{decimals}f}".rstrip("0").rstrip(".")


def _vec_latex(v: np.ndarray) -> str:
    rows = r" \\ ".join([_fmt(x) for x in v])
    return rf"\begin{{pmatrix}} {rows} \end{{pmatrix}}"


def _coord_str(v: np.ndarray) -> str:
    return "(" + ", ".join(_fmt(x) for x in v) + ")"


def explain_vector_addition(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    res = a + b
    norm_a, norm_b, norm_res = float(np.linalg.norm(a)), float(np.linalg.norm(b)), float(np.linalg.norm(res))
    sum_norms = norm_a + norm_b
    n = len(a)
    is_id = get_lang() == "id"

    sym_rows = r" \\ ".join([f"a_{i+1} + b_{i+1}" for i in range(n)])
    formula_latex = rf"\mathbf{{A}} + \mathbf{{B}} = \begin{{pmatrix}} {sym_rows} \end{{pmatrix}}"
    add_rows = r" \\ ".join([f"{_fmt(a[i])} + {_fmt(b[i])}" for i in range(n)])
    calc_latex = (
        rf"\mathbf{{A}} + \mathbf{{B}} = {_vec_latex(a)} + {_vec_latex(b)} "
        rf"= \begin{{pmatrix}} {add_rows} \end{{pmatrix}} = {_vec_latex(res)}"
    )
    result_latex = rf"\mathbf{{A}} + \mathbf{{B}} = {_vec_latex(res)}"

    if norm_a == 0 and norm_b == 0:
        geom = (
            "Kedua vektor adalah vektor nol, sehingga hasilnya tetap di titik asal."
            if is_id
            else "Both vectors are zero vectors, so the result stays at the origin."
        )
    elif norm_a == 0:
        geom = (
            f"Karena **A** adalah vektor nol, hasilnya sama dengan **B** di **{_coord_str(res)}**."
            if is_id
            else f"Since **A** is a zero vector, the result is identical to **B** at **{_coord_str(res)}**."
        )
    elif norm_b == 0:
        geom = (
            f"Karena **B** adalah vektor nol, hasilnya sama dengan **A** di **{_coord_str(res)}**."
            if is_id
            else f"Since **B** is a zero vector, the result is identical to **A** at **{_coord_str(res)}**."
        )
    else:
        cos_theta = np.clip(np.dot(a, b) / (norm_a * norm_b), -1.0, 1.0)
        angle_deg = float(np.degrees(np.arccos(cos_theta)))
        rel = ""
        if abs(angle_deg - 90) < 1e-3:
            rel = " Kedua vektor **saling tegak lurus (ortogonal)**." if is_id else " The two vectors are **perpendicular (orthogonal)**."
        elif angle_deg < 1e-3:
            rel = " Kedua vektor **searah (kolinear)**." if is_id else " The two vectors point in the **same direction (collinear)**."
        elif abs(angle_deg - 180) < 1e-3:
            rel = " Kedua vektor **berlawanan arah**." if is_id else " The two vectors point in **opposite directions**."
        geom = (
            (
                f"Penjumlahan vektor menggabungkan dua perpindahan di ruang {n}D. Meletakkan pangkal **B** di ujung "
                f"**A** (*head-to-tail*) berakhir di **{_coord_str(res)}**, yang merupakan diagonal jajar genjang "
                f"yang dibentuk oleh **A** dan **B**.{rel}"
            )
            if is_id
            else (
                f"Vector addition combines two displacements in {n}D space. Placing the tail of **B** at the head "
                f"of **A** (*head-to-tail*) lands on **{_coord_str(res)}**, which is the diagonal of the "
                f"parallelogram spanned by **A** and **B**.{rel}"
            )
        )

    interpretation = (
        (
            f"{geom} Panjangnya **|A + B| = {norm_res:.4f}**, "
            f"yang tidak pernah melebihi **|A| + |B| = {sum_norms:.4f}** (*ketidaksamaan segitiga*)."
        )
        if is_id
        else (
            f"{geom} Its length is **|A + B| = {norm_res:.4f}**, "
            f"which never exceeds **|A| + |B| = {sum_norms:.4f}** (*triangle inequality*)."
        )
    )
    return {
        "title": "Penjumlahan Vektor: Perhitungan" if is_id else "Vector Addition: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_vector_subtraction(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    res = a - b
    norm_res = float(np.linalg.norm(res))
    n = len(a)
    is_id = get_lang() == "id"

    sym_rows = r" \\ ".join([f"a_{i+1} - b_{i+1}" for i in range(n)])
    formula_latex = rf"\mathbf{{A}} - \mathbf{{B}} = \begin{{pmatrix}} {sym_rows} \end{{pmatrix}}"
    sub_rows = r" \\ ".join([f"{_fmt(a[i])} - ({_fmt(b[i])})" if b[i] < 0 else f"{_fmt(a[i])} - {_fmt(b[i])}" for i in range(n)])
    calc_latex = (
        rf"\mathbf{{A}} - \mathbf{{B}} = {_vec_latex(a)} - {_vec_latex(b)} "
        rf"= \begin{{pmatrix}} {sub_rows} \end{{pmatrix}} = {_vec_latex(res)}"
    )
    result_latex = rf"\mathbf{{A}} - \mathbf{{B}} = {_vec_latex(res)}"

    interpretation = (
        (
            f"Mengurangkan **B** dari **A** menghasilkan vektor perpindahan dari ujung **B** ke ujung **A** "
            f"di ruang {n}D, yaitu **{_coord_str(res)}**. Panjang **|A − B| = {norm_res:.4f}** menyatakan "
            f"jarak Euclidean antara titik ujung **A** dan **B**."
        )
        if is_id
        else (
            f"Subtracting **B** from **A** gives the displacement vector pointing from the tip of **B** to the tip of **A** "
            f"in {n}D space, resulting in **{_coord_str(res)}**. The length **|A − B| = {norm_res:.4f}** represents "
            f"the Euclidean distance between the endpoints of **A** and **B**."
        )
    )
    return {
        "title": "Pengurangan Vektor: Perhitungan" if is_id else "Vector Subtraction: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_scalar_multiplication(a: np.ndarray, scalar: float) -> dict:
    a = np.asarray(a, dtype=float)
    k = float(scalar)
    res = k * a
    norm_a, norm_res = float(np.linalg.norm(a)), float(np.linalg.norm(res))
    n = len(a)
    is_id = get_lang() == "id"

    sym_rows = r" \\ ".join([rf"k \cdot a_{i+1}" for i in range(n)])
    formula_latex = rf"k\mathbf{{A}} = \begin{{pmatrix}} {sym_rows} \end{{pmatrix}}"
    mul_rows = r" \\ ".join([f"({_fmt(k)})({_fmt(a[i])})" for i in range(n)])
    calc_latex = (
        rf"{_fmt(k)} \cdot {_vec_latex(a)} = \begin{{pmatrix}} {mul_rows} \end{{pmatrix}} = {_vec_latex(res)}"
    )
    result_latex = rf"{_fmt(k)}\mathbf{{A}} = {_vec_latex(res)}"

    if abs(k) < 1e-10:
        dir_text = (
            "Karena **k = 0**, vektor runtuh menjadi **vektor nol** di titik asal."
            if is_id
            else "Since **k = 0**, the vector collapses to the **zero vector** at the origin."
        )
    elif k > 0:
        scale_word = ("memperpanjang" if k > 1 else ("memperpendek" if k < 1 else "mempertahankan")) if is_id else ("stretches" if k > 1 else ("shrinks" if k < 1 else "keeps"))
        dir_text = (
            (
                f"Karena **k = {_fmt(k)} > 0**, arahnya **tetap sama** dengan **A** dan operasi ini "
                f"**{scale_word}** panjangnya sebesar **{abs(k):.3f}×**."
            )
            if is_id
            else (
                f"Since **k = {_fmt(k)} > 0**, the direction stays the **same** as **A** and the operation "
                f"**{scale_word}** its length by **{abs(k):.3f}×**."
            )
        )
    else:
        scale_word = ("memperpanjang" if abs(k) > 1 else ("memperpendek" if abs(k) < 1 else "mempertahankan")) if is_id else ("stretches" if abs(k) > 1 else ("shrinks" if abs(k) < 1 else "keeps"))
        dir_text = (
            (
                f"Karena **k = {_fmt(k)} < 0**, vektor **berbalik arah** (putar 180°) dan "
                f"**{scale_word}** panjangnya sebesar **{abs(k):.3f}×**."
            )
            if is_id
            else (
                f"Since **k = {_fmt(k)} < 0**, the vector **reverses direction** (180° flip) and "
                f"**{scale_word}** its length by **{abs(k):.3f}×**."
            )
        )

    interpretation = (
        (
            f"Perkalian skalar menskalakan setiap komponen **A** dengan **{_fmt(k)}**, memetakannya ke "
            f"**{_coord_str(res)}** di ruang {n}D. {dir_text} "
            f"Magnitudo berubah dari **|A| = {norm_a:.4f}** menjadi **|kA| = {norm_res:.4f}**."
        )
        if is_id
        else (
            f"Scalar multiplication scales every component of **A** by **{_fmt(k)}**, mapping it to "
            f"**{_coord_str(res)}** in {n}D space. {dir_text} "
            f"Magnitude changes from **|A| = {norm_a:.4f}** to **|kA| = {norm_res:.4f}**."
        )
    )
    return {
        "title": "Perkalian Skalar: Perhitungan" if is_id else "Scalar Multiplication: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_dot_product(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    dot_val = float(np.dot(a, b))
    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    n = len(a)
    is_id = get_lang() == "id"

    sym_terms = " + ".join([f"a_{i+1}b_{i+1}" for i in range(n)])
    formula_latex = rf"\mathbf{{A}} \cdot \mathbf{{B}} = {sym_terms}"
    num_terms = " + ".join([f"({_fmt(a[i])})({_fmt(b[i])})" for i in range(n)])
    prod_terms = " + ".join([_fmt(a[i] * b[i]) for i in range(n)])
    calc_latex = rf"\mathbf{{A}} \cdot \mathbf{{B}} = {num_terms} = {prod_terms} = {_fmt(dot_val)}"
    result_latex = rf"\mathbf{{A}} \cdot \mathbf{{B}} = {_fmt(dot_val)}"

    if norm_a == 0 or norm_b == 0:
        interpretation = (
            "Salah satu vektor adalah vektor nol, sehingga dot product bernilai **0** dan sudutnya tidak terdefinisi."
            if is_id
            else "One of the vectors is a zero vector, so the dot product is **0** and the angle between them is undefined."
        )
    else:
        cos_theta = float(np.clip(dot_val / (norm_a * norm_b), -1.0, 1.0))
        angle_deg = float(np.degrees(np.arccos(cos_theta)))
        if abs(dot_val) < 1e-9:
            meaning = "kedua vektor **saling tegak lurus (ortogonal)**" if is_id else "the two vectors are **perpendicular (orthogonal)**"
        elif dot_val > 0:
            meaning = "sudut di antaranya **lancip** (cenderung searah)" if is_id else "the angle between them is **acute** (pointing in a similar direction)"
        else:
            meaning = "sudut di antaranya **tumpul** (cenderung berlawanan arah)" if is_id else "the angle between them is **obtuse** (pointing in opposite directions)"
        interpretation = (
            (
                f"Di ruang {n}D, dot product **{_fmt(dot_val)}** menunjukkan bahwa {meaning}, "
                f"dengan sudut **θ ≈ {angle_deg:.2f}°** (|A| = {norm_a:.3f}, |B| = {norm_b:.3f})."
            )
            if is_id
            else (
                f"In {n}D space, a dot product of **{_fmt(dot_val)}** indicates that {meaning}, "
                f"with an angle of **θ ≈ {angle_deg:.2f}°** (|A| = {norm_a:.3f}, |B| = {norm_b:.3f})."
            )
        )
    return {
        "title": "Perkalian Titik (Dot Product): Perhitungan" if is_id else "Dot Product: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_cross_product_3d(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    res = np.cross(a, b)
    area = float(np.linalg.norm(res))
    is_id = get_lang() == "id"

    formula_latex = (
        r"\mathbf{A} \times \mathbf{B} = \begin{pmatrix} "
        r"a_2 b_3 - a_3 b_2 \\ a_3 b_1 - a_1 b_3 \\ a_1 b_2 - a_2 b_1 "
        r"\end{pmatrix}"
    )
    calc_latex = (
        rf"\mathbf{{A}} \times \mathbf{{B}} = \begin{{pmatrix}} "
        rf"({_fmt(a[1])})({_fmt(b[2])}) - ({_fmt(a[2])})({_fmt(b[1])}) \\ "
        rf"({_fmt(a[2])})({_fmt(b[0])}) - ({_fmt(a[0])})({_fmt(b[2])}) \\ "
        rf"({_fmt(a[0])})({_fmt(b[1])}) - ({_fmt(a[1])})({_fmt(b[0])}) "
        rf"\end{{pmatrix}} = {_vec_latex(res)}"
    )
    result_latex = rf"\mathbf{{A}} \times \mathbf{{B}} = {_vec_latex(res)}"

    if area < 1e-9:
        interpretation = (
            "Cross product menghasilkan **vektor nol**, artinya **A** dan **B** **sejajar (kolinear)** "
            "(atau salah satunya nol), sehingga luas jajar genjangnya **0**."
            if is_id
            else (
                "The cross product is the **zero vector**, meaning **A** and **B** are **parallel (collinear)** "
                "(or at least one is a zero vector), so the parallelogram spanned by them has **area = 0**."
            )
        )
    else:
        interpretation = (
            (
                f"Vektor hasil **{_coord_str(res)}** **tegak lurus (ortogonal)** terhadap **A** dan **B** "
                f"(mengikuti *aturan tangan kanan*). Magnitudo **|A × B| = {area:.4f}** sama dengan **luas jajar "
                f"genjang** yang dibentuk **A** dan **B** di ruang 3D."
            )
            if is_id
            else (
                f"The resulting vector **{_coord_str(res)}** is **perpendicular (orthogonal)** to both **A** and **B** "
                f"(following the *right-hand rule*). Its magnitude **|A × B| = {area:.4f}** equals the **area of the "
                f"parallelogram** spanned by **A** and **B** in 3D space."
            )
        )
    return {
        "title": "Perkalian Silang (3D): Perhitungan" if is_id else "Cross Product (3D): Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_vector_magnitude(a: np.ndarray) -> dict:
    a = np.asarray(a, dtype=float)
    sq_sum = float(np.sum(a ** 2))
    mag = float(np.sqrt(sq_sum))
    n = len(a)
    is_id = get_lang() == "id"

    sym_terms = " + ".join([f"a_{i+1}^2" for i in range(n)])
    formula_latex = rf"\|\mathbf{{A}}\| = \sqrt{{{sym_terms}}}"
    num_terms = " + ".join([f"({_fmt(x)})^2" for x in a])
    sq_terms = " + ".join([_fmt(x ** 2) for x in a])
    calc_latex = rf"\|\mathbf{{A}}\| = \sqrt{{{num_terms}}} = \sqrt{{{sq_terms}}} = \sqrt{{{_fmt(sq_sum)}}} \approx {mag:.4f}"
    result_latex = rf"\|\mathbf{{A}}\| = {mag:.4f}"

    if mag < 1e-10:
        interpretation = (
            "Vektor memiliki panjang nol karena semua komponennya 0 (**vektor nol**)."
            if is_id
            else "The vector has zero length because all its components are 0 (**zero vector**)."
        )
    elif abs(mag - 1.0) < 1e-6:
        interpretation = (
            f"Magnitudo **‖A‖ = {mag:.4f}** berarti **A** sudah berupa **vektor satuan** (panjang 1) di ruang {n}D."
            if is_id
            else f"The magnitude **‖A‖ = {mag:.4f}** means **A** is already a **unit vector** (length 1) in {n}D space."
        )
    else:
        unit_vec = a / mag
        interpretation = (
            (
                f"Magnitudo **‖A‖ = {mag:.4f}** menyatakan jarak lurus (Euclidean) dari titik asal "
                f"ke **{_coord_str(a)}** di ruang {n}D. Membagi **A** dengan magnitudonya menghasilkan vektor satuan: "
                f"**û ≈ {_coord_str(unit_vec)}**."
            )
            if is_id
            else (
                f"The magnitude **‖A‖ = {mag:.4f}** represents the straight-line (Euclidean) distance from the origin "
                f"to **{_coord_str(a)}** in {n}D space. Dividing **A** by its magnitude gives its unit vector: "
                f"**û ≈ {_coord_str(unit_vec)}**."
            )
        )
    return {
        "title": "Magnitudo Vektor: Perhitungan" if is_id else "Vector Magnitude: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_angle_between_vectors(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    dot_val = float(np.dot(a, b))
    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    n = len(a)
    is_id = get_lang() == "id"

    formula_latex = r"\theta = \arccos\!\left(\frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|\,\|\mathbf{B}\|}\right)"

    if norm_a == 0 or norm_b == 0:
        calc_latex = r"\text{Undefined (division by zero since } \|\mathbf{A}\|=0 \text{ or } \|\mathbf{B}\|=0\text{)}"
        result_latex = r"\theta = \text{Undefined}"
        interpretation = (
            "Tidak dapat menghitung sudut dengan vektor nol karena vektor nol tidak memiliki arah."
            if is_id
            else "Cannot compute an angle with a zero vector because a zero vector has no defined direction."
        )
    else:
        cos_theta = float(np.clip(dot_val / (norm_a * norm_b), -1.0, 1.0))
        angle_rad = float(np.arccos(cos_theta))
        angle_deg = float(np.degrees(angle_rad))
        calc_latex = (
            rf"\theta = \arccos\!\left(\frac{{{_fmt(dot_val)}}}{{{norm_a:.3f} \cdot {norm_b:.3f}}}\right) "
            rf"= \arccos({cos_theta:.4f}) \approx {angle_deg:.2f}^\circ"
        )
        result_latex = rf"\theta \approx {angle_deg:.2f}^\circ \; ({angle_rad:.4f}\text{{ rad}})"

        if abs(angle_deg - 90) < 1e-3:
            cls = "**sudut siku-siku (ortogonal)**" if is_id else "**right angle (orthogonal)**"
        elif angle_deg < 1e-3:
            cls = "**searah (0°, kolinear)**" if is_id else "**same direction (0°, collinear)**"
        elif abs(angle_deg - 180) < 1e-3:
            cls = "**berlawanan arah (180°, anti-paralel)**" if is_id else "**opposite directions (180°, anti-parallel)**"
        elif angle_deg < 90:
            cls = "**sudut lancip** (vektor cenderung mengarah ke sisi yang sama)" if is_id else "**acute angle** (vectors generally point together)"
        else:
            cls = "**sudut tumpul** (vektor cenderung saling menjauh)" if is_id else "**obtuse angle** (vectors generally point apart)"
        interpretation = (
            (
                f"Sudut antara **A** dan **B** di ruang {n}D adalah **θ ≈ {angle_deg:.2f}°**, "
                f"sehingga membentuk {cls}."
            )
            if is_id
            else (
                f"The angle between **A** and **B** in {n}D space is **θ ≈ {angle_deg:.2f}°**, "
                f"meaning they form a {cls}."
            )
        )
    return {
        "title": "Sudut Antara Dua Vektor: Perhitungan" if is_id else "Angle Between Two Vectors: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_vector_projection(a: np.ndarray, b: np.ndarray) -> dict:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    dot_ab = float(np.dot(a, b))
    dot_bb = float(np.dot(b, b))
    n = len(a)
    is_id = get_lang() == "id"

    formula_latex = r"\operatorname{proj}_{\mathbf{B}}(\mathbf{A}) = \frac{\mathbf{A} \cdot \mathbf{B}}{\mathbf{B} \cdot \mathbf{B}}\,\mathbf{B}"

    if dot_bb == 0:
        calc_latex = r"\text{Undefined (cannot project onto } \mathbf{B} = \mathbf{0}\text{)}"
        result_latex = r"\operatorname{proj}_{\mathbf{B}}(\mathbf{A}) = \text{Undefined}"
        interpretation = (
            "Proyeksi ke **B** tidak terdefinisi karena **B** adalah vektor nol."
            if is_id
            else "Projection onto **B** is undefined because **B** is a zero vector and has no line/direction to project onto."
        )
    else:
        scale = dot_ab / dot_bb
        proj = scale * b
        norm_proj = float(np.linalg.norm(proj))
        calc_latex = (
            rf"\operatorname{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = \frac{{{_fmt(dot_ab)}}}{{{_fmt(dot_bb)}}}\,{_vec_latex(b)} "
            rf"= {_fmt(scale)}\,{_vec_latex(b)} = {_vec_latex(proj)}"
        )
        result_latex = rf"\operatorname{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = {_vec_latex(proj)}"

        if abs(dot_ab) < 1e-9:
            meaning = "Karena **A · B = 0**, **A** tegak lurus terhadap **B**, sehingga bayangannya runtuh ke titik asal." if is_id else "Since **A · B = 0**, **A** is perpendicular to **B**, so its shadow collapses to the origin."
        elif scale > 0:
            meaning = f"Proyeksinya **searah** dengan **B** dengan faktor skalar **{_fmt(scale)}**." if is_id else f"The projection points in the **same direction** as **B** with scalar factor **{_fmt(scale)}**."
        else:
            meaning = f"Proyeksinya **berlawanan arah** dengan **B** dengan faktor skalar **{_fmt(scale)}**." if is_id else f"The projection points in the **opposite direction** to **B** with scalar factor **{_fmt(scale)}**."
        interpretation = (
            (
                f"Proyeksi adalah 'bayangan' ortogonal dari **A** ke garis yang dibentuk **B** di ruang {n}D, "
                f"berada di **{_coord_str(proj)}** dengan panjang **{norm_proj:.4f}**. {meaning}"
            )
            if is_id
            else (
                f"The projection is the orthogonal 'shadow' of **A** onto the line spanned by **B** in {n}D space, "
                f"landing at **{_coord_str(proj)}** with length **{norm_proj:.4f}**. {meaning}"
            )
        )
    return {
        "title": "Proyeksi Vektor: Perhitungan" if is_id else "Vector Projection: Calculation",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }


def explain_transformation_2d(matrix: np.ndarray) -> dict:
    M = np.asarray(matrix, dtype=float)
    a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    det = float(a * d - b * c)
    is_id = get_lang() == "id"

    formula_latex = r"\det(M) = \det \begin{pmatrix} a & b \\ c & d \end{pmatrix} = ad - bc"
    calc_latex = (
        rf"\det(M) = ({_fmt(a)})({_fmt(d)}) - ({_fmt(b)})({_fmt(c)}) "
        rf"= {_fmt(a*d)} - {_fmt(b*c)} = {_fmt(det)}"
    )
    result_latex = rf"\det(M) = {_fmt(det)}"

    if abs(det) < 1e-9:
        effect = (
            "Matriks ini **singular** (`det = 0`). Seluruh ruang 2D runtuh menjadi satu garis (atau titik), sehingga **tidak memiliki invers**."
            if is_id
            else (
                "This matrix is **singular** (`det = 0`). The entire 2D space collapses "
                "onto a single line (or point), so the transformation has **no inverse**."
            )
        )
    elif det < 0:
        effect = (
            f"Determinan bernilai negatif (**{_fmt(det)}**), artinya orientasi ruang **terbalik** (mencakup **refleksi**) dan luas diskalakan **{abs(det):.3f}×**."
            if is_id
            else (
                f"The determinant is negative (**{_fmt(det)}**), meaning space orientation is **flipped** "
                f"(includes a **reflection**) and areas are scaled by **{abs(det):.3f}×**."
            )
        )
    elif abs(det - 1.0) < 1e-9:
        effect = (
            "Determinan sama dengan **1**, sehingga luas dan orientasi **tetap terjaga** (seperti rotasi, shear, atau kombinasinya)."
            if is_id
            else (
                "The determinant equals **1**, so both area and orientation are **preserved** "
                "(such as a rotation, shear, or a combination of both)."
            )
        )
    else:
        scale_word = ("diperbesar" if abs(det) > 1 else "diperkecil") if is_id else ("enlarged" if abs(det) > 1 else "shrunk")
        effect = (
            f"Orientasi ruang terjaga, dan luas daerah 2D mana pun **{scale_word}** dengan faktor **{abs(det):.3f}×**."
            if is_id
            else (
                f"Space orientation is preserved, and the area of any 2D region is **{scale_word}** "
                f"by a factor of **{abs(det):.3f}×**."
            )
        )

    interpretation = (
        (
            f"Vektor basis **î = (1, 0)** dipetakan ke **({_fmt(a)}, {_fmt(c)})** dan "
            f"**ĵ = (0, 1)** dipetakan ke **({_fmt(b)}, {_fmt(d)})**. {effect}"
        )
        if is_id
        else (
            f"The basis vector **î = (1, 0)** maps to **({_fmt(a)}, {_fmt(c)})** and "
            f"**ĵ = (0, 1)** maps to **({_fmt(b)}, {_fmt(d)})**. {effect}"
        )
    )
    return {
        "title": "Transformasi Linear 2D: Analisis" if is_id else "2D Linear Transformation: Analysis",
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
        "determinant": det,
    }

def _inject_step_card_css() -> None:
    st.markdown(
        """
        <style>
        .la-step-head {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }
        .la-badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.9rem;
            flex-shrink: 0;
        }
        .la-badge-blue { background: #3B82F6; color: #FFFFFF; }
        .la-badge-teal { background: #0D9488; color: #FFFFFF; }
        .la-badge-result { background: #0F766E; color: #FFFFFF; }
        .la-badge-amber { background: #FEF3C7; color: #D97706; border: 1px solid #FDE68A; }
        .la-step-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .la-sub-pill {
            display: inline-block;
            background: #F1F5F9;
            color: #475569;
            font-size: 0.78rem;
            padding: 3px 10px;
            border-radius: 999px;
            margin-top: 4px;
            margin-bottom: 12px;
        }
        .la-result-note {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            color: #0F766E;
            background: #F0FDFA;
            border: 1px solid #CCFBF1;
            border-radius: 8px;
            padding: 5px 10px;
            font-size: 0.82rem;
            font-weight: 600;
            margin-top: 8px;
        }
        /* Keep wide LaTeX scrollable inside its own card on mobile */
        [data-testid="stVerticalBlockBorderWrapper"] .katex-display {
            max-width: 100%;
            overflow-x: auto;
            overflow-y: hidden;
            padding: 4px 0;
        }
        .gf-header-wrap {
            display: flex;
            align-items: center;
            min-height: 38px;
            padding: 4px 0;
            overflow: visible;
            white-space: nowrap;
        }
        .gf-title {
            font-size: 1.05rem;
            font-weight: 600;
            color: #0F172A;
            line-height: 1.3;
        }
        .gf-sub {
            font-size: 0.82rem;
            color: #64748B;
            margin-left: 8px;
            line-height: 1.3;
        }

        /* Cegah scroll/clipping pada kolom header Go further */
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            overflow: visible !important;
        }

        /* Dropdown tipe file (selectbox) */
        div[data-testid="stSelectbox"] > div > div {
            border-radius: 8px !important;
            border-color: #CBD5E1 !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            font-size: 0.84rem !important;
            font-weight: 500 !important;
            transition: background-color 0.16s ease, border-color 0.16s ease, transform 0.16s ease !important;
        }
        div[data-testid="stSelectbox"] > div > div:hover {
            background-color: #F1F5F9 !important;
            border-color: #0B57D0 !important;
        }

        /* Tombol Export (primary) & Copy LaTeX (popover) */
        div[data-testid="stDownloadButton"] > button,
        div[data-testid="stPopover"] > button {
            border-radius: 8px !important;
            padding: 0.38rem 0.85rem !important;
            font-size: 0.84rem !important;
            line-height: 1.25 !important;
            white-space: nowrap !important;
            transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.16s ease !important;
        }
        div[data-testid="stPopover"] > button {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            font-weight: 500 !important;
        }
        div[data-testid="stPopover"] > button:hover {
            background-color: #F1F5F9 !important;
            border-color: #94A3B8 !important;
            transform: translateY(-1px);
        }
        div[data-testid="stDownloadButton"] > button[kind="primary"],
        div[data-testid="stDownloadButton"] > button[data-testid="baseButton-primary"] {
            background-color: #0B57D0 !important;
            color: #FFFFFF !important;
            border: 1px solid #0B57D0 !important;
            font-weight: 600 !important;
        }
        div[data-testid="stDownloadButton"] > button[kind="primary"] *,
        div[data-testid="stDownloadButton"] > button[data-testid="baseButton-primary"] * {
            color: #FFFFFF !important;
        }
        div[data-testid="stDownloadButton"] > button[kind="primary"]:hover,
        div[data-testid="stDownloadButton"] > button[data-testid="baseButton-primary"]:hover {
            background-color: #0945A5 !important;
            border-color: #0945A5 !important;
            color: #FFFFFF !important;
            transform: translateY(-1px);
        }

        /* Rapikan menu popover agar tidak ada double-chevron & hover jelas */
        [data-testid="stPopoverBody"] {
            border-radius: 10px !important;
            border: 1px solid #E2E8F0 !important;
            padding: 8px !important;
            background-color: #FFFFFF !important;
        }
        [data-testid="stPopoverBody"] code {
            font-size: 0.78rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _mini_diagram_svg(title: str) -> str:
    t = title.lower()
    if "addition" in t:
        return """
        <svg viewBox="0 0 140 95" width="100%" style="max-width:140px;" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arrB" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
              <path d="M0,0 L6,3 L0,6 Z" fill="#0B57D0"/>
            </marker>
            <marker id="arrG" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
              <path d="M0,0 L6,3 L0,6 Z" fill="#0F766E"/>
            </marker>
            <marker id="arrR" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
              <path d="M0,0 L6,3 L0,6 Z" fill="#DC2626"/>
            </marker>
          </defs>
          <!-- Parallelogram dashed lines -->
          <line x1="48" y1="28" x2="122" y2="18" stroke="#94A3B8" stroke-width="1.4" stroke-dasharray="4,3"/>
          <line x1="92" y1="70" x2="122" y2="18" stroke="#94A3B8" stroke-width="1.4" stroke-dasharray="4,3"/>
          <!-- Vector A -->
          <line x1="18" y1="80" x2="48" y2="28" stroke="#0B57D0" stroke-width="2.5" marker-end="url(#arrB)"/>
          <text x="16" y="48" font-size="11" font-weight="700" fill="#0B57D0">A</text>
          <!-- Vector B -->
          <line x1="18" y1="80" x2="92" y2="70" stroke="#0F766E" stroke-width="2.5" marker-end="url(#arrG)"/>
          <text x="54" y="88" font-size="11" font-weight="700" fill="#0F766E">B</text>
          <!-- Sum A + B -->
          <line x1="18" y1="80" x2="122" y2="18" stroke="#DC2626" stroke-width="2.6" marker-end="url(#arrR)"/>
          <text x="58" y="44" font-size="11" font-weight="700" fill="#DC2626" transform="rotate(-30 58 44)">A + B</text>
        </svg>
        """
    return """
    <svg viewBox="0 0 110 85" width="100%" style="max-width:110px;" xmlns="http://www.w3.org/2000/svg">
      <rect x="8" y="8" width="94" height="69" rx="12" fill="#F0F9FF" stroke="#BAE6FD" stroke-width="1.5"/>
      <line x1="25" y1="60" x2="82" y2="60" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="25" y1="60" x2="25" y2="22" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="25" y1="60" x2="72" y2="30" stroke="#0B57D0" stroke-width="2.6"/>
      <circle cx="72" cy="30" r="3.5" fill="#DC2626"/>
    </svg>
    """

def _latex_to_readable_text(tex: str) -> str:
    if not tex:
        return ""
    s = tex
    s = re.sub(r"\\begin\{(?:p|b)?matrix\}", "[", s)
    s = re.sub(r"\\end\{(?:p|b)?matrix\}", "]", s)
    s = s.replace(r"\\", "; ")
    s = s.replace("&", ", ")
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\operatorname\{([^}]*)\}", r"\1", s)
    s = s.replace(r"\cdot", "·").replace(r"\times", "×").replace(r"\approx", "≈")
    s = s.replace(r"\det", "det").replace(r"\sqrt", "√").replace(r"\arccos", "arccos")
    s = s.replace(r"\left", "").replace(r"\right", "").replace(r"\!", "")
    s = s.replace(r"\,", " ").replace(r"\;", " ").replace(r"\quad", " ")
    s = s.replace(r"^\circ", "°").replace(r"\|", "‖")
    s = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1) / (\2)", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _strip_markdown(text: str) -> str:
    return text.replace("**", "").replace("*", "").replace("`", "").strip()


def _build_structured_csv(
    title: str,
    inputs: dict,
    formula_latex: str,
    calc_latex: str,
    result_latex: str,
    interpretation: str,
    is_id: bool,
) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=";")

    if is_id:
        writer.writerow(["Bagian", "Keterangan", "Nilai"])
        writer.writerow(["Judul", "Operasi Perhitungan", title])
        for k, v in (inputs or {}).items():
            writer.writerow(["Input", str(k), str(v)])
        writer.writerow(["Rumus", "Formulasi Matematika", _latex_to_readable_text(formula_latex)])
        writer.writerow(["Perhitungan", "Langkah Substitusi", _latex_to_readable_text(calc_latex)])
        writer.writerow(["Hasil Akhir", "Nilai Akhir", _latex_to_readable_text(result_latex)])
        writer.writerow(["Interpretasi", "Analisis", _strip_markdown(interpretation)])
    else:
        writer.writerow(["Section", "Label", "Value"])
        writer.writerow(["Title", "Calculation Operation", title])
        for k, v in (inputs or {}).items():
            writer.writerow(["Input", str(k), str(v)])
        writer.writerow(["Formula", "Mathematical Form", _latex_to_readable_text(formula_latex)])
        writer.writerow(["Calculation", "Step-by-Step Substitution", _latex_to_readable_text(calc_latex)])
        writer.writerow(["Final Result", "Output Value", _latex_to_readable_text(result_latex)])
        writer.writerow(["Interpretation", "Analysis", _strip_markdown(interpretation)])

    return buf.getvalue().encode("utf-8-sig")

def render_step_by_step(
    data: dict,
    expanded: bool = False,
    fig=None,
    inputs: dict = None,
    key_prefix: str = "default",
    share_params: dict = None,
    share_base_url: str = APP_BASE_URL,
) -> None:
    import hashlib
    import json

    _inject_step_card_css()
    is_id = get_lang() == "id"

    title = data.get("title", "Calculation Explanation")
    formula_latex = data.get("formula_latex", "")
    calc_latex = data.get("calc_latex", "")
    result_latex = data.get("result_latex", "")
    interpretation = data.get("interpretation", "")
    file_slug = title.lower().replace(" ", "_").replace(":", "")

    payload_obj = {
        "title": title,
        "inputs": inputs or {},
        "formula_latex": formula_latex,
        "calc_latex": calc_latex,
        "result_latex": result_latex,
        "interpretation": interpretation,
    }
    json_payload = json.dumps(payload_obj, indent=2, ensure_ascii=False)
    key_hash = hashlib.md5(json_payload.encode("utf-8")).hexdigest()[:8]

    def _to_word_latex(tex: str) -> str:
        cleaned = _clean_latex_for_word(tex)
        if r"\begin{pmatrix}" in tex and r"\\" not in cleaned:
            return tex
        return cleaned

    formula_word = _to_word_latex(formula_latex)
    calc_word = _to_word_latex(calc_latex)
    result_word = _to_word_latex(result_latex)

    latex_bundle = (
        f"% {title}\n"
        f"\\begin{{aligned}}\n"
        f"\\text{{Formula:}} &\\quad {formula_word} \\\\\n"
        f"\\text{{Calculation:}} &\\quad {calc_word} \\\\\n"
        f"\\text{{Result:}} &\\quad {result_word}\n"
        f"\\end{{aligned}}"
    )
    csv_payload = _build_structured_csv(
        title=title,
        inputs=inputs or {},
        formula_latex=formula_latex,
        calc_latex=calc_latex,
        result_latex=result_latex,
        interpretation=interpretation,
        is_id=is_id,
    )

    pdf_bytes = generate_explanation_pdf(data, fig=fig, inputs=inputs)

    json_bytes = json_payload.encode("utf-8")
    csv_bytes = csv_payload if isinstance(csv_payload, bytes) else csv_payload.encode("utf-8-sig")

    export_map = {
        "PDF": (pdf_bytes, f"{file_slug}.pdf", "application/pdf"),
        "JSON": (json_bytes, f"{file_slug}.json", "application/json"),
        "CSV": (csv_bytes, f"{file_slug}.csv", "text/csv"),
    }

    with st.container(border=True):
        if share_params is not None:
            col_title, col_share, col_copy, col_fmt, col_export = st.columns(
                [3.9, 1.25, 1.5, 1.2, 1.45],
                vertical_alignment="center",
            )
        else:
            col_title, col_copy, col_fmt, col_export = st.columns(
                [4.7, 1.55, 1.35, 1.65],
                vertical_alignment="center",
            )
            col_share = None

        with col_title:
            st.markdown(
                '<div class="gf-header-wrap">'
                f'<span class="gf-title">{t("gf_title")}</span>'
                f'<span class="gf-sub">{t("gf_sub")}</span>'
                "</div>",
                unsafe_allow_html=True,
            )

        if col_share is not None:
            share_label = "Bagikan" if is_id else "Share"
            share_caption = (
                "Klik ikon salin di pojok kanan atas untuk membagikan tautan dengan input yang sama:"
                if is_id
                else "Click the copy icon at the top-right corner to share this link with the same inputs:"
            )
            share_btn_text = "Perbarui URL browser" if is_id else "Update browser URL"
            share_success = "URL browser berhasil diperbarui!" if is_id else "Browser URL updated!"
            full_share_params = {"lang": "id" if is_id else "en", **share_params}
            share_url = build_share_url(full_share_params, base_url=share_base_url)

            with col_share:
                with st.popover(share_label, icon=":material/share:", use_container_width=True):
                    st.caption(share_caption)
                    st.code(share_url, language=None, wrap_lines=True)
                    if st.button(
                        share_btn_text,
                        key=f"btn_share_{key_prefix}_{key_hash}",
                        use_container_width=True,
                    ):
                        for k, v in full_share_params.items():
                            if isinstance(v, float):
                                st.query_params[k] = str(round(v, 4))
                            elif v is not None:
                                st.query_params[k] = str(v)
                        st.success(share_success)
        with col_copy:
            with st.popover(t("gf_copy_latex"), use_container_width=True):
                st.markdown("**Untuk MS Word**" if is_id else "**For MS Word**")
                st.caption(
                    "Tekan Alt + = di Word, pilih mode LaTeX, tempel satu baris, lalu tekan Enter."
                    if is_id
                    else "Press Alt + = in Word, select LaTeX mode, paste one line, then press Enter."
                )
                if formula_word:
                    st.markdown(f"**{t('step_formula')}**")
                    st.code(formula_word, language="latex", wrap_lines=True)
                if calc_word:
                    st.markdown("**Perhitungan**" if is_id else "**Calculation**")
                    st.code(calc_word, language="latex", wrap_lines=True)
                if result_word:
                    st.markdown(f"**{t('step_result')}**")
                    st.code(result_word, language="latex", wrap_lines=True)

                with st.expander("Untuk Overleaf (aligned)" if is_id else "For Overleaf (aligned)"):
                    st.code(latex_bundle, language="latex", wrap_lines=True)
        widget_scope = f"{key_prefix}_{file_slug}_{key_hash}"

        with col_fmt:
            selected_fmt = st.selectbox(
                "Export format",
                ["PDF", "JSON", "CSV"],
                label_visibility="collapsed",
                key=f"export_fmt_{widget_scope}",
            )

        with col_export:
            data_bytes, out_name, out_mime = export_map[selected_fmt]
            st.download_button(
                t("gf_export"),
                data=data_bytes,
                file_name=out_name,
                mime=out_mime,
                icon=":material/download:",
                type="primary",
                use_container_width=True,
                key=f"dl_export_{widget_scope}_{selected_fmt}",
            )

        with st.expander(t("gf_expander"), expanded=expanded):
            st.markdown(
                f'<div class="la-sub-pill">{title}</div>',
                unsafe_allow_html=True,
            )

            row1_l, row1_r = st.columns(2, gap="medium")
            with row1_l:
                with st.container(border=True):
                    st.markdown(
                        '<div class="la-step-head">'
                        '<span class="la-badge la-badge-blue">1</span>'
                        f'<p class="la-step-title">{t("step_formula")}</p>'
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    st.latex(formula_latex)
                    st.caption("Bentuk simbolik" if is_id else "Symbolic form")
            with row1_r:
                with st.container(border=True):
                    st.markdown(
                        '<div class="la-step-head">'
                        '<span class="la-badge la-badge-teal">2</span>'
                        f'<p class="la-step-title">{t("step_calc")}</p>'
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    st.latex(calc_latex)
                    st.caption("Substitusi langkah demi langkah" if is_id else "Step-by-step substitution")

            row2_l, row2_r = st.columns(2, gap="medium")
            with row2_l:
                with st.container(border=True):
                    st.markdown(
                        '<div class="la-step-head">'
                        '<span class="la-badge la-badge-result">3</span>'
                        f'<p class="la-step-title">{t("step_result")}</p>'
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    st.latex(result_latex)
                    note_txt = "✓ Hasil akhir perhitungan" if is_id else "✓ Final computed result"
                    st.markdown(
                        f'<div class="la-result-note">{note_txt}</div>',
                        unsafe_allow_html=True,
                    )
            with row2_r:
                with st.container(border=True):
                    st.markdown(
                        '<div class="la-step-head">'
                        '<span class="la-badge la-badge-amber">💡</span>'
                        f'<p class="la-step-title">{t("step_interp")}</p>'
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    txt_col, svg_col = st.columns([1.75, 1], gap="small")
                    with txt_col:
                        st.write(interpretation)
                    with svg_col:
                        st.markdown(
                            _mini_diagram_svg(title),
                            unsafe_allow_html=True,
                        )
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
    return TRANSFORMATION_NOTES.get(
        "id" if lang == "id" else "en", TRANSFORMATION_NOTES["en"]
    )