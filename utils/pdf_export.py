import io
import re
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from fpdf import FPDF


# Palet warna sesuai tema Linear Algebra Lab
NAVY = (15, 50, 102)       # #0F3266
BLUE = (29, 78, 216)       # #1D4ED8
TEXT_DARK = (30, 41, 59)   # #1E293B
MUTED = (100, 116, 139)    # #64748B
BORDER = (203, 213, 225)   # #CBD5E1
SOFT_BG = (240, 246, 255)  # #F0F6FF


def _safe_latin1(text: str) -> str:
    if not text:
        return ""
    unicode_map = {
        "−": "-",
        "–": "-",
        "—": "-",
        "×": "x",
        "·": ".",
        "≈": "~=",
        "°": "\xb0",
        "θ": "theta",
        "‖": "||",
        "î": "i-hat",
        "ĵ": "j-hat",
        "û": "u-hat",
        "✓": "",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
    }
    for k, v in unicode_map.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def _clean_markdown(text: str) -> str:
    if not text:
        return ""
    s = text.replace("**", "").replace("*", "").replace("`", "").replace("$", "")
    return _safe_latin1(s)


def _clean_math_expr(latex: str) -> str:
    if not latex:
        return ""
    s = latex.strip()
    s = s.replace(r"\operatorname", r"\mathrm")
    s = s.replace(r"\!", "")
    s = s.replace(r"\;", r"\ ")
    s = s.replace(r"\,", r"\ ")
    s = re.sub(r"\+\s*-", "- ", s)
    s = re.sub(r"-\s*-", "+ ", s)
    return s


def _draw_paren(ax, x, y_center, height, side="left", color="#1E293B", lw=1.1):
    """Gambar kurung lengkung besar '(' atau ')' untuk matriks/vektor."""
    half = height / 2.0
    curve = 0.08 if side == "left" else -0.08
    verts = [
        (x + curve, y_center + half),
        (x - curve * 0.6, y_center + half * 0.45),
        (x - curve * 0.6, y_center - half * 0.45),
        (x + curve, y_center - half),
    ]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
    ax.add_patch(PathPatch(Path(verts, codes), fill=False, edgecolor=color, linewidth=lw, capstyle="round"))


def _render_latex_to_png(latex: str, fontsize: int = 13, color: str = "#1E293B", dpi: int = 240) -> tuple[bytes, float, float]:
    """Render LaTeX termasuk pmatrix (matriks 2x2 & vektor kolom) dengan font Computer Modern."""
    expr = _clean_math_expr(latex)
    plt.rcParams["mathtext.fontset"] = "cm"

    # Pisahkan bagian teks biasa dan blok \begin{pmatrix}...\end{pmatrix}
    parts = re.split(r"(\\begin\{p?matrix\}.*?\\end\{p?matrix\})", expr, flags=re.S)

    fig = plt.figure(figsize=(8, 1.4), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1.4)
    ax.axis("off")

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    cur_x = 0.1
    y_mid = 0.7
    max_h = 0.45
    px_to_data_x = 8.0 / (8 * dpi)
    px_to_data_y = 1.4 / (1.4 * dpi)

    for part in parts:
        if not part:
            continue
        m = re.match(r"\\begin\{p?matrix\}(.*?)\\end\{p?matrix\}", part, flags=re.S)
        if m:
            inner = m.group(1).strip()
            rows = [[c.strip() for c in r.split("&")] for r in inner.split(r"\\") if r.strip()]
            n_rows = len(rows)
            n_cols = max(len(r) for r in rows) if rows else 1
            row_h = 0.28
            total_h = max(n_rows * row_h + 0.08, 0.5)
            max_h = max(max_h, total_h)

            # Hitung lebar tiap kolom
            col_widths = [0.0] * n_cols
            for r in rows:
                for ci, cell in enumerate(r):
                    t = ax.text(0, 0, f"${cell}$", fontsize=fontsize, color=color, alpha=0)
                    bb = t.get_window_extent(renderer=renderer)
                    col_widths[ci] = max(col_widths[ci], bb.width * px_to_data_x)
                    t.remove()

            # Kurung kiri
            _draw_paren(ax, cur_x + 0.06, y_mid, total_h, side="left", color=color)
            cur_x += 0.14

            # Isi sel matriks/vektor
            y_start = y_mid + (n_rows - 1) * row_h / 2.0
            for ci in range(n_cols):
                cx = cur_x + col_widths[ci] / 2.0
                for ri, r in enumerate(rows):
                    if ci < len(r):
                        ax.text(
                            cx, y_start - ri * row_h, f"${r[ci]}$",
                            fontsize=fontsize, color=color, ha="center", va="center",
                        )
                cur_x += col_widths[ci] + (0.14 if ci < n_cols - 1 else 0.0)

            # Kurung kanan
            _draw_paren(ax, cur_x + 0.08, y_mid, total_h, side="right", color=color)
            cur_x += 0.18
        else:
            chunk = part.strip()
            if not chunk:
                continue
            t = ax.text(cur_x, y_mid, f"${chunk}$", fontsize=fontsize, color=color, ha="left", va="center")
            bb = t.get_window_extent(renderer=renderer)
            cur_x += bb.width * px_to_data_x + 0.06
            max_h = max(max_h, bb.height * px_to_data_y + 0.16)

    w_in = max(cur_x + 0.1, 0.8)
    h_in = max(max_h + 0.14, 0.45)
    ax.set_xlim(0, w_in)
    ax.set_ylim(y_mid - h_in / 2.0, y_mid + h_in / 2.0)
    fig.set_size_inches(w_in, h_in)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, transparent=True)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue(), w_in * 25.4, h_in * 25.4


