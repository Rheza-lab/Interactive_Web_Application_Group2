import numpy as np
import plotly.graph_objects as go
import streamlit as st
from utils.explanations import (
    explain_vector_addition,
    explain_vector_subtraction,
    explain_scalar_multiplication,
    explain_dot_product,
    explain_cross_product_3d,
    explain_vector_magnitude,
    explain_angle_between_vectors,
    explain_vector_projection,
    render_step_by_step,
)
from utils.share_link import load_shared_params, render_share_button

APP_BASE_URL = "https://vector-matrix-lab-group2-class4.streamlit.app/"


def _plot_2d(vectors, helpers=None):
    fig = go.Figure()
    all_coords = [0]

    # Helper (arsir jajaran genjang & garis putus-putus penyambung)
    if helpers:
        for h in helpers:
            if h["type"] == "fill":
                fig.add_trace(
                    go.Scatter(
                        x=h["x"],
                        y=h["y"],
                        fill="toself",
                        fillcolor=h["color"],
                        line=dict(width=0),
                        name=h["name"],
                        hoverinfo="skip",
                    )
                )
            elif h["type"] == "line":
                fig.add_trace(
                    go.Scatter(
                        x=h["x"],
                        y=h["y"],
                        mode="lines",
                        name=h["name"],
                        line=dict(color=h["color"], width=2, dash="dash"),
                        hoverinfo="name",
                    )
                )
            all_coords.extend([abs(v) for v in h["x"] + h["y"]])

    # Vektor utama + legenda berkoordinat
    for name, vec, color, dash in vectors:
        short_label = f"{name} ({vec[0]:.2f}, {vec[1]:.2f})"
        if vec[0] < 0 and vec[1] >= 0:
            text_pos = "top left"
        elif vec[0] < 0 and vec[1] < 0:
            text_pos = "bottom left"
        elif vec[0] >= 0 and vec[1] >= 0:
            text_pos = "top right"
        else:
            text_pos = "bottom right"
        fig.add_trace(
            go.Scatter(
                x=[0, vec[0]],
                y=[0, vec[1]],
                mode="lines+markers+text",
                name=f"{name} = ({vec[0]:.2f}, {vec[1]:.2f})",
                line=dict(color=color, width=3.5, dash=dash),
                marker=dict(size=[4, 9]),
                text=["", short_label],
                textposition=text_pos,
            )
        )
        all_coords.extend([abs(vec[0]), abs(vec[1])])

    limit = max(all_coords) * 1.3 if max(all_coords) > 0 else 5
    fig.update_layout(
        height=440,
        margin=dict(l=20, r=20, t=20, b=75),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(
            range=[-limit, limit],
            zeroline=True,
            zerolinecolor="#64748B",
            zerolinewidth=1.5,
            gridcolor="#E2E8F0",
            title="X-axis",
        ),
        yaxis=dict(
            range=[-limit, limit],
            zeroline=True,
            zerolinecolor="#64748B",
            zerolinewidth=1.5,
            gridcolor="#E2E8F0",
            scaleanchor="x",
            title="Y-axis",
        ),
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="left", x=0),
    )
    return fig


def _plot_3d(vectors, helpers=None):
    fig = go.Figure()

    # Helper 3D (garis putus-putus penyambung & proyeksi)
    if helpers:
        for h in helpers:
            if h["type"] == "line":
                fig.add_trace(
                    go.Scatter3d(
                        x=h["x"],
                        y=h["y"],
                        z=h["z"],
                        mode="lines",
                        name=h["name"],
                        line=dict(color=h["color"], width=3, dash="dash"),
                        hoverinfo="name",
                    )
                )

    for name, vec, color, dash in vectors:
        fig.add_trace(
            go.Scatter3d(
                x=[0, vec[0]],
                y=[0, vec[1]],
                z=[0, vec[2]],
                mode="lines+markers+text",
                name=f"{name} = ({vec[0]:.2f}, {vec[1]:.2f}, {vec[2]:.2f})",
                line=dict(color=color, width=5, dash=dash),
                marker=dict(size=[2, 5]),
                text=["", f"{name} ({vec[0]:.2f}, {vec[1]:.2f}, {vec[2]:.2f})"],
                textposition="top center",
            )
        )
    fig.update_layout(
        height=480,
        margin=dict(l=0, r=0, t=20, b=0),
        paper_bgcolor="#FFFFFF",
        scene=dict(
            xaxis=dict(title="X", gridcolor="#E2E8F0", backgroundcolor="#F8FAFC"),
            yaxis=dict(title="Y", gridcolor="#E2E8F0", backgroundcolor="#F8FAFC"),
            zaxis=dict(title="Z", gridcolor="#E2E8F0", backgroundcolor="#F8FAFC"),
            aspectmode="data",
        ),
        legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="left", x=0),
    )
    return fig


