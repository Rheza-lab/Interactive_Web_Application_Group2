import os
import cv2
import numpy as np
import streamlit as st
from PIL import Image


def _load_default_image():
    sample_path = os.path.join("assets", "sample_image.png")
    if os.path.exists(sample_path):
        return Image.open(sample_path).convert("RGB")
    # Fallback sederhana jika sample_image.png belum ada
    arr = np.full((300, 400, 3), 240, dtype=np.uint8)
    cv2.rectangle(arr, (90, 70), (310, 230), (11, 87, 208), -1)
    cv2.putText(arr, "SAMPLE", (145, 160), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return Image.fromarray(arr)


def render():
    st.title("Geometric Transformations")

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
            )

            border_val = (240, 244, 249)
            transformed = img_np.copy()
            latex_matrix = ""
            param_text = ""

            if transform == "Rotation":
                angle = st.slider("Rotation Angle (degrees)", -180, 180, 45)
                rad = np.radians(angle)
                c, s = np.cos(rad), np.sin(rad)
                M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"Angle (θ) = {angle}°"
                latex_matrix = (
                    rf"R = \begin{{bmatrix}} {c:.2f} & {-s:.2f} \\ "
                    rf"{s:.2f} & {c:.2f} \end{{bmatrix}}"
                )

            elif transform == "Scaling":
                sx = st.slider("Scale X (sx)", 0.2, 2.5, 1.2, 0.1)
                sy = st.slider("Scale Y (sy)", 0.2, 2.5, 1.0, 0.1)
                M = np.float32([[sx, 0, 0], [0, sy, 0]])
                new_w, new_h = max(1, int(w * sx)), max(1, int(h * sy))
                transformed = cv2.resize(img_np, (new_w, new_h))
                param_text = f"sx = {sx:.1f}, sy = {sy:.1f}"
                latex_matrix = rf"S = \begin{{bmatrix}} {sx:.2f} & 0 \\ 0 & {sy:.2f} \end{{bmatrix}}"

            elif transform == "Reflection":
                axis = st.radio(
                    "Reflection Axis",
                    ["X-axis (Vertical Flip)", "Y-axis (Horizontal Flip)", "Origin"],
                )
                if axis == "X-axis (Vertical Flip)":
                    transformed = cv2.flip(img_np, 0)
                    latex_matrix = r"M_x = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}"
                elif axis == "Y-axis (Horizontal Flip)":
                    transformed = cv2.flip(img_np, 1)
                    latex_matrix = r"M_y = \begin{bmatrix} -1 & 0 \\ 0 & 1 \end{bmatrix}"
                else:
                    transformed = cv2.flip(img_np, -1)
                    latex_matrix = r"M_o = \begin{bmatrix} -1 & 0 \\ 0 & -1 \end{bmatrix}"
                param_text = f"Axis = {axis}"

            elif transform == "Shearing":
                shx = st.slider("Shear X (shx)", -1.0, 1.0, 0.3, 0.05)
                shy = st.slider("Shear Y (shy)", -1.0, 1.0, 0.0, 0.05)
                M = np.float32([[1, shx, 0], [shy, 1, 0]])
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"shx = {shx:.2f}, shy = {shy:.2f}"
                latex_matrix = rf"Sh = \begin{{bmatrix}} 1 & {shx:.2f} \\ {shy:.2f} & 1 \end{{bmatrix}}"

            elif transform == "Translation":
                tx = st.slider("Translate X (px)", -w // 2, w // 2, 60)
                ty = st.slider("Translate Y (px)", -h // 2, h // 2, 40)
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