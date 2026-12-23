import os
import cv2
import numpy as np
import streamlit as st
from PIL import Image
from utils.explanations import explain_transformation_2d, render_step_by_step
from utils.share_link import load_shared_params, render_share_button
import streamlit.components.v1 as components

APP_BASE_URL = "https://vector-matrix-lab-group2-class4.streamlit.app/"


def _load_default_image():
    sample_path = os.path.join("assets", "sample_image.png")
    if os.path.exists(sample_path):
        return Image.open(sample_path).convert("RGB")
    arr = np.full((300, 400, 3), 240, dtype=np.uint8)
    cv2.rectangle(arr, (90, 70), (310, 230), (11, 87, 208), -1)
    cv2.putText(arr, "SAMPLE", (145, 160), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return Image.fromarray(arr)


TRANSFORM_PRESETS = {
    "90° Rotation": {"tr_type": "Rotation", "tr_angle": 90},
    "Horizontal Shear": {"tr_type": "Shearing", "tr_shx": 0.5, "tr_shy": 0.0},
    "Scale 1.5×": {"tr_type": "Scaling", "tr_sx": 1.5, "tr_sy": 1.5},
    "Mirror Y-axis": {"tr_type": "Reflection", "tr_axis": "Y-axis (Horizontal Flip)"},
    "Reset (Identity)": {"tr_type": "Scaling", "tr_sx": 1.0, "tr_sy": 1.0},
}


def _apply_transform_preset_from_select(state_key: str) -> None:
    selected = st.session_state.get(state_key)
    if selected and selected != "— Select preset —" and selected in TRANSFORM_PRESETS:
        _apply_transform_preset(selected)


def _apply_transform_preset(preset_name):
    for k, v in TRANSFORM_PRESETS[preset_name].items():
        st.session_state[k] = v

def render():
    # Baca parameter dari URL (jika ada) hanya sekali saat halaman pertama dibuka
    if "tf_url_loaded" not in st.session_state:
        url_tf = load_shared_params({
            "tr_type": "Rotation",
            "tr_angle": 45,
            "tr_sx": 1.2,
            "tr_sy": 1.0,
            "tr_axis": "X-axis (Vertical Flip)",
            "tr_shx": 0.3,
            "tr_shy": 0.0,
            "tr_tx": 60,
            "tr_ty": 40,
        })
        for k, v in url_tf.items():
            if k in st.query_params:
                st.session_state[k] = v
        st.session_state["tf_url_loaded"] = True

    st.title("Geometric Transformations")

    st.caption("Quick Presets")
    preset_names = list(TRANSFORM_PRESETS.keys())

    st.pills(
        "Quick Presets",
        options=preset_names,
        label_visibility="collapsed",
        key="tf_preset_pills",
        on_change=_apply_transform_preset_from_select,
        args=("tf_preset_pills",),
    )

    left, right = st.columns([1, 1.4], gap="large")

    with left:
        with st.container(border=True):
            uploaded = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
            img_pil = Image.open(uploaded).convert("RGB") if uploaded else _load_default_image()
            img_np = np.array(img_pil)
            h, w = img_np.shape[:2]

            transform = st.selectbox(
                "Select Transformation",
                ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"],
                key="tr_type",
            )

            border_val = (240, 244, 249)
            transformed = img_np.copy()
            latex_matrix = ""
            param_text = ""
            matrix_2x2 = None

            if transform == "Rotation":
                angle = st.slider("Rotation Angle (degrees)", -180, 180, 45, key="tr_angle")
                rad = np.radians(angle)
                c, s = np.cos(rad), np.sin(rad)
                M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"Angle (θ) = {angle}°"
                matrix_2x2 = np.array([[c, -s], [s, c]])
                latex_matrix = (
                    rf"R = \begin{{bmatrix}} {c:.2f} & {-s:.2f} \\ "
                    rf"{s:.2f} & {c:.2f} \end{{bmatrix}}"
                )

            elif transform == "Scaling":
                sx = st.slider("Scale X (sx)", 0.2, 2.5, 1.2, 0.1, key="tr_sx")
                sy = st.slider("Scale Y (sy)", 0.2, 2.5, 1.0, 0.1, key="tr_sy")
                M = np.float32([[sx, 0, 0], [0, sy, 0]])
                new_w, new_h = max(1, int(w * sx)), max(1, int(h * sy))
                transformed = cv2.resize(img_np, (new_w, new_h))
                param_text = f"sx = {sx:.1f}, sy = {sy:.1f}"
                matrix_2x2 = np.array([[sx, 0.0], [0.0, sy]])
                latex_matrix = rf"S = \begin{{bmatrix}} {sx:.2f} & 0 \\ 0 & {sy:.2f} \end{{bmatrix}}"

            elif transform == "Reflection":
                axis = st.radio(
                    "Reflection Axis",
                    ["X-axis (Vertical Flip)", "Y-axis (Horizontal Flip)", "Origin"],
                    key="tr_axis",
                )
                if axis == "X-axis (Vertical Flip)":
                    transformed = cv2.flip(img_np, 0)
                    matrix_2x2 = np.array([[1.0, 0.0], [0.0, -1.0]])
                    latex_matrix = r"M_x = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}"
                elif axis == "Y-axis (Horizontal Flip)":
                    transformed = cv2.flip(img_np, 1)
                    matrix_2x2 = np.array([[-1.0, 0.0], [0.0, 1.0]])
                    latex_matrix = r"M_y = \begin{bmatrix} -1 & 0 \\ 0 & 1 \end{bmatrix}"
                else:
                    transformed = cv2.flip(img_np, -1)
                    matrix_2x2 = np.array([[-1.0, 0.0], [0.0, -1.0]])
                    latex_matrix = r"M_o = \begin{bmatrix} -1 & 0 \\ 0 & -1 \end{bmatrix}"
                param_text = f"Axis = {axis}"

            elif transform == "Shearing":
                shx = st.slider("Shear X (shx)", -1.0, 1.0, 0.3, 0.05, key="tr_shx")
                shy = st.slider("Shear Y (shy)", -1.0, 1.0, 0.0, 0.05, key="tr_shy")
                M = np.float32([[1, shx, 0], [shy, 1, 0]])
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"shx = {shx:.2f}, shy = {shy:.2f}"
                matrix_2x2 = np.array([[1.0, shx], [shy, 1.0]])
                latex_matrix = rf"Sh = \begin{{bmatrix}} 1 & {shx:.2f} \\ {shy:.2f} & 1 \end{{bmatrix}}"

            elif transform == "Translation":
                tx = st.slider("Translate X (px)", -w // 2, w // 2, 60, key="tr_tx")
                ty = st.slider("Translate Y (px)", -h // 2, h // 2, 40, key="tr_ty")
                M = np.float32([[1, 0, tx], [0, 1, ty]])
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"tx = {tx} px, ty = {ty} px"
                latex_matrix = (
                    rf"T = \begin{{bmatrix}} 1 & 0 & {tx} \\ "
                    rf"0 & 1 & {ty} \\ 0 & 0 & 1 \end{{bmatrix}}"
                )

            st.divider()
            st.markdown("**Mathematical Representation**")
            st.write(param_text)
            st.latex(latex_matrix)

    with right:
        with st.container(border=True):
            st.subheader("Image Comparison")
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                st.markdown("**Original Image**")
                st.image(img_np, use_container_width=True)
            with c2:
                st.markdown(f"**Transformed ({transform})**")
                st.image(transformed, use_container_width=True)
            st.caption(f"Original resolution: {w} × {h} px")

    if matrix_2x2 is not None:
        step_data = explain_transformation_2d(matrix_2x2)
        tf_inputs = {
            "Transformation": transform,
            "Resolution": f"{w}x{h}",
            "Matrix": matrix_2x2.tolist(),
        }
        render_step_by_step(
            step_data,
            inputs=tf_inputs,
            key_prefix=f"tf_{transform.lower()}",
        )
    else:
        with st.container(border=True):
            st.markdown("**Go further** — Extended Calculations & Exports")
            st.info(
                f"Translation shifts every pixel by **({tx}, {ty}) px** "
                "without changing the shape, size, or orientation of the image."
            )

    share_params = {"page": "Geometric Transformations", "tr_type": transform}
    if transform == "Rotation":
        share_params["tr_angle"] = angle
    elif transform == "Scaling":
        share_params.update({"tr_sx": sx, "tr_sy": sy})
    elif transform == "Reflection":
        share_params["tr_axis"] = axis
    elif transform == "Shearing":
        share_params.update({"tr_shx": shx, "tr_shy": shy})
    elif transform == "Translation":
        share_params.update({"tr_tx": tx, "tr_ty": ty})

    render_share_button(
        params=share_params,
        base_url=APP_BASE_URL,
        key_suffix=f"tf_{transform.lower()}",
    )