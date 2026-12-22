import streamlit as st


def render():
    st.title("Linear Algebra Interactive Workspace")
    st.caption(
        "Compute and visualize 2D/3D vector operations and matrix-based "
        "geometric image transformations."
    )

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.subheader("Vector Operations")
            st.write("Interactive arithmetic and 2D/3D Plotly visualizations.")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(
                    "- Vector Addition\n"
                    "- Vector Subtraction\n"
                    "- Scalar Multiplication\n"
                    "- Dot Product"
                )
            with c2:
                st.markdown(
                    "- Cross Product (3D)\n"
                    "- Vector Magnitude\n"
                    "- Angle Between Vectors\n"
                    "- Vector Projection"
                )
            if st.button("Open Vector Operations", type="primary"):
                st.session_state["page"] = "Vector Operations"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.subheader("Geometric Transformations")
            st.write("Upload an image and apply 2D matrix transformations.")
            st.markdown(
                "- Rotation\n"
                "- Scaling\n"
                "- Reflection\n"
                "- Shearing\n"
                "- Translation"
            )
            if st.button("Open Transformations"):
                st.session_state["page"] = "Geometric Transformations"
                st.rerun()

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    b1, b2 = st.columns(2, gap="large")
    with b1:
        with st.container(border=True):
            st.subheader("Quick Start")
            st.markdown(
                "1. Choose a module from the sidebar navigation.\n"
                "2. Enter vector components or upload an image.\n"
                "3. Inspect exact values, LaTeX matrices, and interactive plots."
            )

    with b2:
        with st.container(border=True):
            st.subheader("Project Team — Group 2")
            st.markdown(
                "| No. | Student ID | Full Name |\n"
                "| :---: | :--- | :--- |\n"
                "| 1 | 003202500040 | Yuanchao Hu |\n"
                "| 2 | 004202500006 | Rheza Revaldo |\n"
                "| 3 | 004202500066 | Kevin Amadeus Rizqi |\n"
                "| 4 | 004202500132 | Affan Al Ghifari Abdi |"
            )