def _angle_arc_3d(a, b, num_points=30):
    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if norm_a == 0 or norm_b == 0:
        return None
    u = a / norm_a
    v_raw = b - np.dot(b, u) * u
    norm_v = float(np.linalg.norm(v_raw))
    if norm_v < 1e-8:
        return None
    v = v_raw / norm_v
    cos_theta = float(np.clip(np.dot(a, b) / (norm_a * norm_b), -1.0, 1.0))
    angle = np.arccos(cos_theta)
    r = 0.35 * min(norm_a, norm_b)
    thetas = np.linspace(0, angle, num_points)
    pts = np.array([r * (np.cos(t) * u + np.sin(t) * v) for t in thetas])
    return {
        "type": "line",
        "name": f"Angle θ ≈ {np.degrees(angle):.1f}°",
        "x": pts[:, 0].tolist(),
        "y": pts[:, 1].tolist(),
        "z": pts[:, 2].tolist(),
        "color": "#F59E0B",
    }


EPS = 1e-8


def _is_zero(vec) -> bool:
    return float(np.linalg.norm(vec)) < EPS


def _are_parallel(a, b) -> bool:
    if _is_zero(a) or _is_zero(b):
        return False
    cos_t = abs(float(np.dot(a, b)) / (float(np.linalg.norm(a)) * float(np.linalg.norm(b))))
    return abs(cos_t - 1.0) < 1e-6


VECTOR_PRESETS = {
    "2D Orthogonal (90°)": {
        "op": "Angle Between Two Vectors", "dim": "2D",
        "ax": 2.0, "ay": 1.0, "az": 0.0,
        "bx": -1.0, "by": 2.0, "bz": 0.0,
    },
    "2D Collinear": {
        "op": "Dot Product", "dim": "2D",
        "ax": 2.0, "ay": 1.0, "az": 0.0,
        "bx": 4.0, "by": 2.0, "bz": 0.0,
    },
    "3D Orthogonal": {
        "op": "Dot Product", "dim": "3D",
        "ax": 1.0, "ay": 2.0, "az": -1.0,
        "bx": 2.0, "by": 0.0, "bz": 2.0,
    },
    "3D Basis (i × j)": {
        "op": "Cross Product (3D)", "dim": "3D",
        "ax": 1.0, "ay": 0.0, "az": 0.0,
        "bx": 0.0, "by": 1.0, "bz": 0.0,
    },
    "3D Projection": {
        "op": "Vector Projection", "dim": "3D",
        "ax": 2.0, "ay": 3.0, "az": 1.0,
        "bx": 1.0, "by": 0.0, "bz": 2.0,
    },
    "Edge: Zero B": {
        "op": "Vector Projection", "dim": "2D",
        "ax": 2.0, "ay": 3.0, "az": 0.0,
        "bx": 0.0, "by": 0.0, "bz": 0.0,
    },
}


def _apply_vector_preset(preset_name):
    p = VECTOR_PRESETS[preset_name]
    st.session_state["vec_op"] = p["op"]
    st.session_state["vec_dim"] = p["dim"]
    for k in ("ax", "ay", "az", "bx", "by", "bz"):
        st.session_state[f"vec_{k}"] = p[k]


def _apply_vector_preset_from_pills(state_key: str) -> None:
    selected = st.session_state.get(state_key)
    if selected and selected in VECTOR_PRESETS:
        _apply_vector_preset(selected)


