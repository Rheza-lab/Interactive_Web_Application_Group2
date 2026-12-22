import numpy as np
import plotly.graph_objects as go
import streamlit as st


def _plot_2d(vectors):
    fig = go.Figure()
    all_coords = [0]
    for name, vec, color, dash in vectors:
        fig.add_trace(
            go.Scatter(
                x=[0, vec[0]],
                y=[0, vec[1]],
                mode="lines+markers+text",
                name=name,
                line=dict(color=color, width=3, dash=dash),
                marker=dict(size=[4, 9]),
                text=["", f"{name} ({vec[0]:.2f}, {vec[1]:.2f})"],
                textposition="top center",
            )
        )
        all_coords.extend([abs(vec[0]), abs(vec[1])])

    limit = max(all_coords) * 1.35 if max(all_coords) > 0 else 5
    fig.update_layout(
        height=460,
        margin=dict(l=20, r=20, t=30, b=20),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(range=[-limit, limit], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", title="X"),
        yaxis=dict(range=[-limit, limit], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", scaleanchor="x", title="Y"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


def _plot_3d(vectors):
    fig = go.Figure()
    for name, vec, color, dash in vectors:
        fig.add_trace(
            go.Scatter3d(
                x=[0, vec[0]],
                y=[0, vec[1]],
                z=[0, vec[2]],
                mode="lines+markers+text",
                name=name,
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
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0),
    )
    return fig


def render():
    st.title("Vector Operations & Visualization")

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
            )

            if operation == "Cross Product (3D)":
                dim = "3D"
                st.caption("Cross product is implemented in 3D space.")
            else:
                dim = st.radio("Dimension", ["2D", "3D"], horizontal=True)

            is_3d = dim == "3D"

            st.markdown("**Vector A**")
            cols_a = st.columns(3 if is_3d else 2)
            ax = cols_a[0].number_input("$A_x$", value=2.0, step=0.5)
            ay = cols_a[1].number_input("$A_y$", value=3.0, step=0.5)
            az = cols_a[2].number_input("$A_z$", value=-1.0, step=0.5) if is_3d else 0.0
            a = np.array([ax, ay, az]) if is_3d else np.array([ax, ay])

            needs_b = operation not in ("Scalar Multiplication", "Vector Magnitude")
            if needs_b:
                st.markdown("**Vector B**")
                cols_b = st.columns(3 if is_3d else 2)
                bx = cols_b[0].number_input("$B_x$", value=1.0, step=0.5)
                by = cols_b[1].number_input("$B_y$", value=-2.0, step=0.5)
                bz = cols_b[2].number_input("$B_z$", value=2.0, step=0.5) if is_3d else 0.0
                b = np.array([bx, by, bz]) if is_3d else np.array([bx, by])

            scalar = 1.0
            if operation == "Scalar Multiplication":
                scalar = st.number_input("Scalar (k)", value=2.0, step=0.5)

            st.divider()
            st.markdown("**Mathematical Output**")

            color_a = "#0B57D0"
            color_b = "#0F766E"
            color_res = "#DC2626"
            plot_vectors = [("Vector A", a, color_a, "solid")]

            if operation == "Vector Addition":
                res = a + b
                st.latex(r"\mathbf{A} + \mathbf{B} = " + str(np.round(res, 2).tolist()))
                plot_vectors += [("Vector B", b, color_b, "solid"), ("A + B", res, color_res, "solid")]

            elif operation == "Vector Subtraction":
                res = a - b
                st.latex(r"\mathbf{A} - \mathbf{B} = " + str(np.round(res, 2).tolist()))
                plot_vectors += [("Vector B", b, color_b, "solid"), ("A - B", res, color_res, "solid")]

            elif operation == "Scalar Multiplication":
                res = scalar * a
                st.latex(rf"{scalar} \cdot \mathbf{{A}} = {np.round(res, 2).tolist()}")
                plot_vectors += [(f"{scalar}A", res, color_res, "dash")]

            elif operation == "Dot Product":
                dot = float(np.dot(a, b))
                st.latex(rf"\mathbf{{A}} \cdot \mathbf{{B}} = {dot:.2f}")
                plot_vectors += [("Vector B", b, color_b, "solid")]

            elif operation == "Cross Product (3D)":
                res = np.cross(a, b)
                st.latex(rf"\mathbf{{A}} \times \mathbf{{B}} = {np.round(res, 2).tolist()}")
                st.write(f"Magnitude ||A × B||: **{np.linalg.norm(res):.2f}**")
                plot_vectors += [("Vector B", b, color_b, "solid"), ("A × B", res, color_res, "solid")]

            elif operation == "Vector Magnitude":
                mag = float(np.linalg.norm(a))
                st.latex(rf"\|\mathbf{{A}}\| = {mag:.4f}")

            elif operation == "Angle Between Two Vectors":
                norm_a, norm_b = np.linalg.norm(a), np.linalg.norm(b)
                plot_vectors += [("Vector B", b, color_b, "solid")]
                if norm_a == 0 or norm_b == 0:
                    st.error("Cannot compute angle with a zero vector.")
                else:
                    cos_theta = np.clip(np.dot(a, b) / (norm_a * norm_b), -1.0, 1.0)
                    angle_deg = float(np.degrees(np.arccos(cos_theta)))
                    st.latex(rf"\theta = {angle_deg:.2f}^\circ")
                    st.write(f"Dot Product: **{np.dot(a, b):.2f}**")

            elif operation == "Vector Projection":
                denom = float(np.dot(b, b))
                plot_vectors += [("Vector B", b, color_b, "solid")]
                if denom == 0:
                    st.error("Cannot project onto a zero vector (B = 0).")
                else:
                    proj = (np.dot(a, b) / denom) * b
                    st.latex(rf"\text{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = {np.round(proj, 2).tolist()}")
                    plot_vectors += [("proj_B(A)", proj, color_res, "dash")]

    with right:
        with st.container(border=True):
            st.subheader(f"{dim} Visualization")
            fig = _plot_3d(plot_vectors) if is_3d else _plot_2d(plot_vectors)
            st.plotly_chart(fig, use_container_width=True)