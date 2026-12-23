import csv
import io
import json
import re
import streamlit as st


def _clean_latex_for_word(latex: str) -> str:
    """Clean single-line LaTeX so it converts cleanly in MS Word Equation (LaTeX mode)."""
    if not latex:
        return ""
    s = latex.strip()

    # Hapus baris komentar % dan wrapper aligned jika ada
    s = "\n".join(line for line in s.splitlines() if not line.strip().startswith("%"))
    s = re.sub(r"\\begin\{aligned\}|\\end\{aligned\}", "", s)

    # Normalisasi tanda ganda (+ - dan - -)
    s = re.sub(r"\+\s*-\s*", "- ", s)
    s = re.sub(r"-\s*-\s*", "+ ", s)

    # Rapikan perintah yang sering bermasalah di MS Word Equation
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\quad", " ").replace(r"\qquad", " ")
    s = s.replace(r"\operatorname{det}", r"\det")
    s = s.replace(r"\operatorname{proj}", r"\text{proj}")
    s = s.replace(r"\;", " ").replace(r"\,", " ").replace(r"\!", "")

    # Pastikan satu baris agar parser LaTeX Word tidak gagal di matriks
    s = re.sub(r"\s*\n\s*", " ", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def _latex_to_plain(latex: str) -> str:
    """Convert LaTeX to plain math text for JSON/CSV exports."""
    if not latex:
        return ""
    s = _clean_latex_for_word(latex)

    def _matrix_to_inline(match):
        inner = match.group(1)
        rows = [r.strip() for r in inner.split(r"\\") if r.strip()]
        cleaned_rows = [re.sub(r"\s*&\s*", ", ", r) for r in rows]
        return "[" + "; ".join(cleaned_rows) + "]" if "&" in inner else "(" + ", ".join(cleaned_rows) + ")"

    s = re.sub(r"\\begin\{p?matrix\}(.*?)\\end\{p?matrix\}", _matrix_to_inline, s, flags=re.S)
    s = s.replace(r"\\", "; ").replace("&", " ")

    replacements = {
        r"\mathbf": "",
        r"\operatorname": "",
        r"\text": "",
        r"\left": "",
        r"\right": "",
        r"\cdot": " · ",
        r"\times": " × ",
        r"\approx": " ≈ ",
        r"\theta": "θ",
        r"\circ": "°",
        r"\det": "det",
        r"\sqrt": "sqrt",
        r"\arccos": "arccos",
        r"\|": "||",
        r"\;": " ",
        r"\,": " ",
        r"\!": "",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)

    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def build_export_payload(data: dict, inputs: dict = None) -> tuple[str, str, str]:
    """Generate clean LaTeX, JSON, and CSV strings from calculation data."""
    title = data.get("title", "Calculation")
    formula_ltx = _clean_latex_for_word(data.get("formula_latex", ""))
    calc_ltx = _clean_latex_for_word(data.get("calc_latex", ""))
    result_ltx = _clean_latex_for_word(data.get("result_latex", ""))

    formula_txt = _latex_to_plain(formula_ltx)
    calc_txt = _latex_to_plain(calc_ltx)
    result_txt = _latex_to_plain(result_ltx)
    clean_interp = (
        data.get("interpretation", "")
        .replace("**", "")
        .replace("*", "")
        .replace("`", "")
        .replace("$", "")
    )

    latex_block = (
        f"% {title}\n"
        f"\\begin{{aligned}}\n"
        f"\\text{{Formula:}} &\\quad {formula_ltx} \\\\\n"
        f"\\text{{Calculation:}} &\\quad {calc_ltx} \\\\\n"
        f"\\text{{Result:}} &\\quad {result_ltx}\n"
        f"\\end{{aligned}}"
    )

    payload = {
        "title": title,
        "inputs": {k: str(v) for k, v in (inputs or {}).items()},
        "formula": formula_txt,
        "calculation": calc_txt,
        "result": result_txt,
        "interpretation": clean_interp,
        "latex": {
            "formula": formula_ltx,
            "calculation": calc_ltx,
            "result": result_ltx,
        },
    }
    json_str = json.dumps(payload, indent=2, ensure_ascii=False)

    csv_buf = io.StringIO()
    writer = csv.writer(csv_buf)
    writer.writerow(["Field", "Value"])
    writer.writerow(["Title", title])
    for k, v in (inputs or {}).items():
        writer.writerow([f"Input: {k}", str(v)])
    writer.writerow(["Formula", formula_txt])
    writer.writerow(["Calculation", calc_txt])
    writer.writerow(["Result", result_txt])
    writer.writerow(["Interpretation", clean_interp])
    csv_str = csv_buf.getvalue()

    return latex_block, json_str, csv_str


def render_data_export(data: dict, inputs: dict = None) -> None:
    """Render export expander with MS Word and Overleaf LaTeX blocks, JSON, and CSV."""
    file_slug = data.get("title", "explanation").lower().replace(" ", "_").replace(":", "")
    latex_block, json_str, csv_str = build_export_payload(data, inputs=inputs)

    formula_ltx = _clean_latex_for_word(data.get("formula_latex", ""))
    calc_ltx = _clean_latex_for_word(data.get("calc_latex", ""))
    result_ltx = _clean_latex_for_word(data.get("result_latex", ""))

    with st.expander("Copy LaTeX / Export Data (JSON, CSV)"):
        st.caption("Preview")
        if formula_ltx:
            st.latex(formula_ltx)
        if calc_ltx:
            st.latex(calc_ltx)
        if result_ltx:
            st.latex(result_ltx)

        st.divider()
        st.markdown("### For MS Word")
        st.caption("Press Alt + = in Word, select LaTeX mode, paste each line, then press Enter.")
        if formula_ltx:
            st.markdown("**Formula**")
            st.code(formula_ltx, language="latex", wrap_lines=True)
        if calc_ltx:
            st.markdown("**Calculation**")
            st.code(calc_ltx, language="latex", wrap_lines=True)
        if result_ltx:
            st.markdown("**Result**")
            st.code(result_ltx, language="latex", wrap_lines=True)

        st.markdown("### For Overleaf")
        st.code(latex_block, language="latex", wrap_lines=True)

        exp_l, exp_r = st.columns(2)
        with exp_l:
            st.download_button(
                label="Download JSON",
                data=json_str.encode("utf-8"),
                file_name=f"{file_slug}.json",
                mime="application/json",
                use_container_width=True,
                key=f"dl_json_{file_slug}",
            )
        with exp_r:
            st.download_button(
                label="Download CSV",
                data=csv_str.encode("utf-8"),
                file_name=f"{file_slug}.csv",
                mime="text/csv",
                use_container_width=True,
                key=f"dl_csv_{file_slug}",
            )