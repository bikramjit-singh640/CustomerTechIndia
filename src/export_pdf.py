"""Export the completed official Student Project Workbook cleanly to print-ready PDF."""

from __future__ import annotations

import base64
import html
import json
import re
import subprocess
from pathlib import Path

from docx import Document

from src.fill_workbook import (
    BASE_DIR,
    TEMPLATE_PATH,
    build_answers,
    build_evidence_items,
    build_final_findings,
)

CHROME_BIN = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
OUTPUT_PDF_PATH = BASE_DIR / "BCA-S6-MAJOR-AI-001_Workbook_Completed.pdf"
TEMP_HTML_PATH = Path("/tmp/bca_s6_workbook_export.html")


def _img_to_data_uri(img_path: Path) -> str:
    raw = img_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


def _linkify(escaped: str) -> str:
    return re.sub(
        r"(https://[^\s<),]+)",
        r'<a href="\1" style="color:#1d4ed8;text-decoration:underline;">\1</a>',
        escaped,
    )


def _render_table(rows: list[list[str]], col_widths: list[str] | None = None) -> str:
    trs = []
    for r_idx, row in enumerate(rows):
        tag = "th" if r_idx == 0 else "td"
        cells = []
        for c_idx, val in enumerate(row):
            w_style = f' style="width:{col_widths[c_idx]};"' if col_widths and r_idx == 0 else ""
            cell_html = _linkify(html.escape(val)) if tag == "td" else html.escape(val)
            cells.append(f"<{tag}{w_style}>{cell_html}</{tag}>")
        trs.append("<tr>" + "".join(cells) + "</tr>")
    return "<table>" + "".join(trs) + "</table>"


def _format_answer(text: str) -> str:
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    out = []
    for ln in lines:
        cleaned = ln.replace("`", "")
        esc = _linkify(html.escape(cleaned))
        if esc.startswith("• "):
            out.append(f'<div class="bullet">{esc}</div>')
        else:
            out.append(f'<div class="ans-line">{esc}</div>')
    return "\n".join(out)


