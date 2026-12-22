import base64
import os
import re
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Linear Algebra Lab — Group 2",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Remove Streamlit chrome so index.html fills the screen
st.markdown(
    """
    <style>
        #MainMenu, header, footer { visibility: hidden; height: 0; }
        .block-container { padding: 0 !important; max-width: 100% !important; }
        iframe { display: block; border: none; }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def img_to_data_uri(base_name: str) -> str | None:
    """Find an image by base name in the repo root or assets/ across .jpg, .jpeg, and .png."""
    target = base_name.lower()
    for folder in (BASE_DIR, os.path.join(BASE_DIR, "assets")):
        if not os.path.isdir(folder):
            continue
        for fname in os.listdir(folder):
            name, ext = os.path.splitext(fname)
            if name.lower() == target and ext.lower() in (".jpg", ".jpeg", ".png"):
                path = os.path.join(folder, fname)
                mime = "image/png" if ext.lower() == ".png" else "image/jpeg"
                with open(path, "rb") as img_file:
                    encoded = base64.b64encode(img_file.read()).decode("utf-8")
                return f"data:{mime};base64,{encoded}"
    return None


html_path = os.path.join(BASE_DIR, "index.html")
with open(html_path, "r", encoding="utf-8") as f:
    html_code = f.read()

# 1. Inject President University logo (checks logo_pu.jpg / .jpeg / .png)
logo_uri = img_to_data_uri("logo_pu")
if logo_uri:
    logo_html = (
        f'<img src="{logo_uri}" alt="President University" '
        'style="width:74px; margin-bottom:10px; display:block;">\n  '
        '<div class="brand-title">President University</div>'
    )
    html_code = re.sub(
        r'<div\s+class="brand-title">\s*President University\s*</div>',
        logo_html,
        html_code,
        count=1,
    )

# 2. Replace initials placeholders with real member photos
member_photos = {
    "AA": "affan",
    "KA": "kevin",
    "RR": "rheza",
    "YH": "yuanchao",
}

for initials, base_name in member_photos.items():
    uri = img_to_data_uri(base_name)
    if uri:
        photo_html = (
            f'<img src="{uri}" alt="{base_name}" '
            'style="width:100%; aspect-ratio:3/4; object-fit:cover; '
            'border-radius:4px; border:1px solid #dde2e7; display:block;">'
        )
        html_code = re.sub(
            rf'<div[^>]*class="[^"]*avatar[^"]*"[^>]*>\s*{initials}\s*</div>',
            photo_html,
            html_code,
            count=1,
        )

components.html(html_code, height=950, scrolling=True)