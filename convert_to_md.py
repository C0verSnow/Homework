#!/usr/bin/env python3
"""
Batch convert PDF (text or scanned via RapidOCR), DOCX, and DOC files to Markdown.

Referenced open-source projects from GitHub:
- microsoft/markitdown (https://github.com/microsoft/markitdown, MIT)
- RapidAI/RapidOCR (https://github.com/RapidAI/RapidOCR, Apache-2.0)
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pymupdf
from markitdown import MarkItDown
from rapidocr_onnxruntime import RapidOCR

SUPPORTED_EXTS = {".pdf", ".docx", ".doc"}
_OCR_ENGINE: RapidOCR | None = None


def get_ocr_engine() -> RapidOCR:
    """Lazily initialize one RapidOCR instance per worker process."""
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        _OCR_ENGINE = RapidOCR()
    return _OCR_ENGINE


def format_ocr_lines(ocr_result: list | None, y_tol: float = 12.0) -> str:
    """Group RapidOCR boxes into reading-order lines, preserving row alignment."""
    if not ocr_result:
        return ""

    items: list[tuple[float, float, str]] = []
    for entry in ocr_result:
        box, text, _score = entry
        text = str(text).strip()
        if not text:
            continue
        ys = [pt[1] for pt in box]
        xs = [pt[0] for pt in box]
        cy = sum(ys) / len(ys)
        lx = min(xs)
        items.append((cy, lx, text))

    if not items:
        return ""

    items.sort(key=lambda t: (t[0], t[1]))
    rows: list[list[tuple[float, float, str]]] = []
    for item in items:
        if not rows or abs(item[0] - rows[-1][0][0]) > y_tol:
            rows.append([item])
        else:
            rows[-1].append(item)

    lines: list[str] = []
    for row in rows:
        row.sort(key=lambda t: t[1])
        lines.append(" | ".join(t[2] for t in row) if len(row) > 1 else row[0][2])
    return "\n".join(lines)


def convert_pdf(pdf_path: Path, out_path: Path, dpi: int = 150, max_pages: int = 0) -> tuple[str, int, float]:
    """Convert a single PDF file to Markdown, using OCR for scanned pages."""
    t0 = time.time()
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    limit = min(total_pages, max_pages) if max_pages > 0 else total_pages
    scale = dpi / 72.0
    matrix = pymupdf.Matrix(scale, scale)

    chunks: list[str] = [f"# {pdf_path.stem}\n"]
    ocr_pages = 0

    for idx in range(limit):
        page = doc[idx]
        native_text = page.get_text("text").strip()
        if len(native_text) >= 20:
            page_md = native_text
        else:
            ocr_pages += 1
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
            ocr_res, _ = get_ocr_engine()(img)
            page_md = format_ocr_lines(ocr_res)

        chunks.append(f"\n<!-- Page {idx + 1} / {total_pages} -->\n\n{page_md}\n")
        if (idx + 1) % 50 == 0 or (idx + 1) == limit:
            elapsed = time.time() - t0
            print(f"[{pdf_path.name}] {idx + 1}/{limit} pages ({elapsed:.1f}s)", flush=True)

    doc.close()
    tmp_path = out_path.with_suffix(".md.tmp")
    tmp_path.write_text("\n".join(chunks), encoding="utf-8")
    tmp_path.replace(out_path)
    return pdf_path.name, limit, time.time() - t0


def convert_office(src_path: Path, out_path: Path) -> tuple[str, int, float]:
    """Convert .docx (or .doc via macOS textutil -> .docx) to Markdown using MarkItDown."""
    t0 = time.time()
    md_converter = MarkItDown(enable_plugins=False)

    if src_path.suffix.lower() == ".doc":
        with tempfile.TemporaryDirectory() as tmpdir:
            docx_path = Path(tmpdir) / f"{src_path.stem}.docx"
            subprocess.run(
                ["/usr/bin/textutil", "-convert", "docx", str(src_path), "-output", str(docx_path)],
                check=True,
                capture_output=True,
                text=True,
            )
            result = md_converter.convert(str(docx_path))
    else:
        result = md_converter.convert(str(src_path))

    tmp_path = out_path.with_suffix(".md.tmp")
    tmp_path.write_text(result.text_content, encoding="utf-8")
    tmp_path.replace(out_path)
    return src_path.name, 1, time.time() - t0


def process_one(task: tuple[Path, Path, int, int, bool]) -> str:
    """Worker entrypoint for converting one file."""
    src_path, out_path, dpi, max_pages, force = task
    if not force and out_path.exists() and out_path.stat().st_size > 0:
        return f"SKIP {src_path.name} -> {out_path.name} (already exists)"

    ext = src_path.suffix.lower()
    if ext == ".pdf":
        name, pages, secs = convert_pdf(src_path, out_path, dpi=dpi, max_pages=max_pages)
        return f"OK   {name} ({pages} pages) -> {out_path.name} in {secs:.1f}s"
    if ext in {".docx", ".doc"}:
        name, _, secs = convert_office(src_path, out_path)
        return f"OK   {name} -> {out_path.name} in {secs:.1f}s"
    return f"SKIP {src_path.name} (unsupported extension)"


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert PDF, DOCX, and DOC files in a folder to Markdown.")
    parser.add_argument("input_dir", type=Path, help="Directory containing source PDF/DOCX/DOC files")
    parser.add_argument("--output-dir", type=Path, default=None, help="Output directory (default: <input_dir>/md_output)")
    parser.add_argument("--dpi", type=int, default=150, help="Render DPI for scanned PDF pages (default: 150)")
    parser.add_argument("--workers", type=int, default=3, help="Parallel worker processes (default: 3)")
    parser.add_argument("--max-pages", type=int, default=0, help="Limit pages per PDF for testing (0 = all)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing non-empty .md files")
    parser.add_argument("--only", type=str, default="", help="Only process files whose name contains this substring")
    args = parser.parse_args()

    input_dir = args.input_dir.expanduser().resolve()
    if not input_dir.is_dir():
        print(f"Input directory not found: {input_dir}", file=sys.stderr)
        return 1

    output_dir = (args.output_dir or (input_dir / "md_output")).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(
        p for p in input_dir.iterdir()
        if p.is_file() and not p.name.startswith("~$") and p.suffix.lower() in SUPPORTED_EXTS
        and (not args.only or args.only in p.name)
    )
    if not files:
        print(f"No matching PDF/DOCX/DOC files in {input_dir}")
        return 0

    tasks = [(p, output_dir / f"{p.stem.strip()}.md", args.dpi, args.max_pages, args.force) for p in files]
    print(f"Found {len(tasks)} files. Output: {output_dir} | workers={args.workers} | dpi={args.dpi}")

    t_start = time.time()
    workers = max(1, min(args.workers, len(tasks)))
    if workers == 1:
        for task in tasks:
            print(process_one(task), flush=True)
    else:
        os.environ.setdefault("OMP_NUM_THREADS", "2")
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(process_one, t) for t in tasks]
            for fut in as_completed(futures):
                print(fut.result(), flush=True)

    print(f"Done in {time.time() - t_start:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
