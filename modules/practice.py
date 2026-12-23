import random
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from utils.i18n import get_lang

TOPICS = [
    "Vector Addition",
    "Vector Subtraction",
    "Scalar Multiplication",
    "Dot Product",
    "Vector Magnitude",
    "Angle Between Two Vectors",
    "Vector Projection",
    "Cross Product (3D)",
    "2D Transformation Matrix",
    "Matrix Determinant (2×2)",
]

TOPIC_LABELS_ID = {
    "Mixed Topics": "Campuran Semua Topik",
    "Vector Addition": "Penjumlahan Vektor",
    "Vector Subtraction": "Pengurangan Vektor",
    "Scalar Multiplication": "Perkalian Skalar",
    "Dot Product": "Perkalian Titik (Dot Product)",
    "Vector Magnitude": "Magnitudo Vektor",
    "Angle Between Two Vectors": "Sudut Antara Dua Vektor",
    "Vector Projection": "Proyeksi Vektor",
    "Cross Product (3D)": "Perkalian Silang (3D)",
    "2D Transformation Matrix": "Matriks Transformasi 2D",
    "Matrix Determinant (2×2)": "Determinan Matriks (2×2)",
}

DIFF_LABELS_ID = {
    "Easy": "Mudah",
    "Medium": "Sedang",
    "Hard": "Sulit",
}

TRANSFORM_LABELS_ID = {
    "Scaling (sx = 2, sy = 3)": "Skala (sx = 2, sy = 3)",
    "Reflection across X-axis": "Refleksi terhadap sumbu-X",
    "Reflection across Y-axis": "Refleksi terhadap sumbu-Y",
    "Reflection through Origin": "Refleksi terhadap Titik Asal",
    "Rotation 90° CCW": "Rotasi 90° berlawanan arah jarum jam (CCW)",
    "Rotation 90° CW": "Rotasi 90° searah jarum jam (CW)",
    "Horizontal Shear (k = 2)": "Geser Horizontal / Shear (k = 2)",
    "Vertical Shear (k = 2)": "Geser Vertikal / Shear (k = 2)",
}


def _topic_label(topic: str, is_id: bool) -> str:
    return TOPIC_LABELS_ID.get(topic, topic) if is_id else topic


def _diff_label(diff: str, is_id: bool) -> str:
    return DIFF_LABELS_ID.get(diff, diff) if is_id else diff


def _get_prompt(q: dict, is_id: bool) -> str:
    return q.get("prompt_id", q["prompt"]) if is_id else q["prompt"]


def _get_hint(q: dict, is_id: bool) -> str:
    return q.get("hint_id", q["hint"]) if is_id else q["hint"]


def _rand_vec(dim: int, difficulty: str, non_zero: bool = False) -> np.ndarray:
    if difficulty == "Easy":
        low, high = -3, 5
    elif difficulty == "Medium":
        low, high = -6, 8
    else:
        low, high = -10, 10
    while True:
        v = np.array([random.randint(low, high) for _ in range(dim)], dtype=float)
        if not non_zero or float(np.linalg.norm(v)) > 0:
            return v