def build_html() -> str:
    eda = json.loads((BASE_DIR / "outputs" / "eda_summary.json").read_text())
    metrics = json.loads((BASE_DIR / "outputs" / "model_metrics.json").read_text())
    doc = Document(str(TEMPLATE_PATH))
    answers = build_answers(eda, metrics)

    # Extract official template tables cleanly
    t_student = [[c.text.strip() for c in r.cells] for r in doc.tables[0].rows]
    t_student[1][1] = "Bikramjit Singh"
    t_student[2][1] = "O24BCA160134"
    t_student[3][1] = "BCA / 2024"
    t_student[4][1] = "18-12-2026"

    t_overview = [[c.text.strip() for c in r.cells] for r in doc.tables[1].rows]
    t_assess = [[c.text.strip() for c in r.cells] for r in doc.tables[2].rows]
    t_framework = [[c.text.strip() for c in r.cells] for r in doc.tables[3].rows]

    t_evidence = [[c.text.strip() for c in r.cells] for r in doc.tables[4].rows]
    for idx, v in enumerate(build_evidence_items(), start=1):
        t_evidence[idx][1] = v

    t_findings = [[c.text.strip() for c in r.cells] for r in doc.tables[5].rows]
    for idx, row_vals in enumerate(build_final_findings(eda, metrics), start=1):
        for col_i, val in enumerate(row_vals, start=1):
            t_findings[idx][col_i] = val

    # Build Activities 1..12 HTML blocks directly from template paragraphs
    p_texts = [p.text.strip() for p in doc.paragraphs]
    activities_html = []
    i = 14
    while i <= 241:
        txt = p_texts[i]
        if txt.startswith("Activity "):
            activities_html.append(f'<h2 class="act-title">{html.escape(txt)}</h2>')
            i += 1
        elif txt.startswith("Question "):
            q_line = txt
            ref_line = p_texts[i + 1]
            # i+2 is "Student Research / Analysis Space:", i+3 is first underscore index in answers!
            ans_key = i + 3
            ans_text, img_paths = answers[ans_key]
            imgs_html = ""
            if img_paths:
                img_tags = []
                for p in img_paths:
                    if p.exists():
                        cls = "img-half" if len(img_paths) == 2 else "img-full"
                        img_tags.append(
                            f'<div class="{cls}"><img src="{_img_to_data_uri(p)}" alt="{html.escape(p.name)}" /></div>'
                        )
                imgs_html = f'<div class="img-row">{"".join(img_tags)}</div>'

            activities_html.append(
                f"""
                <div class="qa-block">
                  <div class="q-title">{html.escape(q_line)}</div>
                  <div class="ref-line">{html.escape(ref_line)}</div>
                  <div class="space-lbl">Student Research / Analysis Space:</div>
                  <div class="answer-box">
                    {_format_answer(ans_text)}
                    {imgs_html}
                  </div>
                </div>
                """
            )
            i += 6
        else:
            i += 1

    declarations = [
        doc.paragraphs[idx].text.strip().replace("☐", "☑", 1)
        for idx in range(245, 250)
    ]
    decl_html = "".join(
        f'<div class="decl-item">{html.escape(d)}</div>' for d in declarations
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>BCA-S6-MAJOR-AI-001 — Student Project Workbook (Bikramjit Singh)</title>
<style>
  @page {{
    size: A4;
    margin: 13mm 14mm 13mm 14mm;
  }}
  body {{
    font-family: "Times New Roman", Times, Georgia, serif;
    font-size: 10.3pt;
    line-height: 1.35;
    color: #111827;
    margin: 0;
    padding: 0;
  }}
  .doc-header {{
    text-align: center;
    margin-bottom: 10px;
  }}
  .doc-header h1 {{
    font-size: 18pt;
    letter-spacing: 0.4px;
    margin: 0 0 4px 0;
    color: #000000;
  }}
  .doc-header .sub1 {{
    font-size: 11.5pt;
    font-weight: bold;
    margin: 2px 0;
  }}
  .doc-header .sub2 {{
    font-size: 10.5pt;
    font-weight: bold;
    margin: 2px 0 8px 0;
  }}
  h2 {{
    font-size: 12pt;
    color: #1f4e78;
    margin: 10px 0 4px 0;
    page-break-after: avoid;
    break-after: avoid;
  }}
  h2.act-title {{
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 2px;
    margin-top: 14px;
  }}
  p {{
    margin: 4px 0 8px 0;
    text-align: justify;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 10px 0;
    font-size: 9.5pt;
  }}
  th, td {{
    border: 1px solid #475569;
    padding: 4.5px 7px;
    text-align: left;
    vertical-align: top;
    word-break: break-word;
  }}
  th {{
    background-color: #1f4e78;
    color: #ffffff;
    font-weight: bold;
  }}
  tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .qa-block {{
    margin-bottom: 10px;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .q-title {{
    font-weight: bold;
    font-size: 10.5pt;
    color: #000000;
    margin-bottom: 2px;
  }}
  .ref-line {{
    font-size: 9.3pt;
    color: #334155;
    margin-bottom: 3px;
  }}
  .space-lbl {{
    font-size: 9.8pt;
    font-weight: bold;
    color: #1f4e78;
    margin-bottom: 3px;
  }}
  .answer-box {{
    background-color: #f8fafc;
    border-left: 3px solid #1f4e78;
    border-top: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    padding: 6px 9px;
    font-size: 9.8pt;
  }}
  .ans-line {{
    margin-bottom: 3px;
  }}
  .bullet {{
    margin-left: 8px;
    margin-bottom: 2.5px;
  }}
  .img-row {{
    display: flex;
    gap: 10px;
    margin-top: 7px;
    flex-wrap: wrap;
    justify-content: center;
  }}
  .img-full {{
    width: 88%;
    text-align: center;
  }}
  .img-half {{
    width: 48%;
    text-align: center;
  }}
  .img-row img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #cbd5e1;
    border-radius: 3px;
  }}
  .decl-item {{
    margin: 4px 0;
    font-size: 10pt;
  }}
  .important-box {{
    margin-top: 7px;
    text-align: center;
    font-weight: bold;
    font-size: 9.8pt;
    border: 1px solid #1f4e78;
    background: #eff6ff;
    padding: 6px 8px;
    break-inside: avoid;
  }}
  .page-break {{
    page-break-before: always;
    break-before: page;
  }}
</style>
</head>
<body>
  <div class="doc-header">
    <h1>STUDENT PROJECT WORKBOOK</h1>
    <div class="sub1">AI-Powered Customer Intelligence and Retention Platform</div>
    <div class="sub2">BCA-S6-MAJOR-AI-001 | UG Student – BCA | Semester 6 | Major Project</div>
  </div>

  {_render_table(t_student, ["32%", "68%"])}
  <p>{html.escape(doc.paragraphs[3].text.strip())}</p>

  <h2>Project Overview</h2>
  {_render_table(t_overview, ["28%", "72%"])}

  <h2>Business and Technology Problem</h2>
  <p>{html.escape(doc.paragraphs[6].text.strip())}</p>

  <h2>Expected Major Project Outcome</h2>
  <p>{html.escape(doc.paragraphs[8].text.strip())}</p>

  <h2>Assessment Framework</h2>
  {_render_table(t_assess)}
  <p>{html.escape(doc.paragraphs[10].text.strip())}</p>

  <h2>Project Activity and Learning Framework</h2>
  {_render_table(t_framework, ["26%", "34%", "40%"])}

  <h2>Important Note – Self-Driven Project</h2>
  <p><strong>{html.escape(doc.paragraphs[13].text.strip())}</strong></p>

  {"".join(activities_html)}

  <h2>Final Project Evidence</h2>
  {_render_table(t_evidence, ["30%", "70%"])}

  <h2>Final Findings and Recommendations</h2>
  {_render_table(t_findings, ["6%", "25%", "25%", "22%", "22%"])}

  <h2>Student Completion Declaration</h2>
  {decl_html}

  <div class="important-box">
    {html.escape(doc.paragraphs[250].text.strip())}
  </div>
</body>
</html>
"""


def export_pdf() -> Path:
    html_content = build_html()
    TEMP_HTML_PATH.write_text(html_content, encoding="utf-8")
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Google Chrome not found at {CHROME_BIN}")

    profile_dir = Path("/tmp/chrome_pdf_profile")
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(CHROME_BIN),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={profile_dir}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUTPUT_PDF_PATH}",
        TEMP_HTML_PATH.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not OUTPUT_PDF_PATH.exists():
        raise RuntimeError(f"Chrome PDF export failed ({proc.returncode}): {proc.stderr}")
    print(f"Exported PDF workbook to {OUTPUT_PDF_PATH} ({OUTPUT_PDF_PATH.stat().st_size} bytes)")
    return OUTPUT_PDF_PATH


if __name__ == "__main__":
    export_pdf()
