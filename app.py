from pathlib import Path
import streamlit as st

from modules import overview, transformations, vectors

st.set_page_config(
    page_title="Linear Algebra Lab — Group 2",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent


def load_css() -> None:
    css_path = BASE_DIR / "assets" / "style.css"
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


load_css()


PAGES = [
    "Overview",
    "Vector Operations",
    "Geometric Transformations",
]

if "page" not in st.session_state or st.session_state["page"] not in PAGES:
    st.session_state["page"] = "Overview"


with st.sidebar:
    st.markdown("### Linear Algebra Lab")
    st.caption("Group 2 · President University")
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    selected_page = st.radio(
        "Navigation",
        options=PAGES,
        index=PAGES.index(st.session_state["page"]),
        label_visibility="collapsed",
    )

    if selected_page != st.session_state["page"]:
        st.session_state["page"] = selected_page
        st.rerun()

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.caption("Interactive 2D/3D Vectors & Matrix Transformations")


current_page = st.session_state["page"]

if current_page == "Overview":
    overview.render()
elif current_page == "Vector Operations":
    vectors.render()
elif current_page == "Geometric Transformations":
    transformations.render()

st.markdown(
    """
    <div style="
        margin-top: 48px;
        padding-top: 16px;
        border-top: 1px solid #e2e8f0;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.85rem;
        color: #64748b;
    ">
        <div>
            <strong>Linear Algebra Lab — Group 2</strong> · Industrial Engineering, President University
        </div>
        <div>
            Built with Streamlit ·
            <a href="https://github.com/Rheza-lab/Interactive_Web_Application_Group2"
               target="_blank"
               style="color: #1d4ed8; text-decoration: none; font-weight: 500;">
                GitHub Repository
            </a>
            · © 2026
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)