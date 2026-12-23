from urllib.parse import urlencode
import streamlit as st

APP_BASE_URL = "https://vector-matrix-lab-group2-class4.streamlit.app/"


def load_shared_params(defaults: dict) -> dict:
    """Read URL query parameters if present, otherwise return defaults."""
    result = {}
    qp = st.query_params

    for key, default_val in defaults.items():
        if key not in qp:
            result[key] = default_val
            continue

        raw_val = qp.get(key)
        try:
            if isinstance(default_val, bool):
                result[key] = str(raw_val).lower() in ("1", "true", "yes")
            elif isinstance(default_val, int):
                result[key] = int(float(raw_val))
            elif isinstance(default_val, float):
                result[key] = float(raw_val)
            else:
                result[key] = str(raw_val)
        except (ValueError, TypeError):
            result[key] = default_val

    return result


def build_share_url(params: dict, base_url: str = APP_BASE_URL) -> str:
    """Build a full URL with clean query parameters."""
    clean_params = {}
    for k, v in params.items():
        if v is None:
            continue
        if isinstance(v, float):
            clean_params[k] = round(v, 4)
        else:
            clean_params[k] = v

    query_str = urlencode(clean_params)
    base = base_url.rstrip("/")
    return f"{base}/?{query_str}" if query_str else base


def render_share_button(
    params: dict,
    base_url: str = APP_BASE_URL,
    key_suffix: str = "default",
) -> None:
    """Render a compact expander containing a copy-ready shareable link."""
    lang = st.session_state.get("lang") or st.query_params.get("lang", "en")
    is_id = str(lang).lower() == "id"

    title_text = (
        "Tautan Berbagi (Bagikan perhitungan ini)"
        if is_id
        else "Shareable Link (Share this calculation)"
    )
    caption_text = (
        "Klik ikon salin di pojok kanan atas untuk membagikan tautan dengan input yang sama:"
        if is_id
        else "Click the copy icon at the top-right corner to share this link with the same inputs:"
    )
    btn_text = "Perbarui URL browser" if is_id else "Update browser URL"
    success_text = "URL browser berhasil diperbarui!" if is_id else "Browser URL updated!"

    # Sertakan bahasa aktif agar tautan yang dibagikan ikut membuka bahasa yang sama
    share_params = {"lang": "id" if is_id else "en", **params}

    with st.expander(title_text):
        st.caption(caption_text)
        share_url = build_share_url(share_params, base_url=base_url)
        st.code(share_url, language=None, wrap_lines=True)

        if st.button(btn_text, key=f"btn_share_{key_suffix}", use_container_width=True):
            for k, v in share_params.items():
                if isinstance(v, float):
                    st.query_params[k] = str(round(v, 4))
                elif v is not None:
                    st.query_params[k] = str(v)
            st.success(success_text)