def _generate_question(topic: str, difficulty: str) -> dict:
    two_d_only = topic in ("2D Transformation Matrix", "Matrix Determinant (2×2)")
    dim = 3 if (topic == "Cross Product (3D)" or (difficulty == "Hard" and not two_d_only)) else 2

    if topic == "Vector Addition":
        a, b = _rand_vec(dim, difficulty), _rand_vec(dim, difficulty)
        ans = a + b
        ai, bi, ansi = a.astype(int).tolist(), b.astype(int).tolist(), ans.astype(int).tolist()
        return {
            "topic": topic,
            "dim": dim,
            "type": "vector",
            "prompt": f"Compute the vector sum **A + B** ({dim}D):",
            "prompt_id": f"Hitung penjumlahan vektor **A + B** ({dim}D):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans.tolist(),
            "hint": r"Add corresponding components: $(A_x + B_x, A_y + B_y, \dots)$.",
            "hint_id": r"Jumlahkan komponen yang bersesuaian: $(A_x + B_x, A_y + B_y, \dots)$.",
            "explanation": (
                rf"\mathbf{{A}} + \mathbf{{B}} = [{', '.join(f'{ai[i]} + {bi[i]}' for i in range(dim))}] "
                rf"= {ansi}"
            ),
        }

    if topic == "Vector Subtraction":
        a, b = _rand_vec(dim, difficulty), _rand_vec(dim, difficulty)
        ans = a - b
        ai, bi, ansi = a.astype(int).tolist(), b.astype(int).tolist(), ans.astype(int).tolist()
        return {
            "topic": topic,
            "dim": dim,
            "type": "vector",
            "prompt": f"Compute the vector difference **A − B** ({dim}D):",
            "prompt_id": f"Hitung pengurangan vektor **A − B** ({dim}D):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans.tolist(),
            "hint": r"Subtract corresponding components: $(A_x - B_x, A_y - B_y, \dots)$.",
            "hint_id": r"Kurangkan komponen yang bersesuaian: $(A_x - B_x, A_y - B_y, \dots)$.",
            "explanation": (
                rf"\mathbf{{A}} - \mathbf{{B}} = [{', '.join(f'{ai[i]} - ({bi[i]})' for i in range(dim))}] "
                rf"= {ansi}"
            ),
        }

    if topic == "Scalar Multiplication":
        a = _rand_vec(dim, difficulty)
        k = random.choice([-4, -3, -2, 2, 3, 4]) if difficulty != "Easy" else random.choice([-2, 2, 3])
        ans = k * a
        ai, ansi = a.astype(int).tolist(), ans.astype(int).tolist()
        return {
            "topic": topic,
            "dim": dim,
            "type": "vector",
            "prompt": f"Compute the scalar multiplication **k · A** ({dim}D):",
            "prompt_id": f"Hitung perkalian skalar **k · A** ({dim}D):",
            "latex": rf"k = {k}, \quad \mathbf{{A}} = {ai}",
            "answer": ans.tolist(),
            "hint": r"Multiply every component of $\mathbf{A}$ by the scalar $k$.",
            "hint_id": r"Kalikan setiap komponen $\mathbf{A}$ dengan skalar $k$.",
            "explanation": (
                rf"{k} \cdot {ai} = [{', '.join(f'({k})({ai[i]})' for i in range(dim))}] = {ansi}"
            ),
        }

    if topic == "Dot Product":
        a, b = _rand_vec(dim, difficulty), _rand_vec(dim, difficulty)
        ans = float(np.dot(a, b))
        ai, bi = a.astype(int).tolist(), b.astype(int).tolist()
        terms = " + ".join([f"({ai[i]})({bi[i]})" for i in range(dim)])
        return {
            "topic": topic,
            "dim": dim,
            "type": "scalar",
            "prompt": f"Compute the **Dot Product (A · B)** ({dim}D):",
            "prompt_id": f"Hitung **Perkalian Titik / Dot Product (A · B)** ({dim}D):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans,
            "hint": "Multiply each pair of corresponding components, then add all products together.",
            "hint_id": "Kalikan setiap pasangan komponen yang bersesuaian, lalu jumlahkan semua hasilnya.",
            "explanation": rf"\mathbf{{A}} \cdot \mathbf{{B}} = {terms} = {ans:.2f}",
        }

    if topic == "Vector Magnitude":
        a = _rand_vec(dim, difficulty)
        ans = float(np.linalg.norm(a))
        ai = a.astype(int).tolist()
        sq_sum = int(np.dot(a, a))
        sq_terms = " + ".join([f"({ai[i]})^2" for i in range(dim)])
        return {
            "topic": topic,
            "dim": dim,
            "type": "scalar",
            "prompt": f"Compute the magnitude **||A||** ({dim}D, round to 2 decimal places):",
            "prompt_id": f"Hitung magnitudo **||A||** ({dim}D, bulatkan ke 2 angka desimal):",
            "latex": rf"\mathbf{{A}} = {ai}",
            "answer": ans,
            "hint": r"Use the Euclidean norm formula: $\|\mathbf{A}\| = \sqrt{A_x^2 + A_y^2 + \dots}$.",
            "hint_id": r"Gunakan rumus norm Euclidean: $\|\mathbf{A}\| = \sqrt{A_x^2 + A_y^2 + \dots}$.",
            "explanation": (
                rf"\|\mathbf{{A}}\| = \sqrt{{{sq_terms}}} = \sqrt{{{sq_sum}}} \approx {ans:.2f}"
            ),
        }

    if topic == "Angle Between Two Vectors":
        a, b = _rand_vec(dim, difficulty, non_zero=True), _rand_vec(dim, difficulty, non_zero=True)
        dot = float(np.dot(a, b))
        na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
        cos_t = float(np.clip(dot / (na * nb), -1.0, 1.0))
        ans = float(np.degrees(np.arccos(cos_t)))
        ai, bi = a.astype(int).tolist(), b.astype(int).tolist()
        return {
            "topic": topic,
            "dim": dim,
            "type": "scalar",
            "prompt": f"Find the angle **θ** (in **degrees**, round to 2 decimals) between **A** and **B** ({dim}D):",
            "prompt_id": f"Cari sudut **θ** (dalam **derajat**, bulatkan ke 2 desimal) antara **A** dan **B** ({dim}D):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans,
            "hint": r"Use $\cos\theta = \frac{\mathbf{A}\cdot\mathbf{B}}{\|\mathbf{A}\|\|\mathbf{B}\|}$, then take $\arccos$ in degrees.",
            "hint_id": r"Gunakan $\cos\theta = \frac{\mathbf{A}\cdot\mathbf{B}}{\|\mathbf{A}\|\|\mathbf{B}\|}$, lalu hitung $\arccos$ dalam derajat.",
            "explanation": (
                rf"\cos\theta = \frac{{{dot:.2f}}}{{({na:.2f})({nb:.2f})}} = {cos_t:.4f}"
                rf" \implies \theta \approx {ans:.2f}^\circ"
            ),
        }

    if topic == "Vector Projection":
        a = _rand_vec(dim, difficulty)
        b = _rand_vec(dim, difficulty, non_zero=True)
        dot = float(np.dot(a, b))
        denom = float(np.dot(b, b))
        scale = dot / denom
        ans = scale * b
        ai, bi = a.astype(int).tolist(), b.astype(int).tolist()
        ans_round = [round(float(x), 2) for x in ans]
        return {
            "topic": topic,
            "dim": dim,
            "type": "vector",
            "prompt": f"Compute the projection **proj_B(A)** ({dim}D, round each component to 2 decimals):",
            "prompt_id": f"Hitung proyeksi **proj_B(A)** ({dim}D, bulatkan tiap komponen ke 2 desimal):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans.tolist(),
            "hint": r"Use $\text{proj}_{\mathbf{B}}(\mathbf{A}) = \frac{\mathbf{A}\cdot\mathbf{B}}{\mathbf{B}\cdot\mathbf{B}}\mathbf{B}$.",
            "hint_id": r"Gunakan $\text{proj}_{\mathbf{B}}(\mathbf{A}) = \frac{\mathbf{A}\cdot\mathbf{B}}{\mathbf{B}\cdot\mathbf{B}}\mathbf{B}$.",
            "explanation": (
                rf"\text{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = \frac{{{dot:.0f}}}{{{denom:.0f}}}{bi}"
                rf" = {ans_round}"
            ),
        }

    if topic == "Cross Product (3D)":
        a, b = _rand_vec(3, difficulty), _rand_vec(3, difficulty)
        ans = np.cross(a, b)
        ai, bi, ansi = a.astype(int).tolist(), b.astype(int).tolist(), ans.astype(int).tolist()
        cx = f"({ai[1]})({bi[2]}) - ({ai[2]})({bi[1]})"
        cy = f"({ai[2]})({bi[0]}) - ({ai[0]})({bi[2]})"
        cz = f"({ai[0]})({bi[1]}) - ({ai[1]})({bi[0]})"
        return {
            "topic": topic,
            "dim": 3,
            "type": "vector",
            "prompt": "Compute the **Cross Product (A × B)** (3D):",
            "prompt_id": "Hitung **Perkalian Silang / Cross Product (A × B)** (3D):",
            "latex": rf"\mathbf{{A}} = {ai}, \quad \mathbf{{B}} = {bi}",
            "answer": ans.tolist(),
            "hint": (
                r"Use the $3\times 3$ determinant: "
                r"$(A_y B_z - A_z B_y,\; A_z B_x - A_x B_z,\; A_x B_y - A_y B_x)$."
            ),
            "hint_id": (
                r"Gunakan determinan $3\times 3$: "
                r"$(A_y B_z - A_z B_y,\; A_z B_x - A_x B_z,\; A_x B_y - A_y B_x)$."
            ),
            "explanation": (
                rf"\mathbf{{A}} \times \mathbf{{B}} = \left[{cx},\; {cy},\; {cz}\right] = {ansi}"
            ),
        }

    if topic == "Matrix Determinant (2×2)":
        m = _rand_vec(4, difficulty).astype(int).reshape(2, 2)
        ans = float(m[0, 0] * m[1, 1] - m[0, 1] * m[1, 0])
        return {
            "topic": topic,
            "dim": 2,
            "type": "scalar",
            "prompt": "Compute the determinant **det(M)** of the 2×2 matrix:",
            "prompt_id": "Hitung determinan **det(M)** dari matriks 2×2 berikut:",
            "latex": rf"M = \begin{{bmatrix}} {m[0,0]} & {m[0,1]} \\ {m[1,0]} & {m[1,1]} \end{{bmatrix}}",
            "answer": ans,
            "hint": r"For $M = \begin{bmatrix}a & b\\c & d\end{bmatrix}$, $\det(M) = ad - bc$.",
            "hint_id": r"Untuk $M = \begin{bmatrix}a & b\\c & d\end{bmatrix}$, $\det(M) = ad - bc$.",
            "explanation": (
                rf"\det(M) = ({m[0,0]})({m[1,1]}) - ({m[0,1]})({m[1,0]}) = {ans:.0f}"
            ),
        }

    # 2D Transformation Matrix
    transform_choices = [
        ("Scaling (sx = 2, sy = 3)", np.array([[2, 0], [0, 3]])),
        ("Reflection across X-axis", np.array([[1, 0], [0, -1]])),
        ("Reflection across Y-axis", np.array([[-1, 0], [0, 1]])),
        ("Reflection through Origin", np.array([[-1, 0], [0, -1]])),
        ("Rotation 90° CCW", np.array([[0, -1], [1, 0]])),
        ("Rotation 90° CW", np.array([[0, 1], [-1, 0]])),
        ("Horizontal Shear (k = 2)", np.array([[1, 2], [0, 1]])),
        ("Vertical Shear (k = 2)", np.array([[1, 0], [2, 1]])),
    ]
    label, mat = random.choice(transform_choices)
    label_id = TRANSFORM_LABELS_ID.get(label, label)
    p = _rand_vec(2, difficulty)
    ans = mat @ p
    pi = p.astype(int).tolist()
    ansi = ans.astype(int).tolist()
    m00, m01, m10, m11 = int(mat[0, 0]), int(mat[0, 1]), int(mat[1, 0]), int(mat[1, 1])
    return {
        "topic": topic,
        "dim": 2,
        "type": "vector",
        "prompt": f"Find the transformed point **P'** after **{label}**:",
        "prompt_id": f"Tentukan titik hasil transformasi **P'** setelah **{label_id}**:",
        "latex": (
            rf"\mathbf{{P}} = \begin{{bmatrix}} {pi[0]} \\ {pi[1]} \end{{bmatrix}}, \quad "
            rf"M = \begin{{bmatrix}} {m00} & {m01} \\ {m10} & {m11} \end{{bmatrix}}"
        ),
        "answer": ans.tolist(),
        "hint": r"Multiply the transformation matrix $M$ by column vector $\mathbf{P}$ ($M\mathbf{P}$).",
        "hint_id": r"Kalikan matriks transformasi $M$ dengan vektor kolom $\mathbf{P}$ ($M\mathbf{P}$).",
        "explanation": (
            rf"\mathbf{{P'}} = \begin{{bmatrix}} "
            rf"({m00})({pi[0]}) + ({m01})({pi[1]}) \\ "
            rf"({m10})({pi[0]}) + ({m11})({pi[1]}) "
            rf"\end{{bmatrix}} = \begin{{bmatrix}} {ansi[0]} \\ {ansi[1]} \end{{bmatrix}}"
        ),
    }