class LinearAlgebraPDF(FPDF):
    def footer(self):
        self.set_y(-15)
        self.set_draw_color(*BORDER)
        self.set_line_width(0.25)
        self.line(22, self.get_y(), 188, self.get_y())
        self.ln(2)
        self.set_font("Times", "I", 9)
        self.set_text_color(*MUTED)
        self.cell(120, 5, _safe_latin1("Linear Algebra Lab - Group 2"))
        self.cell(0, 5, f"Page {self.page_no()}", align="R")

    def section_heading(self, title: str):
        self.set_font("Times", "B", 12)
        self.set_text_color(*NAVY)
        self.cell(0, 6.5, _safe_latin1(title), new_x="LMARGIN", new_y="NEXT")
        y = self.get_y()
        self.set_draw_color(*BLUE)
        self.set_line_width(0.6)
        self.line(self.l_margin, y, self.l_margin + 18, y)
        self.ln(3)

    def latex_section(self, title: str, latex_str: str, highlight: bool = False):
        self.section_heading(title)
        hex_color = "#0F3266" if highlight else "#1E293B"
        try:
            png_bytes, w_mm, h_mm = _render_latex_to_png(
                latex_str, fontsize=14 if highlight else 13, color=hex_color
            )
            max_w = 158 if highlight else 166
            if w_mm > max_w:
                scale = max_w / w_mm
                w_mm *= scale
                h_mm *= scale

            if highlight:
                box_h = max(h_mm + 6, 14)
                self.set_fill_color(*SOFT_BG)
                self.set_draw_color(*BLUE)
                self.set_line_width(0.35)
                y0 = self.get_y()
                self.rect(self.l_margin, y0, 166, box_h, style="DF")
                self.image(io.BytesIO(png_bytes), x=self.l_margin + 4, y=y0 + (box_h - h_mm) / 2, w=w_mm)
                self.set_y(y0 + box_h + 6)
            else:
                y0 = self.get_y()
                self.image(io.BytesIO(png_bytes), x=self.l_margin, y=y0, w=w_mm)
                self.set_y(y0 + h_mm + 6)
        except Exception:
            self.set_font("Times", "I", 11)
            self.set_text_color(*TEXT_DARK)
            self.multi_cell(0, 6.2, _safe_latin1(latex_str))
            self.ln(4)

    def text_section(self, title: str, body: str):
        self.section_heading(title)
        self.set_font("Times", "", 11)
        self.set_text_color(*TEXT_DARK)
        self.multi_cell(0, 6.2, _safe_latin1(body))
        self.ln(5)


def generate_explanation_pdf(data: dict, fig=None, inputs: dict = None) -> bytes:
    pdf = LinearAlgebraPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(22, 20, 22)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    op_title = _clean_markdown(data.get("title", "Calculation Report"))
    timestamp = datetime.now().strftime("%d %B %Y, %H:%M")

    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 4, style="F")

    pdf.set_font("Times", "B", 18)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 9.5, op_title, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Times", "", 10)
    pdf.set_text_color(*MUTED)
    pdf.cell(100, 6, "Linear Algebra Lab | Group 2")
    pdf.cell(0, 6, timestamp, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_draw_color(*BORDER)
    pdf.set_line_width(0.35)
    pdf.line(22, pdf.get_y(), 188, pdf.get_y())
    pdf.ln(8)

    if inputs:
        input_lines = "\n".join(f"{k} = {_clean_markdown(str(v))}" for k, v in inputs.items())
        pdf.text_section("Input", input_lines)

    pdf.latex_section("Formula", data.get("formula_latex", ""))
    pdf.latex_section("Step-by-step calculation", data.get("calc_latex", ""))
    pdf.latex_section("Result", data.get("result_latex", ""), highlight=True)

    interp_txt = _clean_markdown(data.get("interpretation", ""))
    pdf.text_section("Interpretation", interp_txt)

    if fig is not None:
        try:
            img_bytes = fig.to_image(format="png", width=900, height=620, scale=2)
            pdf.add_page()
            pdf.set_fill_color(*NAVY)
            pdf.rect(0, 0, 210, 4, style="F")

            pdf.section_heading("Graph")
            pdf.ln(2)
            pdf.image(io.BytesIO(img_bytes), x=22, w=166)
        except Exception:
            pass

    return bytes(pdf.output())