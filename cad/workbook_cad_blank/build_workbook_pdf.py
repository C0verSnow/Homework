"""Build all 39 pure-CAD (ezdxf) blank electronic workbook DXFs and compile a pure-vector PDF.

Output structure (inside --out-dir, default: workbook_cad_blank/out):
- 工程制图习题集（电子版）.pdf   (39-page pure-vector A4 landscape PDF with bookmarks)
- dxf/P05.dxf .. dxf/P86.dxf     (39 individual AutoCAD R2010 DXF blank sheets)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from pypdf import PdfReader, PdfWriter

from cad_wb_engine import register_fonts, render_doc_to_figure
from pages_p05_p66_p86 import PAGES_P05_P66_P86
from pages_p07_p17 import PAGES_P07_P17
from pages_p18_p27 import PAGES_P18_P27
from pages_p32_p38 import PAGES_P32_P38
from pages_p44_p52 import PAGES_P44_P52

ALL_PAGES = sorted(
    PAGES_P05_P66_P86 + PAGES_P07_P17 + PAGES_P18_P27 + PAGES_P32_P38 + PAGES_P44_P52,
    key=lambda item: item[0],
)


def build_all(out_dir: Path, pdf_name: str = "工程制图习题集（电子版）.pdf") -> Path:
    register_fonts()
    out_dir.mkdir(parents=True, exist_ok=True)
    dxf_dir = out_dir / "dxf"
    dxf_dir.mkdir(parents=True, exist_ok=True)

    raw_pdf = out_dir / "_raw_workbook.pdf"
    final_pdf = out_dir / pdf_name

    with PdfPages(raw_pdf) as pdf:
        for page_num, title, builder in ALL_PAGES:
            doc = builder()
            dxf_path = dxf_dir / f"P{page_num:02d}.dxf"
            doc.saveas(dxf_path)
            fig = render_doc_to_figure(doc)
            pdf.savefig(fig, facecolor="#FFFFFF")
            plt.close(fig)
            print(f"[OK] P{page_num:02d}: {title} -> {dxf_path.name}")

    # Attach clean PDF bookmarks & document metadata
    reader = PdfReader(str(raw_pdf))
    writer = PdfWriter()
    for idx, (page_num, title, _) in enumerate(ALL_PAGES):
        writer.add_page(reader.pages[idx])
        writer.add_outline_item(f"P{page_num}  {title}", idx)
    writer.add_metadata(
        {
            "/Title": "工程制图习题集（电子版）",
            "/Subject": "水利工程CAD制图与识图空白电子习题集",
            "/Creator": "AutoCAD DXF Vector Pipeline",
        }
    )
    with final_pdf.open("wb") as f:
        writer.write(f)
    raw_pdf.unlink(missing_ok=True)

    print(f"Compiled {len(ALL_PAGES)}-page vector PDF: {final_pdf} ({final_pdf.stat().st_size:,} bytes)")
    return final_pdf


def main():
    parser = argparse.ArgumentParser(description="Build 39-page pure-CAD blank workbook PDF & DXFs.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "out",
        help="Output directory for PDF and DXFs",
    )
    args = parser.parse_args()
    build_all(args.out_dir)


if __name__ == "__main__":
    main()