def _is_correct(q: dict, user_ans) -> bool:
    if user_ans is None:
        return False
    tol = 0.2 if q["topic"] == "Angle Between Two Vectors" else 0.05
    if q["type"] == "scalar":
        return abs(float(user_ans) - float(q["answer"])) <= tol
    return all(abs(float(u) - float(e)) <= tol for u, e in zip(user_ans, q["answer"]))


def _init_state() -> None:
    defaults = {
        "prac_stage": "menu",  # "menu" | "quiz" | "results"
        "prac_selected_topic": "Mixed Topics",
        "prac_diff": "Medium",
        "prac_num_q": 5,
        "prac_questions": [],
        "prac_answers": {},
        "prac_current_idx": 0,
        "prac_history": [],
        "prac_last_recorded": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _start_attempt() -> None:
    selected_topic = st.session_state.get(
        "prac_selected_topic",
        st.session_state.get("prac_cfg_topic", "Mixed Topics"),
    )
    difficulty = st.session_state.get(
        "prac_diff",
        st.session_state.get("prac_cfg_diff", "Medium"),
    )
    num_q = int(
        st.session_state.get(
            "prac_num_q",
            st.session_state.get("prac_cfg_num_q", 5),
        )
    )

    st.session_state["prac_cfg_topic"] = selected_topic
    st.session_state["prac_cfg_diff"] = difficulty
    st.session_state["prac_cfg_num_q"] = num_q

    questions = []
    for _ in range(num_q):
        topic = random.choice(TOPICS) if selected_topic == "Mixed Topics" else selected_topic
        questions.append(_generate_question(topic, difficulty))

    st.session_state["prac_questions"] = questions
    st.session_state["prac_answers"] = {}
    st.session_state["prac_current_idx"] = 0
    st.session_state["prac_last_recorded"] = False
    st.session_state["prac_stage"] = "quiz"


def _save_current_answer(idx: int, q: dict) -> None:
    if q["type"] == "scalar":
        val = st.session_state.get(f"prac_ans_s_{idx}", 0.0)
        st.session_state["prac_answers"][idx] = float(val)
    else:
        vals = [
            float(st.session_state.get(f"prac_ans_v_{idx}_{i}", 0.0))
            for i in range(q["dim"])
        ]
        st.session_state["prac_answers"][idx] = vals


def _render_menu(is_id: bool) -> None:
    with st.container(border=True):
        st.subheader("Atur Kuis Latihan" if is_id else "Configure Your Practice Quiz")
        st.write(
            (
                "Pilih topik tertentu atau latihan campuran acak. "
                "Skor, grafik performa, petunjuk (hint), dan pembahasan langkah demi langkah "
                "akan ditampilkan setelah kamu menyelesaikan kuis."
            )
            if is_id
            else (
                "Choose a specific topic or practice with a random mix. "
                "Your score, performance charts, hints, and step-by-step explanations "
                "will be shown after you finish the attempt."
            )
        )

        col1, col2, col3 = st.columns([2, 1.2, 1.2])
        with col1:
            st.selectbox(
                "Topik" if is_id else "Topic",
                ["Mixed Topics"] + TOPICS,
                format_func=lambda x: _topic_label(x, is_id),
                key="prac_selected_topic",
            )
        with col2:
            st.selectbox(
                "Tingkat Kesulitan" if is_id else "Difficulty",
                ["Easy", "Medium", "Hard"],
                format_func=lambda x: _diff_label(x, is_id),
                key="prac_diff",
            )
        with col3:
            st.number_input(
                "Jumlah Soal" if is_id else "Number of Questions",
                min_value=1,
                max_value=100,
                step=1,
                key="prac_num_q",
            )

        st.button(
            "Mulai Kuis" if is_id else "Start Attempt",
            type="primary",
            use_container_width=True,
            on_click=_start_attempt,
        )

    if st.session_state["prac_history"]:
        with st.container(border=True):
            st.markdown("**Progres Sesi**" if is_id else "**Session Progress**")
            hist = st.session_state["prac_history"]
            acc_label = "Akurasi (%)" if is_id else "Accuracy (%)"
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=[f"#{h['attempt']}" for h in hist],
                    y=[h["accuracy"] for h in hist],
                    mode="lines+markers",
                    line=dict(color="#0B57D0", width=3),
                    marker=dict(size=8),
                    name=acc_label,
                )
            )
            fig.update_layout(
                height=240,
                margin=dict(l=20, r=20, t=20, b=30),
                yaxis=dict(range=[0, 105], title=acc_label),
                xaxis=dict(title="Percobaan" if is_id else "Attempt"),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#F8FAFC",
            )
            st.plotly_chart(fig, use_container_width=True)


