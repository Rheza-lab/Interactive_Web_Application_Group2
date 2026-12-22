# Linear Algebra Interactive Web Application — Group 2

An interactive web application built with **Python** and **Streamlit** to compute and visualize 2D/3D vector operations and matrix-based geometric image transformations.

## Features

### 1. Vector Operations & Visualization
Interactive inputs and 2D/3D Plotly visualizations (including mandatory 3D visualization for Cross Product):
- Vector Addition
- Vector Subtraction
- Scalar Multiplication
- Dot Product
- Cross Product (3D)
- Vector Magnitude
- Angle Between Two Vectors
- Vector Projection

### 2. Geometric Transformations
Upload an image and interactively adjust parameters to view the **original image**, **parameters**, **transformation matrix (LaTeX)**, and **transformed image**:
- Rotation
- Scaling
- Reflection
- Shearing
- Translation

## Tech Stack
- Python
- Streamlit
- NumPy
- Plotly
- Pillow
- OpenCV (`opencv-python-headless`)

## Run Locally

1. Clone this repository:
   ```bash
   git clone [https://github.com/Rheza-lab/Interactive_Web_Application_Group2.git](https://github.com/Rheza-lab/Interactive_Web_Application_Group2.git)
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
│   └── sample_image.png
├── modules/
│   ├── __init__.py
│   ├── overview.py
│   ├── vectors.py
│   └── transformations.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Live Application & Links
- **Live Streamlit App:** https://
- **Video Presentation:** https://

## Group 2 Members
| No. | Student ID | Full Name |
| :---: | :--- | :--- |
| 1 | 004202500132 | Affan Al Ghifari Abdi |
| 2 | 003202500040 | Yuan Chao Hu |
| 3 | 004202500006 | Rheza Revaldo |
| 4 | 004202500066 | Kevin Amadeus Rizqi |