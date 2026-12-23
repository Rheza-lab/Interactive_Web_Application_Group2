import os
import cv2
import numpy as np
import streamlit as st
from PIL import Image
from utils.explanations import (
    explain_transformation_2d,
    get_transformation_notes,
    render_step_by_step,
)
from utils.i18n import get_lang
from utils.share_link import load_shared_params, render_share_button

APP_BASE_URL = "https://vector-matrix-lab-group2-class4.streamlit.app/"

TRANSFORM_LABELS_ID = {
    "Rotation": "Rotasi",
    "Scaling": "Skala (Scaling)",
    "Reflection": "Refleksi",
    "Shearing": "Geser (Shearing)",
    "Translation": "Translasi",
}

PRESET_LABELS_ID = {
    "90° Rotation": "Rotasi 90°",
    "Horizontal Shear": "Geser Horizontal",
    "Scale 1.5×": "Skala 1.5×",
    "Mirror Y-axis": "Cermin Sumbu-Y",
    "Reset (Identity)": "Reset (Identitas)",
}

AXIS_LABELS_ID = {
    "X-axis (Vertical Flip)": "Sumbu-X (Balik Vertikal)",
    "Y-axis (Horizontal Flip)": "Sumbu-Y (Balik Horizontal)",
    "Origin": "Titik Asal (Origin)",
}


def _transform_label(name: str, is_id: bool) -> str:
    return TRANSFORM_LABELS_ID.get(name, name) if is_id else name


def _preset_label(name: str, is_id: bool) -> str:
    return PRESET_LABELS_ID.get(name, name) if is_id else name


def _axis_label(axis: str, is_id: bool) -> str:
    return AXIS_LABELS_ID.get(axis, axis) if is_id else axis


def _load_default_image():
    for fname in ("Sample_Image.webp", "sample_image1.png", "sample_image.png"):
        sample_path = os.path.join("assets", fname)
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

def _corner_coordinates(w: int, h: int, transform: str, matrix_2x2, tx: float = 0.0, ty: float = 0.0):
    hw, hh = w / 2.0, h / 2.0
    corners = [
        ("Bottom-left", -hw, -hh),
        ("Bottom-right", hw, -hh),
        ("Top-right", hw, hh),
        ("Top-left", -hw, hh),
    ]
    rows = []
    for name, x, y in corners:
        if transform == "Translation":
            xp, yp = x + tx, y + ty
        elif matrix_2x2 is not None:
            vec = matrix_2x2 @ np.array([x, y])
            xp, yp = float(vec[0]), float(vec[1])
        else:
            xp, yp = x, y
        rows.append({
            "Corner": name,
            "Original (x, y)": f"({x:.1f}, {y:.1f})",
            "Transformed (x', y')": f"({xp:.2f}, {yp:.2f})",
        })
    return rows