def _render_quiz(is_id: bool) -> None:
    questions = st.session_state["prac_questions"]
    total = len(questions)
    idx = st.session_state["prac_current_idx"]
    q = questions[idx]

    top_l, top_r = st.columns([3, 1], vertical_alignment="center")
    q_label = f"Soal {idx + 1} dari {total}" if is_id else f"Question {idx + 1} of {total}"
    top_l.markdown(
        f"**{q_label}** · *{_topic_label(q['topic'], is_id)}* ({_diff_label(st.session_state['prac_diff'], is_id)})"
    )
    if top_r.button("Kembali ke Menu" if is_id else "Back to Menu", use_container_width=True):
        st.session_state["prac_stage"] = "menu"
        st.rerun()

    st.progress((idx + 1) / total)

    with st.container(border=True):
        st.markdown(_get_prompt(q, is_id))
        st.latex(q["latex"])

        saved = st.session_state["prac_answers"].get(idx)

        if q["type"] == "scalar":
            default_val = float(saved) if saved is not None else 0.0
            st.number_input(
                "Jawabanmu" if is_id else "Your Answer",
                value=default_val,
                step=0.1,
                format="%.2f",
                key=f"prac_ans_s_{idx}",
            )
        else:
            cols = st.columns(q["dim"])
            labels = ["x", "y", "z"][: q["dim"]]
            for i in range(q["dim"]):
                default_val = float(saved[i]) if saved is not None else 0.0
                comp_label = f"Komponen {labels[i]}" if is_id else f"Component {labels[i]}"
                cols[i].number_input(
                    comp_label,
                    value=default_val,
                    step=1.0,
                    format="%.2f",
                    key=f"prac_ans_v_{idx}_{i}",
                )

        with st.expander("Tampilkan Hint" if is_id else "Show Hint"):
            st.markdown(_get_hint(q, is_id))

    nav_l, _, nav_r = st.columns([1, 2, 1])
    with nav_l:
        if idx > 0:
            if st.button("← Sebelumnya" if is_id else "← Previous", use_container_width=True):
                _save_current_answer(idx, q)
                st.session_state["prac_current_idx"] = idx - 1
                st.rerun()

    with nav_r:
        if idx < total - 1:
            if st.button("Berikutnya →" if is_id else "Next →", type="primary", use_container_width=True):
                _save_current_answer(idx, q)
                st.session_state["prac_current_idx"] = idx + 1
                st.rerun()
        else:
            if st.button("Selesai & Nilai" if is_id else "Finish Attempt", type="primary", use_container_width=True):
                _save_current_answer(idx, q)
                st.session_state["prac_stage"] = "results"
                st.rerun()


