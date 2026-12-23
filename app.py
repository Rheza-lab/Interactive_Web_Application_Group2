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

    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker),
    .main .block-container:has(.workspace-mode-marker) {
        padding-top: 1.5rem !important;
    }

    div[data-testid="stElementContainer"]:has(iframe[height="0"]),
    div[data-testid="stElementContainer"]:has(.workspace-mode-marker),
    div[data-testid="stElementContainer"]:has(style) {
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
    }

    div[data-testid="stMainBlockContainer"]:has(.workspace-mode-marker) div[data-testid="stVerticalBlock"] {
        gap: 0.45rem !important;
    }

    div[data-testid="stDialog"] > div[role="dialog"],
    div[data-baseweb="modal"] > div[role="dialog"] {
        border-radius: 20px !important;
        box-shadow: 0 24px 60px rgba(15, 23, 42, 0.28) !important;
        border: 1px solid rgba(226, 232, 240, 0.9) !important;
        overflow: hidden !important;
    }

    div[data-testid="stDialog"]::backdrop,
    div[data-testid="stDialog"] > div:first-child:not([role="dialog"]),
    div[data-baseweb="modal"] > div:first-child {
        background-color: rgba(15, 23, 42, 0.45) !important;
        backdrop-filter: blur(10px) !important;
        -webkit-backdrop-filter: blur(10px) !important;
    }

    .welcome-hero {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        color: #ffffff;
        padding: 20px 22px;
        border-radius: 14px;
        margin-bottom: 14px;
    }
    .welcome-badge {
        display: inline-block;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .welcome-title {
        font-size: 1.35rem;
        font-weight: 800;
        line-height: 1.25;
        margin: 0 0 6px 0;
        color: #ffffff;
    }
    .welcome-sub {
        font-size: 0.87rem;
        line-height: 1.45;
        color: rgba(255, 255, 255, 0.9);
        margin: 0;
    }
    .welcome-card {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 10px 12px;
        margin-bottom: 8px;
    }
    .welcome-icon {
        width: 34px;
        height: 34px;
        border-radius: 9px;
        background: #dbeafe;
        color: #1d4ed8;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        flex-shrink: 0;
        font-weight: 700;
    }
    .welcome-card-title {
        font-size: 0.88rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0 0 2px 0;
    }
    .welcome-card-desc {
        font-size: 0.8rem;
        color: #475569;
        margin: 0;
        line-height: 1.35;
    }
    .welcome-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin: 10px 0 4px 0;
    }
    .welcome-chip {
        font-size: 0.72rem;
        font-weight: 600;
        color: #1e40af;
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        padding: 3px 9px;
        border-radius: 999px;
    }
    @media (max-width: 640px) {
        div[data-testid="stDialog"] > div[role="dialog"],
        div[data-baseweb="modal"] > div[role="dialog"] {
            width: 94vw !important;
            max-width: 94vw !important;
            max-height: 90dvh !important;
            margin: 0 auto !important;
            border-radius: 16px !important;
        }
        div[data-testid="stDialog"] div[data-testid="stHorizontalBlock"],
        div[data-baseweb="modal"] div[data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            gap: 6px !important;
        }
        div[data-testid="stDialog"] div[data-testid="stHorizontalBlock"] > div:first-child,
        div[data-baseweb="modal"] div[data-testid="stHorizontalBlock"] > div:first-child {
            flex: 1 1 auto !important;
            min-width: 0 !important;
        }
        div[data-testid="stDialog"] div[data-testid="stHorizontalBlock"] > div:nth-child(2),
        div[data-testid="stDialog"] div[data-testid="stHorizontalBlock"] > div:nth-child(3),
        div[data-baseweb="modal"] div[data-testid="stHorizontalBlock"] > div:nth-child(2),
        div[data-baseweb="modal"] div[data-testid="stHorizontalBlock"] > div:nth-child(3) {
            flex: 0 0 72px !important;
            width: 72px !important;
            min-width: 72px !important;
        }
        div[data-testid="stDialog"] div[data-testid="stHorizontalBlock"] button,
        div[data-baseweb="modal"] div[data-testid="stHorizontalBlock"] button {
            padding-left: 8px !important;
            padding-right: 8px !important;
            white-space: nowrap !important;
        }
        .welcome-hero {
            padding: 14px 16px;
            margin-bottom: 10px;
        }
        .welcome-title {
            font-size: 1.12rem;
        }
        .welcome-sub {
            font-size: 0.8rem;
        }
        .welcome-card {
            padding: 8px 10px;
            margin-bottom: 6px;
            gap: 10px;
        }
        .welcome-icon {
            width: 30px;
            height: 30px;
            font-size: 0.9rem;
        }
        .welcome-card-desc {
            font-size: 0.76rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

init_lang()

if "welcome_default_lang_set" not in st.session_state:
    if "lang" not in st.query_params:
        set_lang("en")
    st.session_state["welcome_default_lang_set"] = True


def _close_welcome() -> None:
    st.session_state["welcome_open"] = False


@st.dialog(" ", width="small", on_dismiss=_close_welcome)
def show_welcome_dialog() -> None:
    active_lang = get_lang()
    is_id = active_lang == "id"

    _, lang_col1, lang_col2 = st.columns([2.1, 0.75, 0.75], gap="small")
    with lang_col1:
        if st.button(
            "EN",
            type="primary" if not is_id else "secondary",
            use_container_width=True,
            key="welcome_lang_en",
        ):
            set_lang("en")
            st.session_state["welcome_open"] = True
            st.rerun()
    with lang_col2:
        if st.button(
            "ID",
            type="primary" if is_id else "secondary",
            use_container_width=True,
            key="welcome_lang_id",
        ):
            set_lang("id")
            st.session_state["welcome_open"] = True
            st.rerun()

    if is_id:
        hero_badge = "LINEAR ALGEBRA LAB · GROUP 2"
        hero_title = "Eksplorasi Aljabar Linear Secara Interaktif"
        hero_sub = (
            "Hitung, visualisasikan, dan pahami vektor 2D/3D serta transformasi "
            "matriks 2×2 dalam satu tempat."
        )
        cards = [
            ("↗", "Operasi Vektor", "Penjumlahan, dot/cross product 3D, sudut, dan proyeksi vektor."),
            ("⬡", "Transformasi Geometri", "Uji rotasi, skala, refleksi, shearing, dan translasi pada gambar."),
            ("?", "Mode Latihan", "Kuis per topik atau campuran dengan hint dan pembahasan langkah."),
        ]
        chips = ["Salin LaTeX", "Ekspor PDF/JSON/CSV", "Glosarium", "Bagikan Tautan"]
        footer = "Dibuat oleh Group 2 · President University"
        btn_label = "Mulai Eksplorasi"
    else:
        hero_badge = "LINEAR ALGEBRA LAB · GROUP 2"
        hero_title = "Explore Linear Algebra Interactively"
        hero_sub = (
            "Compute, visualize, and master 2D/3D vectors and 2×2 matrix "
            "transformations in one clean workspace."
        )
        cards = [
            ("↗", "Vector Operations", "Addition, 3D dot/cross product, angles, and projections."),
            ("⬡", "Geometric Transformations", "Test rotation, scaling, reflection, shearing, and translation."),
            ("?", "Practice Mode", "Topic or mixed quizzes with hints and step-by-step solutions."),
        ]
        chips = ["Copy LaTeX", "PDF/JSON/CSV Export", "Glossary", "Share Link"]
        footer = "Built by Group 2 · President University"
        btn_label = "Get Started"

    cards_html = "".join(
        f"""
        <div class="welcome-card">
            <div class="welcome-icon">{icon}</div>
            <div>
                <p class="welcome-card-title">{title}</p>
                <p class="welcome-card-desc">{desc}</p>
            </div>
        </div>
        """
        for icon, title, desc in cards
    )
    chips_html = "".join(f'<span class="welcome-chip">{c}</span>' for c in chips)

    st.markdown(
        f"""
        <div class="welcome-hero">
            <span class="welcome-badge">{hero_badge}</span>
            <p class="welcome-title">{hero_title}</p>
            <p class="welcome-sub">{hero_sub}</p>
        </div>
        {cards_html}
        <div class="welcome-chips">{chips_html}</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<p style='text-align:center;font-size:0.75rem;color:#64748b;margin:8px 0 10px 0;'>{footer}</p>",
        unsafe_allow_html=True,
    )

    if st.button(btn_label, type="primary", use_container_width=True, key="welcome_start_btn"):
        st.session_state["welcome_open"] = False
        st.rerun()


if "welcome_open" not in st.session_state:
    qp_keys = set(st.query_params.keys())
    qp_page = unquote_plus(str(st.query_params.get("page", "Overview"))).strip()
    is_shared_link = bool(qp_keys - {"lang", "page"}) or (
        "page" in qp_keys and qp_page != "Overview"
    )
    st.session_state["welcome_open"] = not is_shared_link

if st.session_state["welcome_open"]:
    show_welcome_dialog()

PAGES = {
    "Overview": (":material/home:", "nav_overview"),
    "Vector Operations": (":material/north_east:", "nav_vectors"),
    "Geometric Transformations": (":material/transform:", "nav_transformations"),
    "Practice Mode": (":material/quiz:", "nav_practice"),
}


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
                "Language: English" if active_lang == "en" else "Bahasa: Indonesia",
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