def render():
    is_id = get_lang() == "id"

    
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

    st.title("Transformasi Geometri" if is_id else "Geometric Transformations")

    st.caption("Preset Cepat" if is_id else "Quick Presets")
    preset_names = list(TRANSFORM_PRESETS.keys())

    st.pills(
        "Preset Cepat" if is_id else "Quick Presets",
        options=preset_names,
        format_func=lambda x: _preset_label(x, is_id),
        label_visibility="collapsed",
        key="tf_preset_pills",
        on_change=_apply_transform_preset_from_select,
        args=("tf_preset_pills",),
    )

    left, right = st.columns([1, 1.4], gap="large")

    with left:
        with st.container(border=True):
            uploaded = st.file_uploader(
                "Unggah Gambar" if is_id else "Upload Image",
                type=["png", "jpg", "jpeg"],
            )
            img_pil = Image.open(uploaded).convert("RGB") if uploaded else _load_default_image()
            img_np = np.array(img_pil)
            h, w = img_np.shape[:2]

            transform = st.selectbox(
                "Pilih Transformasi" if is_id else "Select Transformation",
                ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"],
                format_func=lambda x: _transform_label(x, is_id),
                key="tr_type",
            )

            border_val = (240, 244, 249)
            transformed = img_np.copy()
            latex_matrix = ""
            param_text = ""
            matrix_2x2 = None

            if transform == "Rotation":
                angle = st.slider(
                    "Sudut Rotasi (derajat)" if is_id else "Rotation Angle (degrees)",
                    -180,
                    180,
                    45,
                    key="tr_angle",
                )
                rad = np.radians(angle)
                c, s = np.cos(rad), np.sin(rad)
                M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"Sudut (θ) = {angle}°" if is_id else f"Angle (θ) = {angle}°"
                matrix_2x2 = np.array([[c, -s], [s, c]])
                latex_matrix = (
                    rf"R = \begin{{bmatrix}} {c:.2f} & {-s:.2f} \\ "
                    rf"{s:.2f} & {c:.2f} \end{{bmatrix}}"
                )

            elif transform == "Scaling":
                sx = st.slider("Skala X (sx)" if is_id else "Scale X (sx)", 0.2, 2.5, 1.2, 0.1, key="tr_sx")
                sy = st.slider("Skala Y (sy)" if is_id else "Scale Y (sy)", 0.2, 2.5, 1.0, 0.1, key="tr_sy")
                M = np.float32([[sx, 0, 0], [0, sy, 0]])
                new_w, new_h = max(1, int(w * sx)), max(1, int(h * sy))
                transformed = cv2.resize(img_np, (new_w, new_h))
                param_text = f"sx = {sx:.1f}, sy = {sy:.1f}"
                matrix_2x2 = np.array([[sx, 0.0], [0.0, sy]])
                latex_matrix = rf"S = \begin{{bmatrix}} {sx:.2f} & 0 \\ 0 & {sy:.2f} \end{{bmatrix}}"

            elif transform == "Reflection":
                axis = st.radio(
                    "Sumbu Refleksi" if is_id else "Reflection Axis",
                    ["X-axis (Vertical Flip)", "Y-axis (Horizontal Flip)", "Origin"],
                    format_func=lambda x: _axis_label(x, is_id),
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
                axis_display = _axis_label(axis, is_id)
                param_text = f"Sumbu = {axis_display}" if is_id else f"Axis = {axis_display}"

            elif transform == "Shearing":
                shx = st.slider("Geser X (shx)" if is_id else "Shear X (shx)", -1.0, 1.0, 0.3, 0.05, key="tr_shx")
                shy = st.slider("Geser Y (shy)" if is_id else "Shear Y (shy)", -1.0, 1.0, 0.0, 0.05, key="tr_shy")
                M = np.float32([[1, shx, 0], [shy, 1, 0]])
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"shx = {shx:.2f}, shy = {shy:.2f}"
                matrix_2x2 = np.array([[1.0, shx], [shy, 1.0]])
                latex_matrix = rf"Sh = \begin{{bmatrix}} 1 & {shx:.2f} \\ {shy:.2f} & 1 \end{{bmatrix}}"

            elif transform == "Translation":
                tx = st.slider("Translasi X (px)" if is_id else "Translate X (px)", -w // 2, w // 2, 60, key="tr_tx")
                ty = st.slider("Translasi Y (px)" if is_id else "Translate Y (px)", -h // 2, h // 2, 40, key="tr_ty")
                M = np.float32([[1, 0, tx], [0, 1, ty]])
                transformed = cv2.warpAffine(img_np, M, (w, h), borderValue=border_val)
                param_text = f"tx = {tx} px, ty = {ty} px"
                latex_matrix = (
                    rf"T = \begin{{bmatrix}} 1 & 0 & {tx} \\ "
                    rf"0 & 1 & {ty} \\ 0 & 0 & 1 \end{{bmatrix}}"
                )

            st.divider()
            st.markdown("**Representasi Matematis**" if is_id else "**Mathematical Representation**")
            st.write(param_text)
            st.latex(latex_matrix)
            tx_val = tx if transform == "Translation" else 0.0
            ty_val = ty if transform == "Translation" else 0.0
            if matrix_2x2 is not None:
                m_homog = np.eye(3)
                m_homog[:2, :2] = matrix_2x2
                if transform == "Translation":
                    m_homog[0, 2] = tx_val
                    m_homog[1, 2] = ty_val
                st.markdown(
                    "**Matriks Homogen 3×3 & Koordinat Sudut**"
                    if is_id
                    else "**3×3 Homogeneous Matrix & Corners**"
                )
                st.latex(
                    rf"M_{{\text{{homog}}}} = \begin{{bmatrix}} "
                    rf"{m_homog[0,0]:.3f} & {m_homog[0,1]:.3f} & {m_homog[0,2]:.1f} \\ "
                    rf"{m_homog[1,0]:.3f} & {m_homog[1,1]:.3f} & {m_homog[1,2]:.1f} \\ "
                    rf"0 & 0 & 1 \end{{bmatrix}}"
                )
                st.dataframe(
                    _corner_coordinates(w, h, transform, matrix_2x2, tx_val, ty_val),
                    use_container_width=True,
                    hide_index=True,
                )
                st.caption(
                    "Koordinat terpusat (sumbu-Y ke atas); untuk Scaling hasil resize, ini estimasi matematis."
                    if is_id
                    else "Centered coordinates (Y-up); for resized Scaling, this is a mathematical estimate."
                )
                notes = get_transformation_notes("id" if is_id else "en")
                with st.expander(
                    "Catatan Koordinat Homogen & Pemetaan"
                    if is_id
                    else "Homogeneous Coordinates & Mapping Notes"
                ):
                    st.markdown(f"- **Homogeneous:** {notes['homogeneous']}")
                    st.markdown(f"- **Angle:** {notes['angle_convention']}")
                    st.markdown(f"- **Mapping:** {notes['inverse_mapping']}")

    with right:
        with st.container(border=True):
            st.subheader("Perbandingan Gambar" if is_id else "Image Comparison")
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                st.markdown("**Gambar Asli**" if is_id else "**Original Image**")
                st.image(img_np, use_container_width=True)
            with c2:
                tr_display = _transform_label(transform, is_id)
                st.markdown(f"**Hasil ({tr_display})**" if is_id else f"**Transformed ({transform})**")
                st.image(transformed, use_container_width=True)
            st.caption(
                f"Resolusi asli: {w} × {h} px"
                if is_id
                else f"Original resolution: {w} × {h} px"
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

    if matrix_2x2 is not None:
        step_data = explain_transformation_2d(matrix_2x2)
        tf_inputs = {
            "Transformation": transform,
            "Resolution": f"{w}x{h}",
            "Matrix": np.round(matrix_2x2, 4).tolist(),
        }
        render_step_by_step(
            step_data,
            inputs=tf_inputs,
            key_prefix=f"tf_{transform.lower()}",
            share_params=share_params,
            share_base_url=APP_BASE_URL,
        )
    else:
        with st.container(border=True):
            st.markdown(
                "**Lebih lanjut** — Perhitungan Lanjutan & Ekspor"
                if is_id
                else "**Go further** — Extended Calculations & Exports"
            )
            tx_info = share_params.get("tr_tx", 0)
            ty_info = share_params.get("tr_ty", 0)
            st.info(
                (
                    f"Translasi menggeser setiap piksel sebesar **({tx_info}, {ty_info}) px** "
                    "tanpa mengubah bentuk, ukuran, atau orientasi gambar."
                )
                if is_id
                else (
                    f"Translation shifts every pixel by **({tx_info}, {ty_info}) px** "
                    "without changing the shape, size, or orientation of the image."
                )
            )
            render_share_button(
                params=share_params,
                base_url=APP_BASE_URL,
                key_suffix=f"tf_{transform.lower()}",
            )