def _render_performance_graphs(questions: list, answers: dict, is_id: bool) -> None:
    topic_stats: dict[str, list[int]] = {}
    for i, q in enumerate(questions):
        t = q["topic"]
        topic_stats.setdefault(t, [0, 0])
        topic_stats[t][1] += 1
        if _is_correct(q, answers.get(i)):
            topic_stats[t][0] += 1

    topics_list = [_topic_label(t, is_id) for t in topic_stats.keys()]
    acc_list = [round((v[0] / v[1]) * 100, 1) for v in topic_stats.values()]
    acc_label = "Akurasi (%)" if is_id else "Accuracy (%)"

    g1, g2 = st.columns(2, gap="medium")
    with g1:
        with st.container(border=True):
            st.markdown("**Performa per Topik**" if is_id else "**Performance by Topic**")
            bar_fig = go.Figure(
                go.Bar(
                    x=topics_list,
                    y=acc_list,
                    text=[f"{a:.0f}%" for a in acc_list],
                    textposition="outside",
                    marker_color=["#16A34A" if a >= 70 else "#F59E0B" if a >= 40 else "#DC2626" for a in acc_list],
                )
            )
            bar_fig.update_layout(
                height=280,
                margin=dict(l=20, r=20, t=20, b=60),
                yaxis=dict(range=[0, 115], title=acc_label),
                xaxis=dict(tickangle=-25),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#F8FAFC",
            )
            st.plotly_chart(bar_fig, use_container_width=True)

    with g2:
        with st.container(border=True):
            st.markdown("**Akurasi Antar Percobaan**" if is_id else "**Accuracy Across Attempts**")
            hist = st.session_state["prac_history"]
            line_fig = go.Figure(
                go.Scatter(
                    x=[f"#{h['attempt']}" for h in hist],
                    y=[h["accuracy"] for h in hist],
                    mode="lines+markers+text",
                    text=[f"{h['accuracy']:.0f}%" for h in hist],
                    textposition="top center",
                    line=dict(color="#0B57D0", width=3),
                    marker=dict(size=9),
                )
            )
            line_fig.update_layout(
                height=280,
                margin=dict(l=20, r=20, t=20, b=40),
                yaxis=dict(range=[0, 115], title=acc_label),
                xaxis=dict(title="Percobaan" if is_id else "Attempt"),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#F8FAFC",
            )
            st.plotly_chart(line_fig, use_container_width=True)


