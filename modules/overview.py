import numpy as np
import plotly.graph_objects as go
import streamlit as st
from utils.i18n import get_lang


def _hero_wave_vector_plot() -> go.Figure:
    
    t = np.linspace(0, 2 * np.pi, 180)
    fig = go.Figure()

    
    for phase, alpha in zip([0.0, 0.35, 0.7, 1.05], [1.0, 0.45, 0.25, 0.14]):
        y = np.sin(t + phase) * 1.4
        fig.add_trace(
            go.Scatter(
                x=t,
                y=y,
                mode="lines",
                line=dict(color=f"rgba(26, 115, 232, {alpha})", width=3 if phase == 0 else 2),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    
    fig.add_trace(
        go.Scatter(
            x=[0, 2.2],
            y=[0, 1.15],
            mode="lines+markers+text",
            line=dict(color="#15803d", width=3.5),
            marker=dict(size=[5, 11], color="#15803d"),
            text=["", "v(2.2, 1.15)"],
            textposition="top right",
            hovertemplate="Vector v: (2.2, 1.15)<extra></extra>",
            showlegend=False,
        )
    )

    fig.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        xaxis=dict(range=[-0.4, 6.6], zeroline=True, zerolinecolor="#64748B", gridcolor="#E2E8F0", showticklabels=False),
        yaxis=dict(range=[-2.1, 2.1], zeroline=True, zerolinecolor="#64748B", gridcolor="#E2E8F0", showticklabels=False),
    )
    return fig


def _showcase_vector_plot(angle_deg: int) -> go.Figure:
    
    theta = np.radians(angle_deg)
    a = np.array([2.4, 1.4])
    b = np.array([2.2 * np.cos(theta), 2.2 * np.sin(theta)])
    res = a + b

    fig = go.Figure()
    items = [
        ("A", a, "#1A73E8", "solid"),
        ("B", b, "#15803D", "solid"),
        ("A + B", res, "#DC2626", "dash"),
    ]
    for name, vec, color, dash in items:
        fig.add_trace(
            go.Scatter(
                x=[0, vec[0]],
                y=[0, vec[1]],
                mode="lines+markers+text",
                line=dict(color=color, width=3.2, dash=dash),
                marker=dict(size=[5, 10]),
                text=["", name],
                textposition="top center",
                hovertemplate=f"{name}: ({vec[0]:.2f}, {vec[1]:.2f})<extra></extra>",
                showlegend=False,
            )
        )

    fig.update_layout(
        height=290,
        margin=dict(l=12, r=12, t=12, b=12),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        xaxis=dict(range=[-3.5, 5.2], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", showticklabels=False),
        yaxis=dict(range=[-3.0, 4.2], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", showticklabels=False, scaleanchor="x"),
    )
    return fig


def _showcase_transform_plot(rot_deg: int) -> go.Figure:
    
    pentagon_angles = np.linspace(0, 2 * np.pi, 6)
    base = np.vstack([1.45 * np.cos(pentagon_angles), 1.45 * np.sin(pentagon_angles)])

    fig = go.Figure()
    for i in range(4):
        ang = np.radians(rot_deg + i * 16)
        scale = 0.80 ** i
        rot = scale * np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
        pts = rot @ base
        alpha = 0.24 - i * 0.04
        fig.add_trace(
            go.Scatter(
                x=pts[0],
                y=pts[1],
                mode="lines",
                fill="toself",
                fillcolor=f"rgba(107, 76, 230, {alpha})",
                line=dict(color="#5B21B6" if i == 0 else "#7C3AED", width=2.5 if i == 0 else 1.5),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    fig.update_layout(
        height=290,
        margin=dict(l=12, r=12, t=12, b=12),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        xaxis=dict(range=[-2.0, 2.0], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", showticklabels=False),
        yaxis=dict(range=[-2.0, 2.0], zeroline=True, zerolinecolor="#94A3B8", gridcolor="#E2E8F0", showticklabels=False, scaleanchor="x"),
    )
    return fig


def render():
    is_id = get_lang() == "id"

    
    with st.container():
        st.markdown('<span class="hero-blue-marker"></span>', unsafe_allow_html=True)
        hero_left, hero_right = st.columns([1.1, 1.2], gap="large", vertical_alignment="center")

        with hero_left:
            eyebrow = "Linear Algebra Lab · Kelompok 2" if is_id else "Linear Algebra Lab · Group 2"
            hero_title = (
                "Matematika interaktif,<br>divisualisasikan dengan jelas."
                if is_id
                else "Interactive math,<br>visualized clearly."
            )
            hero_sub = (
                "Jelajahi aritmetika vektor 2D/3D dan transformasi geometri citra berbasis matriks dengan grafik langsung dan notasi LaTeX yang akurat."
                if is_id
                else "Explore 2D/3D vector arithmetic and matrix-based geometric image transformations with live plots and exact LaTeX notation."
            )
            btn_vec = "Buka Lab Vektor" if is_id else "Open Vector Lab"
            btn_trf = "Coba Transformasi" if is_id else "Try Transformations"

            st.markdown(f'<div class="desmos-eyebrow-dark">{eyebrow}</div>', unsafe_allow_html=True)
            st.markdown(f'<h1 class="desmos-hero-title-dark">{hero_title}</h1>', unsafe_allow_html=True)
            st.markdown(f'<p class="desmos-subtitle-dark">{hero_sub}</p>', unsafe_allow_html=True)

            c_btn1, c_btn2 = st.columns([1.15, 1], gap="small")
            with c_btn1:
                if st.button(btn_vec, type="primary", use_container_width=True, key="hero_vec"):
                    st.session_state["page"] = "Vector Operations"
                    st.query_params["page"] = "Vector Operations"
                    st.rerun()
            with c_btn2:
                if st.button(btn_trf, use_container_width=True, key="hero_trf"):
                    st.session_state["page"] = "Geometric Transformations"
                    st.query_params["page"] = "Geometric Transformations"
                    st.rerun()

        with hero_right:
            with st.container(border=True, key="hero_plot_card"):
                if st.button(
                    "",
                    icon=":material/open_in_new:",
                    help="Buka di Operasi Vektor" if is_id else "Open in Vector Operations",
                    key="hero_plot_open",
                ):
                    st.session_state["page"] = "Vector Operations"
                    st.query_params["page"] = "Vector Operations"
                    st.rerun()

                st.plotly_chart(
                    _hero_wave_vector_plot(),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

    st.markdown(
        """
        <div class="hero-wave-wrap" aria-hidden="true">
            <svg viewBox="0 0 1440 120" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M0,78 C160,128 300,32 480,62 C680,96 820,18 1040,56 C1220,88 1340,26 1440,12 L1440,120 L0,120 Z" fill="#ffffff"/>
            </svg>
        </div>
        """,
        unsafe_allow_html=True,
    )

    strip_title = (
        "Jelajahi semua fitur di ruang kerja ini"
        if is_id
        else "Explore all tools in this workspace"
    )
    pills = (
        [
            "Penjumlahan Vektor",
            "Pengurangan",
            "Dot Product",
            "Cross Product (3D)",
            "Proyeksi",
            "Rotasi",
            "Skala",
            "Refleksi",
            "Geser (Shear)",
            "Translasi",
        ]
        if is_id
        else [
            "Vector Addition",
            "Subtraction",
            "Dot Product",
            "Cross Product (3D)",
            "Projection",
            "Rotation",
            "Scaling",
            "Reflection",
            "Shearing",
            "Translation",
        ]
    )
    pills_html = "\n".join(f'<span class="desmos-tool-pill">{p}</span>' for p in pills)

    st.markdown(f'<div class="desmos-strip-title">{strip_title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="desmos-tool-strip">{pills_html}</div>', unsafe_allow_html=True)

    with st.container():
        st.markdown('<span class="band-blue-marker"></span>', unsafe_allow_html=True)
        v_left, v_right = st.columns([1, 1.25], gap="large", vertical_alignment="center")
        with v_left:
            vec_title = (
                "Hitung dan visualisasikan<br>vektor dalam 2D &amp; 3D."
                if is_id
                else "Compute and visualize<br>vectors in 2D &amp; 3D."
            )
            vec_sub = (
                "Hitung penjumlahan, pengurangan, perkalian titik &amp; silang, magnitudo, sudut, dan proyeksi—diperbarui seketika bersama persamaan LaTeX."
                if is_id
                else "Calculate addition, subtraction, dot &amp; cross products, magnitude, angle, and projection—updated instantaneously alongside LaTeX equations."
            )
            st.markdown(f'<h2 class="desmos-section-title">{vec_title}</h2>', unsafe_allow_html=True)
            st.markdown(f'<p class="desmos-subtitle">{vec_sub}</p>', unsafe_allow_html=True)
            demo_vec_angle = st.slider(
                "Coba putar Vektor B (°)" if is_id else "Try rotating Vector B (°)",
                min_value=-180,
                max_value=180,
                value=35,
                step=5,
                key="demo_vec_slider",
            )
            if st.button(
                "Buka Operasi Vektor" if is_id else "Open Vector Operations",
                type="primary",
                key="showcase_vec_btn",
            ):
                st.session_state["page"] = "Vector Operations"
                st.query_params["page"] = "Vector Operations"
                st.rerun()

        with v_right:
            with st.container(border=True):
                st.plotly_chart(_showcase_vector_plot(demo_vec_angle), use_container_width=True, config={"displayModeBar": False})
                vec_cap = (
                    "Geser slider di kiri untuk melihat A + B berubah langsung"
                    if is_id
                    else "Drag the slider on the left to watch A + B update live"
                )
                st.markdown(f'<div class="desmos-plot-caption">{vec_cap}</div>', unsafe_allow_html=True)

        st.markdown("<div style='height: 48px;'></div>", unsafe_allow_html=True)
        t_left, t_right = st.columns([1.25, 1], gap="large", vertical_alignment="center")
        with t_left:
            with st.container(border=True):
                st.plotly_chart(
                    _showcase_transform_plot(st.session_state.get("demo_rot_slider", 18)),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
                trf_cap = (
                    "Pratinjau iteratif matriks rotasi &amp; skala 2×2"
                    if is_id
                    else "Iterative 2×2 rotation &amp; scaling matrix preview"
                )
                st.markdown(f'<div class="desmos-plot-caption">{trf_cap}</div>', unsafe_allow_html=True)

        with t_right:
            trf_title = (
                "Ubah bentuk gambar dengan<br>transformasi matriks 2×2."
                if is_id
                else "Reshape images with<br>2×2 matrix transformations."
            )
            trf_sub = (
                "Unggah gambar PNG atau JPG apa saja dan coba rotasi, skala, refleksi, geser (shear), dan translasi dengan perbandingan berdampingan."
                if is_id
                else "Upload any PNG or JPG image and experiment with rotation, scaling, reflection, shearing, and translation with side-by-side comparisons."
            )
            st.markdown(f'<h2 class="desmos-section-title">{trf_title}</h2>', unsafe_allow_html=True)
            st.markdown(f'<p class="desmos-subtitle">{trf_sub}</p>', unsafe_allow_html=True)
            st.slider(
                "Coba sudut rotasi matriks (°)" if is_id else "Try matrix rotation angle (°)",
                min_value=0,
                max_value=360,
                value=18,
                step=3,
                key="demo_rot_slider",
            )
            if st.button(
                "Buka Transformasi" if is_id else "Open Transformations",
                type="primary",
                key="showcase_trf_btn",
            ):
                st.session_state["page"] = "Geometric Transformations"
                st.query_params["page"] = "Geometric Transformations"
                st.rerun()

    qs_title = "Panduan Cepat &amp; Tim Proyek" if is_id else "Quick Start &amp; Project Team"
    how_title = "Cara Menggunakan Ruang Kerja Ini" if is_id else "How to Use This Workspace"
    team_title = "Tim Proyek — Kelompok 2" if is_id else "Project Team — Group 2"
    checks = (
        [
            "Pilih modul dari menu navigasi di atas atau tombol yang tersedia.",
            "Masukkan komponen vektor, pilih 2D/3D, atau geser slider.",
            "Unggah gambar PNG atau JPG untuk menguji transformasi matriks 2×2.",
            "Lihat matriks LaTeX eksak berdampingan dengan grafik interaktif.",
        ]
        if is_id
        else [
            "Choose a module from the top menu bar or the buttons above.",
            "Enter vector components, toggle 2D/3D, or drag the sliders.",
            "Upload any PNG or JPG image to test 2×2 matrix transformations.",
            "Inspect exact LaTeX matrices alongside live interactive plots.",
        ]
    )
    checks_html = "\n".join(
        f'<li><span class="check-icon">✓</span> {item}</li>' for item in checks
    )

    role_affan = "Pembuat Video Demo" if is_id else "Demonstration Video Creator"
    role_hu = "Penyusun Laporan" if is_id else "Report Writer"
    role_dev = "Developer"

    st.markdown(
        f"""
        <div class="section-band">
            <h2 class="band-title">{qs_title}</h2>
            <div class="band-grid">
                <div class="band-card">
                    <div class="band-card-title">{how_title}</div>
                    <ul class="check-list">
                        {checks_html}
                    </ul>
                </div>
                <div class="band-card">
                    <div class="band-card-title">{team_title}</div>
                    <div class="team-grid">
                        <div class="team-card-clean" style="border-left-color:#d97706;">
                            <div class="team-num">01</div>
                            <div class="team-name">Affan Al Ghifari Abdi</div>
                            <div class="team-id">004202500132</div>
                            <div style="font-size:0.75rem;font-weight:600;color:#b45309;margin-top:4px;">{role_affan}</div>
                        </div>
                        <div class="team-card-clean" style="border-left-color:#2563eb;">
                            <div class="team-num">02</div>
                            <div class="team-name">Yuanchao Hu</div>
                            <div class="team-id">003202500040</div>
                            <div style="font-size:0.75rem;font-weight:600;color:#1d4ed8;margin-top:4px;">{role_hu}</div>
                        </div>
                        <div class="team-card-clean" style="border-left-color:#16a34a;">
                            <div class="team-num">03</div>
                            <div class="team-name">Rheza Revaldo</div>
                            <div class="team-id">004202500006</div>
                            <div style="font-size:0.75rem;font-weight:600;color:#15803d;margin-top:4px;">{role_dev}</div>
                        </div>
                        <div class="team-card-clean" style="border-left-color:#7c3aed;">
                            <div class="team-num">04</div>
                            <div class="team-name">Kevin Amadeus Rizqi</div>
                            <div class="team-id">004202500066</div>
                            <div style="font-size:0.75rem;font-weight:600;color:#6d28d9;margin-top:4px;">{role_dev}</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )