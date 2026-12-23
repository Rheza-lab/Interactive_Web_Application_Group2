from pathlib import Path
from urllib.parse import unquote_plus
import streamlit as st
import streamlit.components.v1 as components

from modules import overview, practice, transformations, vectors
from utils.glossary import render_glossary_popover
from utils.i18n import get_lang, init_lang, set_lang, t

st.set_page_config(
    page_title="Linear Algebra Lab — Group 2",
    layout="wide",
    initial_sidebar_state="collapsed",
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

st.markdown(
    """
    <style>
    /* Saat di-scroll: ubah navbar mengambang menjadi kotak penuh menempel di atas */
    div[data-testid="stHorizontalBlock"].nav-scrolled {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 !important;
        transform: none !important;
        border-radius: 0 !important;
        border-top: none !important;
        border-left: none !important;
        border-right: none !important;
        border-bottom: 1px solid #e2e8f0 !important;
        background: rgba(255, 255, 255, 0.98) !important;
        backdrop-filter: blur(8px) !important;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06) !important;
        padding: 10px 24px !important;
        z-index: 99999 !important;
        transition: all 0.2s ease !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Perkecil jarak header ke konten atas di Vector Operations & Geometric Transformations */
    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker),
    .main .block-container:has(.workspace-mode-marker) {
        padding-top: 1.5rem !important;
    }

    /* Hilangkan ruang kosong dari iframe scroll-listener, span marker, & blok nav mobile */
    div[data-testid="stElementContainer"]:has(iframe[height="0"]),
    div[data-testid="stElementContainer"]:has(.workspace-mode-marker),
    div[data-testid="stElementContainer"]:has(style) {
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
    }

    /* Rapatkan gap antar elemen di bagian paling atas halaman workspace */
    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker) div[data-testid="stVerticalBlock"] {
        gap: 0.45rem !important;
    }

    /* Rapikan jarak atas judul & caption Quick Presets */
    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker) h1,
    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker) [data-testid="stCaptionContainer"] {
        margin-top: 0 !important;
        padding-top: 0 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

init_lang()

PAGES = {
    "Overview": (":material/home:", "nav_overview"),
    "Vector Operations": (":material/north_east:", "nav_vectors"),
    "Geometric Transformations": (":material/transform:", "nav_transformations"),
    "Practice Mode": (":material/quiz:", "nav_practice"),
}

# Baca halaman awal dari URL query parameter (?page=...) jika ada
url_page_raw = st.query_params.get("page")
url_page = unquote_plus(str(url_page_raw)).strip() if url_page_raw else None

if "page_url_loaded" not in st.session_state:
    if url_page in PAGES:
        st.session_state["page"] = url_page
    else:
        st.session_state["page"] = "Overview"
    st.session_state["page_url_loaded"] = True
elif "page" not in st.session_state or st.session_state["page"] not in PAGES:
    st.session_state["page"] = url_page if url_page in PAGES else "Overview"

with st.container():
    # Desktop & Tablet: tambah 1 kolom di kanan untuk toggle EN / ID
    brand_col, spacer_col, n1, n2, n3, n4, lang_col = st.columns(
        [1.55, 0.2, 0.85, 1.15, 1.4, 1.0, 0.72],
        vertical_alignment="center",
    )

    with brand_col:
        st.markdown(
            '<div class="top-brand desktop-nav-marker">Linear Algebra <span>Lab</span></div>',
            unsafe_allow_html=True,
        )

    for col, (page_key, (page_icon, label_key)) in zip([n1, n2, n3, n4], PAGES.items()):
        with col:
            is_active = st.session_state["page"] == page_key
            if st.button(
                t(label_key),
                icon=page_icon,
                type="primary" if is_active else "secondary",
                use_container_width=True,
                key=f"topnav_{page_key}",
            ):
                st.session_state["page"] = page_key
                st.query_params["page"] = page_key
                st.rerun()

    with lang_col:
        active_lang = get_lang()
        next_lang = "id" if active_lang == "en" else "en"

        if active_lang == "id":
            flag_svg = (
                "data:image/svg+xml;utf8,"
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 18 12'>"
                "<rect width='18' height='6' fill='%23E70011'/>"
                "<rect y='6' width='18' height='6' fill='%23FFFFFF'/>"
                "</svg>"
            )
        else:
            flag_svg = (
                "data:image/svg+xml;utf8,"
                "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 30'>"
                "<clipPath id='s'><path d='M0,0 v30 h60 v-30 z'/></clipPath>"
                "<path d='M0,0 v30 h60 v-30 z' fill='%23012169'/>"
                "<path d='M0,0 L60,30 M60,0 L0,30' stroke='%23fff' stroke-width='6'/>"
                "<path d='M0,0 L60,30 M60,0 L0,30' clip-path='url(%23s)' stroke='%23C8102E' stroke-width='4'/>"
                "<path d='M30,0 v30 M0,15 h60' stroke='%23fff' stroke-width='10'/>"
                "<path d='M30,0 v30 M0,15 h60' stroke='%23C8102E' stroke-width='6'/>"
                "</svg>"
            )

        st.markdown(
            f"""
            <style>
            .st-key-lang_toggle_desktop button::before {{
                content: "";
                display: inline-block;
                width: 18px;
                height: 12px;
                margin-right: 6px;
                vertical-align: middle;
                border-radius: 2px;
                border: 1px solid rgba(15, 23, 42, 0.15);
                background-image: url("{flag_svg}");
                background-size: cover;
                background-position: center;
                flex-shrink: 0;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            active_lang.upper(),
            help="Switch language / Ganti bahasa (EN / ID)",
            use_container_width=True,
            key="lang_toggle_desktop",
        ):
            set_lang(next_lang)
            st.rerun()

    # Mobile saja (<= 768px): 1 baris Brand + More popover
    m_brand, m_more = st.columns([2.4, 1], vertical_alignment="center")

    with m_brand:
        st.markdown(
            '<div class="top-brand-mobile mobile-nav-marker">Linear Algebra <span>Lab</span></div>',
            unsafe_allow_html=True,
        )

    with m_more:
        with st.popover(t("nav_more")):
            for page_key, (page_icon, label_key) in PAGES.items():
                is_active = st.session_state["page"] == page_key
                if st.button(
                    t(label_key),
                    icon=page_icon,
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    key=f"mob_more_{page_key}",
                ):
                    st.session_state["page"] = page_key
                    st.query_params["page"] = page_key
                    st.rerun()
            st.divider()
            active_lang = get_lang()
            next_lang = "id" if active_lang == "en" else "en"
            if st.button(
                "Bahasa: Indonesia" if active_lang == "en" else "Language: English",
                use_container_width=True,
                key="lang_toggle_mobile",
            ):
                set_lang(next_lang)
                st.rerun()

current_page = st.session_state["page"]
components.html(
    """
    <script>
      (function () {
        const doc = window.parent.document;

        function getNav() {
          const isMobile = window.parent.innerWidth <= 768;
          const selector = isMobile ? '.mobile-nav-marker' : '.desktop-nav-marker';
          return Array.from(
            doc.querySelectorAll('div[data-testid="stHorizontalBlock"]')
          ).find((el) => el.querySelector(selector));
        }

        function getScrollTop(target) {
          const candidates = [
            target && typeof target.scrollTop === 'number' ? target.scrollTop : 0,
            doc.querySelector('section[data-testid="stMain"]')?.scrollTop || 0,
            doc.querySelector('[data-testid="stAppViewContainer"]')?.scrollTop || 0,
            doc.querySelector('section.main')?.scrollTop || 0,
            window.parent.scrollY || 0,
            doc.documentElement?.scrollTop || 0,
            doc.body?.scrollTop || 0,
          ];
          return Math.max(...candidates);
        }

        function updateNav(e) {
          const scrolled = getScrollTop(e?.target) > 20;
          const allNavs = Array.from(
            doc.querySelectorAll('div[data-testid="stHorizontalBlock"]')
          ).filter((el) => el.querySelector('.desktop-nav-marker, .mobile-nav-marker'));

          allNavs.forEach((nav) => {
            nav.classList.toggle('nav-scrolled', scrolled);
          });
        }

        if (window.parent.__navScrollHandler) {
          doc.removeEventListener('scroll', window.parent.__navScrollHandler, true);
          window.parent.removeEventListener('scroll', window.parent.__navScrollHandler);
          window.parent.removeEventListener('resize', window.parent.__navScrollHandler);
        }

        window.parent.__navScrollHandler = updateNav;
        doc.addEventListener('scroll', updateNav, { capture: true, passive: true });
        window.parent.addEventListener('scroll', updateNav, { passive: true });
        window.parent.addEventListener('resize', updateNav, { passive: true });
        updateNav();
        setTimeout(updateNav, 150);
      })();
    </script>
    """,
    height=0,
)

if current_page != "Overview":
    st.markdown('<span class="workspace-mode-marker"></span>', unsafe_allow_html=True)
if current_page == "Overview":
    overview.render()
elif current_page == "Vector Operations":
    vectors.render()
elif current_page == "Geometric Transformations":
    transformations.render()
elif current_page == "Practice Mode":
    practice.render()

st.divider()
_, gloss_col = st.columns([4, 1.3])
with gloss_col:
    render_glossary_popover()

st.markdown(
    f"""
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
            <strong>Linear Algebra Lab — Group 2</strong> · {t("footer_sub")}
        </div>
        <div>
            {t("footer_built")} ·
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