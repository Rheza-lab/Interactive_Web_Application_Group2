# Linear Algebra Interactive Web Application — Group 2

An interactive web application built with Python and Streamlit to explore, compute, and visualize 2D/3D vector operations, 2×2 matrix-based geometric image transformations, and interactive practice quizzes with bilingual (EN / ID) support.

## Features

### 1. Vector Operations & Visualization
Interactive inputs and 2D/3D Plotly visualizations (including mandatory 3D visualization for Cross Product, helper lines/arcs, and special-case indicators):

- Vector Addition
- Vector Subtraction
- Scalar Multiplication
- Dot Product
- Cross Product (3D)
- Vector Magnitude
- Angle Between Two Vectors
- Vector Projection

### 2. Geometric Transformations
Upload an image (or use the built-in `assets/Sample_Image.webp` calibration image) and adjust parameters with quick presets to compare the original image, parameters, 2×2 LaTeX matrix, direct 3×3 homogeneous matrix ($M_{\text{homog}}$), 4-corner coordinate table, and transformed image:

- Rotation
- Scaling
- Reflection
- Shearing
- Translation
- Bilingual notes (`get_transformation_notes`) covering homogeneous coordinates, angle conventions, and inverse mapping

### 3. Practice Mode
Configurable quizzes by topic or mixed sets, difficulty levels, hints, attempt history charts, and step-by-step reviews.

### 4. Explanations, Exports, Glossary & Sharing
- Toggle interface and explanations between English (EN) and Indonesian (ID)
- Step-by-step cards (formula, numeric substitution, result, and geometric interpretation)
- Copy LaTeX formatted for MS Word or Overleaf
- Export explanations as PDF, JSON, or CSV
- Built-in bilingual glossary and shareable query-parameter links

## Tech Stack
- Python
- Streamlit
- NumPy
- Plotly
- Pillow
- OpenCV (`opencv-python-headless`)

## Mathematical Conventions
- **Angle & Rotation:** In standard Cartesian coordinates (Y-up), positive angles rotate counter-clockwise; in image pixel coordinates (Y-down), visual direction follows the image axes.
- **Matrix Display:** Transformation matrices are shown in LaTeX (2×2 linear maps alongside direct 3×3 homogeneous matrices and corner coordinate estimates).
- **Image Warping & Vector Handling:** Inverse mapping samples source pixels without automatic canvas expansion; Cross Product is computed strictly in 3D space, and inverse cosine inputs are clamped to `[-1, 1]` to prevent floating-point errors.

## Run Locally

1. Clone this repository:
   ```bash
   git clone https://github.com/Rheza-lab/Interactive_Web_Application_Group2.git
   cd Interactive_Web_Application_Group2
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:
   ```bash
   streamlit run app.py
   ```

## Project Structure

```text
Interactive_Web_Application_Group2/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── style.css
│   ├── Sample_Image.webp
├── modules/
│   ├── __init__.py
│   ├── overview.py
│   ├── practice.py
│   ├── transformations.py
│   └── vectors.py
├── utils/
│   ├── __init__.py
│   ├── data_export.py
│   ├── explanations.py
│   ├── glossary.py
│   ├── i18n.py
│   ├── pdf_export.py
│   └── share_link.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Live Application & Links
- **Live Streamlit App:** https://vector-matrix-lab-group2-class4.streamlit.app/
- **Video Presentation:** *(Coming soon)*

## Group 2 Members

| No. | Full Name | Role |
| --- | --- | --- |
| 1 | Affan Al Ghifari Abdi | Demonstration Video Creator |
| 2 | Yuanchao Hu | Report Writer |
| 3 | Rheza Revaldo | Developer |
| 4 | Kevin Amadeus Rizqi | Developer |