def _render_results(is_id: bool) -> None:
    questions = st.session_state["prac_questions"]
    answers = st.session_state["prac_answers"]
    total = len(questions)

    correct_count = sum(
        1 for i, q in enumerate(questions) if _is_correct(q, answers.get(i))
    )
    accuracy = (correct_count / total) * 100 if total > 0 else 0.0

    if not st.session_state["prac_last_recorded"]:
        attempt_no = len(st.session_state["prac_history"]) + 1
        st.session_state["prac_history"].append(
            {
                "attempt": attempt_no,
                "topic": st.session_state["prac_selected_topic"],
                "difficulty": st.session_state["prac_diff"],
                "score": correct_count,
                "total": total,
                "accuracy": round(accuracy, 1),
            }
        )
        st.session_state["prac_last_recorded"] = True

    with st.container(border=True):
        st.subheader("Ringkasan Hasil" if is_id else "Attempt Summary")
        m1, m2, m3 = st.columns(3)
        m1.metric("Skor Akhir" if is_id else "Final Score", f"{correct_count} / {total}")
        m2.metric("Akurasi" if is_id else "Accuracy", f"{accuracy:.0f}%")
        m3.metric(
            "Topik" if is_id else "Topic",
            _topic_label(st.session_state["prac_selected_topic"], is_id),
        )

        btn_l, btn_r = st.columns(2)
        with btn_l:
            st.button(
                "Ulangi Pengaturan Sama" if is_id else "Retry Same Setup",
                type="primary",
                use_container_width=True,
                on_click=_start_attempt,
            )
        with btn_r:
            if st.button("Kembali ke Menu" if is_id else "Back to Menu", use_container_width=True):
                st.session_state["prac_stage"] = "menu"
                st.rerun()

    _render_performance_graphs(questions, answers, is_id)

    st.markdown("### Review Soal & Pembahasan" if is_id else "### Question Review & Explanations")
    for i, q in enumerate(questions):
        user_ans = answers.get(i)
        is_ok = _is_correct(q, user_ans)
        badge = ("Benar" if is_ok else "Salah") if is_id else ("Correct" if is_ok else "Incorrect")
        q_word = "Soal" if is_id else "Question"

        with st.container(border=True):
            st.markdown(
                f"**{q_word} {i + 1} · {_topic_label(q['topic'], is_id)}** — "
                f":{'green' if is_ok else 'red'}[**{badge}**]"
            )
            st.markdown(_get_prompt(q, is_id))
            st.latex(q["latex"])

            c_user, c_exp = st.columns(2)
            with c_user:
                if q["type"] == "scalar":
                    u_txt = f"{user_ans:.2f}" if user_ans is not None else "—"
                else:
                    u_txt = str([round(v, 2) for v in user_ans]) if user_ans is not None else "—"
                st.markdown(f"**{'Jawabanmu' if is_id else 'Your Answer'}:** `{u_txt}`")
            with c_exp:
                if q["type"] == "scalar":
                    e_txt = f"{q['answer']:.2f}"
                else:
                    e_txt = str([round(v, 2) for v in q["answer"]])
                st.markdown(f"**{'Jawaban Benar' if is_id else 'Correct Answer'}:** `{e_txt}`")

            with st.expander("Pembahasan & Hint" if is_id else "Explanation & Hint", expanded=not is_ok):
                st.markdown(f"**Hint:** {_get_hint(q, is_id)}")
                st.markdown(f"**{'Langkah Penyelesaian:' if is_id else 'Step-by-step Solution:'}**")
                st.latex(q["explanation"])


def render() -> None:
    _init_state()
    is_id = get_lang() == "id"
    st.title("Mode Latihan" if is_id else "Practice Mode")

    stage = st.session_state["prac_stage"]
    if stage == "menu":
        _render_menu(is_id)
    elif stage == "quiz":
        _render_quiz(is_id)
    else:
        _render_results(is_id)