def render():
    # Baca parameter dari URL (jika ada) hanya sekali saat halaman pertama dibuka
    if "vec_url_loaded" not in st.session_state:
        url_vec = load_shared_params({
            "vec_op": "Vector Addition",
            "vec_dim": "2D",
            "vec_ax": 2.0,
            "vec_ay": 3.0,
            "vec_az": -1.0,
            "vec_bx": 1.0,
            "vec_by": -2.0,
            "vec_bz": 2.0,
            "vec_k": 2.0,
        })
        for k, v in url_vec.items():
            if k in st.query_params:
                st.session_state[k] = v
        st.session_state["vec_url_loaded"] = True

    st.title("Vector Operations & Visualization")

    st.caption("Quick Presets (2D & 3D)")
    preset_names = list(VECTOR_PRESETS.keys())

    st.pills(
        "Quick Presets (2D & 3D)",
        options=preset_names,
        label_visibility="collapsed",
        key="vec_preset_pills",
        on_change=_apply_vector_preset_from_pills,
        args=("vec_preset_pills",),
    )

    left, right = st.columns([1, 1.35], gap="large")

    with left:
        with st.container(border=True):
            operation = st.selectbox(
                "Operation",
                [
                    "Vector Addition",
                    "Vector Subtraction",
                    "Scalar Multiplication",
                    "Dot Product",
                    "Cross Product (3D)",
                    "Vector Magnitude",
                    "Angle Between Two Vectors",
                    "Vector Projection",
                ],
                key="vec_op",
            )

            if operation == "Cross Product (3D)":
                dim = "3D"
                st.caption("Cross product is implemented in 3D space.")
            else:
                dim = st.radio("Dimension", ["2D", "3D"], horizontal=True, key="vec_dim")

            is_3d = dim == "3D"

            st.markdown("**Vector A**")
            cols_a = st.columns(3 if is_3d else 2)
            ax = cols_a[0].number_input("$A_x$", value=2.0, step=0.5, key="vec_ax")
            ay = cols_a[1].number_input("$A_y$", value=3.0, step=0.5, key="vec_ay")
            az = cols_a[2].number_input("$A_z$", value=-1.0, step=0.5, key="vec_az") if is_3d else 0.0
            a = np.array([ax, ay, az]) if is_3d else np.array([ax, ay])

            needs_b = operation not in ("Scalar Multiplication", "Vector Magnitude")
            if needs_b:
                st.markdown("**Vector B**")
                cols_b = st.columns(3 if is_3d else 2)
                bx = cols_b[0].number_input("$B_x$", value=1.0, step=0.5, key="vec_bx")
                by = cols_b[1].number_input("$B_y$", value=-2.0, step=0.5, key="vec_by")
                bz = cols_b[2].number_input("$B_z$", value=2.0, step=0.5, key="vec_bz") if is_3d else 0.0
                b = np.array([bx, by, bz]) if is_3d else np.array([bx, by])

            scalar = 1.0
            if operation == "Scalar Multiplication":
                scalar = st.number_input("Scalar (k)", value=2.0, step=0.5, key="vec_k")

            st.divider()
            st.markdown("**Mathematical Output**")

            color_a = "#0B57D0"
            color_b = "#0F766E"
            color_res = "#DC2626"
            plot_vectors = [("A", a, color_a, "solid")]
            helpers_2d = []
            helpers_3d = []
            skip_explain = False
            skip_reason = ""
            zero_lbl = "(0, 0, 0)" if is_3d else "(0, 0)"

            if operation == "Vector Addition":
                res = a + b
                st.latex(r"\mathbf{A} + \mathbf{B} = " + str(np.round(res, 2).tolist()))
                plot_vectors += [("B", b, color_b, "solid"), ("A + B", res, color_res, "solid")]
                if _is_zero(a) and _is_zero(b):
                    st.info(f"Special case ({dim}): Both vectors are zero — result is {zero_lbl}.")
                elif _is_zero(res):
                    st.info(f"Special case ({dim}): **Opposite vectors** — A and B cancel out to {zero_lbl}.")
                if not is_3d:
                    helpers_2d = [
                        {
                            "type": "fill",
                            "name": "Parallelogram",
                            "x": [0, a[0], res[0], b[0], 0],
                            "y": [0, a[1], res[1], b[1], 0],
                            "color": "rgba(220, 38, 38, 0.10)",
                        },
                        {
                            "type": "line",
                            "name": "B shifted to head of A",
                            "x": [a[0], res[0]],
                            "y": [a[1], res[1]],
                            "color": color_b,
                        },
                        {
                            "type": "line",
                            "name": "A shifted to head of B",
                            "x": [b[0], res[0]],
                            "y": [b[1], res[1]],
                            "color": color_a,
                        },
                    ]
                else:
                    helpers_3d = [
                        {
                            "type": "line",
                            "name": "B shifted to head of A",
                            "x": [a[0], res[0]],
                            "y": [a[1], res[1]],
                            "z": [a[2], res[2]],
                            "color": color_b,
                        },
                        {
                            "type": "line",
                            "name": "A shifted to head of B",
                            "x": [b[0], res[0]],
                            "y": [b[1], res[1]],
                            "z": [b[2], res[2]],
                            "color": color_a,
                        },
                    ]

            elif operation == "Vector Subtraction":
                res = a - b
                st.latex(r"\mathbf{A} - \mathbf{B} = " + str(np.round(res, 2).tolist()))
                plot_vectors += [("B", b, color_b, "solid"), ("A - B", res, color_res, "solid")]
                if _is_zero(res):
                    st.info(f"Special case ({dim}): **Identical vectors** — A − B equals {zero_lbl}.")
                if not is_3d:
                    helpers_2d = [
                        {
                            "type": "line",
                            "name": "Displacement (B → A)",
                            "x": [b[0], a[0]],
                            "y": [b[1], a[1]],
                            "color": color_res,
                        }
                    ]
                else:
                    helpers_3d = [
                        {
                            "type": "line",
                            "name": "Displacement (B → A)",
                            "x": [b[0], a[0]],
                            "y": [b[1], a[1]],
                            "z": [b[2], a[2]],
                            "color": color_res,
                        }
                    ]

            elif operation == "Scalar Multiplication":
                res = scalar * a
                st.latex(rf"{scalar} \cdot \mathbf{{A}} = {np.round(res, 2).tolist()}")
                plot_vectors += [(f"{scalar}A", res, color_res, "dash")]
                if _is_zero(a):
                    st.warning(f"Special case ({dim}): Scaling the zero vector {zero_lbl} always gives {zero_lbl}.")
                elif abs(scalar) < EPS:
                    st.info(f"Special case ({dim}): **k = 0** collapses the vector to {zero_lbl}.")
                elif scalar < 0:
                    st.info(f"Special case ({dim}): **Negative scalar** reverses the vector direction.")
                elif abs(scalar - 1.0) < EPS:
                    st.info(f"Special case ({dim}): **k = 1** leaves Vector A unchanged (identity).")

            elif operation == "Dot Product":
                dot = float(np.dot(a, b))
                st.latex(rf"\mathbf{{A}} \cdot \mathbf{{B}} = {dot:.2f}")
                plot_vectors += [("B", b, color_b, "solid")]
                if _is_zero(a) or _is_zero(b):
                    st.info(f"Special case ({dim}): At least one vector is **zero**, so A · B = 0 and the angle is undefined.")
                elif abs(dot) < EPS:
                    st.success(f"Special case ({dim}): **Orthogonal vectors (90°)** — A · B = 0.")
                elif _are_parallel(a, b):
                    st.info(f"Special case ({dim}): **Collinear vectors** — angle is 0° or 180°.")

                if not is_3d:
                    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
                    if norm_a > 0 and norm_b > 0:
                        ang_a = np.arctan2(a[1], a[0])
                        ang_b = np.arctan2(b[1], b[0])
                        diff = (ang_a - ang_b + np.pi) % (2 * np.pi) - np.pi
                        thetas = np.linspace(ang_b, ang_b + diff, 30)
                        r = 0.35 * min(norm_a, norm_b)
                        angle_deg = abs(float(np.degrees(diff)))

                        proj = (dot / (norm_b ** 2)) * b
                        helpers_2d = [
                            {
                                "type": "line",
                                "name": f"Angle θ ≈ {angle_deg:.1f}°",
                                "x": (r * np.cos(thetas)).tolist(),
                                "y": (r * np.sin(thetas)).tolist(),
                                "color": "#F59E0B",
                            },
                            {
                                "type": "line",
                                "name": "Line along B",
                                "x": [0, proj[0]],
                                "y": [0, proj[1]],
                                "color": "#94A3B8",
                            },
                            {
                                "type": "line",
                                "name": "Projection drop (A → line B)",
                                "x": [a[0], proj[0]],
                                "y": [a[1], proj[1]],
                                "color": color_res,
                            },
                        ]
                else:
                    norm_a, norm_b = float(np.linalg.norm(a)), float(np.linalg.norm(b))
                    if norm_a > 0 and norm_b > 0:
                        arc = _angle_arc_3d(a, b)
                        if arc:
                            helpers_3d.append(arc)
                        proj = (dot / (norm_b ** 2)) * b
                        helpers_3d += [
                            {
                                "type": "line",
                                "name": "Line along B",
                                "x": [0, proj[0]],
                                "y": [0, proj[1]],
                                "z": [0, proj[2]],
                                "color": "#94A3B8",
                            },
                            {
                                "type": "line",
                                "name": "Projection drop (A → line B)",
                                "x": [a[0], proj[0]],
                                "y": [a[1], proj[1]],
                                "z": [a[2], proj[2]],
                                "color": color_res,
                            },
                        ]

            elif operation == "Cross Product (3D)":
                res = np.cross(a, b)
                st.latex(rf"\mathbf{{A}} \times \mathbf{{B}} = {np.round(res, 2).tolist()}")
                st.write(f"Magnitude ||A × B||: **{np.linalg.norm(res):.2f}**")
                plot_vectors += [("B", b, color_b, "solid"), ("A × B", res, color_res, "solid")]
                if _is_zero(a) or _is_zero(b):
                    st.info("Special case (3D): Zero vector input — A × B = (0, 0, 0).")
                elif _is_zero(res):
                    st.info("Special case (3D): **Parallel / collinear vectors** — parallelogram area is 0, so A × B = (0, 0, 0).")
                top = a + b
                helpers_3d = [
                    {
                        "type": "line",
                        "name": "Parallelogram (area = ||A × B||)",
                        "x": [a[0], top[0], b[0]],
                        "y": [a[1], top[1], b[1]],
                        "z": [a[2], top[2], b[2]],
                        "color": "#94A3B8",
                    }
                ]

            elif operation == "Vector Magnitude":
                mag = float(np.linalg.norm(a))
                st.latex(rf"\|\mathbf{{A}}\| = {mag:.4f}")
                if _is_zero(a):
                    st.warning(f"Special case ({dim}): **Zero vector** {zero_lbl} has magnitude 0 and no defined unit vector.")

            elif operation == "Angle Between Two Vectors":
                norm_a, norm_b = np.linalg.norm(a), np.linalg.norm(b)
                plot_vectors += [("B", b, color_b, "solid")]
                if norm_a < EPS or norm_b < EPS:
                    st.error(f"Cannot compute angle with a zero vector in {dim} (magnitude = 0).")
                    skip_explain = True
                    skip_reason = "Angle between vectors is undefined when A = 0 or B = 0."
                else:
                    cos_theta = np.clip(np.dot(a, b) / (norm_a * norm_b), -1.0, 1.0)
                    angle_deg = float(np.degrees(np.arccos(cos_theta)))
                    st.latex(rf"\theta = {angle_deg:.2f}^\circ")
                    st.write(f"Dot Product: **{np.dot(a, b):.2f}**")
                    if abs(angle_deg - 90.0) < 0.01:
                        st.success(f"Special case ({dim}): **Orthogonal (perpendicular)** vectors (θ = 90°).")
                    elif angle_deg < 0.01:
                        st.info(f"Special case ({dim}): **Same direction (collinear)** vectors (θ = 0°).")
                    elif abs(angle_deg - 180.0) < 0.01:
                        st.info(f"Special case ({dim}): **Opposite direction** vectors (θ = 180°).")
                    if not is_3d:
                        ang_a = np.arctan2(a[1], a[0])
                        ang_b = np.arctan2(b[1], b[0])
                        diff = (ang_a - ang_b + np.pi) % (2 * np.pi) - np.pi
                        thetas = np.linspace(ang_b, ang_b + diff, 30)
                        r = 0.35 * min(norm_a, norm_b)
                        helpers_2d = [
                            {
                                "type": "line",
                                "name": f"Angle θ ≈ {angle_deg:.1f}°",
                                "x": (r * np.cos(thetas)).tolist(),
                                "y": (r * np.sin(thetas)).tolist(),
                                "color": "#F59E0B",
                            }
                        ]
                    else:
                        arc = _angle_arc_3d(a, b)
                        if arc:
                            helpers_3d = [arc]

            elif operation == "Vector Projection":
                denom = float(np.dot(b, b))
                plot_vectors += [("B", b, color_b, "solid")]
                if denom < EPS:
                    st.error(f"Cannot project onto a zero vector in {dim} (B = {zero_lbl}).")
                    skip_explain = True
                    skip_reason = "Projection onto B is undefined because ||B||² = 0 (division by zero)."
                else:
                    proj = (np.dot(a, b) / denom) * b
                    st.latex(rf"\text{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = {np.round(proj, 2).tolist()}")
                    plot_vectors += [("proj_B(A)", proj, color_res, "dash")]
                    if _is_zero(proj):
                        st.info(f"Special case ({dim}): **Projection is {zero_lbl}** — A is orthogonal to B (or A = 0).")
                    if not is_3d:
                        helpers_2d = [
                            {
                                "type": "line",
                                "name": "Orthogonal drop (A − proj)",
                                "x": [a[0], proj[0]],
                                "y": [a[1], proj[1]],
                                "color": "#64748B",
                            }
                        ]
                    else:
                        helpers_3d = [
                            {
                                "type": "line",
                                "name": "Orthogonal drop (A − proj)",
                                "x": [a[0], proj[0]],
                                "y": [a[1], proj[1]],
                                "z": [a[2], proj[2]],
                                "color": "#64748B",
                            }
                        ]

    with right:
        with st.container(border=True):
            st.subheader(f"{dim} Visualization")
            fig = _plot_3d(plot_vectors, helpers_3d) if is_3d else _plot_2d(plot_vectors, helpers_2d)
            st.plotly_chart(fig, use_container_width=True)

    if skip_explain:
        with st.container(border=True):
            st.markdown("**Go further** — Extended Calculations & Exports")
            st.warning(f"Step-by-step explanation skipped: {skip_reason}")
    else:
        if operation == "Vector Addition":
            step_data = explain_vector_addition(a, b)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "B": b.tolist()}
        elif operation == "Vector Subtraction":
            step_data = explain_vector_subtraction(a, b)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "B": b.tolist()}
        elif operation == "Scalar Multiplication":
            step_data = explain_scalar_multiplication(a, scalar)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "k": scalar}
        elif operation == "Dot Product":
            step_data = explain_dot_product(a, b)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "B": b.tolist()}
        elif operation == "Cross Product (3D)":
            step_data = explain_cross_product_3d(a, b)
            vec_inputs = {"Dimension": "3D", "A": a.tolist(), "B": b.tolist()}
        elif operation == "Vector Magnitude":
            step_data = explain_vector_magnitude(a)
            vec_inputs = {"Dimension": dim, "A": a.tolist()}
        elif operation == "Angle Between Two Vectors":
            step_data = explain_angle_between_vectors(a, b)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "B": b.tolist()}
        elif operation == "Vector Projection":
            step_data = explain_vector_projection(a, b)
            vec_inputs = {"Dimension": dim, "A": a.tolist(), "B": b.tolist()}

        render_step_by_step(step_data, fig=fig, inputs=vec_inputs)

    share_params = {
        "page": "Vector Operations",
        "vec_op": operation,
        "vec_dim": dim,
        "vec_ax": ax,
        "vec_ay": ay,
    }
    if is_3d:
        share_params["vec_az"] = az
    if needs_b:
        share_params.update({"vec_bx": bx, "vec_by": by})
        if is_3d:
            share_params["vec_bz"] = bz
    if operation == "Scalar Multiplication":
        share_params["vec_k"] = scalar

    render_share_button(
        params=share_params,
        base_url=APP_BASE_URL,
        key_suffix=f"vec_{operation.lower().replace(' ', '_')}_{dim.lower()}",
    )