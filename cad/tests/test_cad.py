"""Verification tests for generated CAD DXF/PNG files and hand-drawn paper workbook pages."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ezdxf
import pytest
from PIL import Image

from cad_lib import (
    ASSIGNMENT_DATE_DISPLAY,
    LAYER_SPECS,
    L_THIN,
    STUDENT_FILE_TAG,
    STUDENT_ID,
    STUDENT_NAME,
)
from generate_all import generate_all

OUT_DIR = Path(__file__).resolve().parent.parent / "output"


@pytest.fixture(scope="session")
def generated_files() -> list[Path]:
    if not OUT_DIR.exists() or not list(OUT_DIR.rglob("*.dxf")):
        return generate_all(OUT_DIR)
    return sorted(OUT_DIR.rglob("*"))


def test_all_fifteen_cad_assignments_generated(generated_files):
    expected_dirs = [
        "第1次作业",
        "第2次作业",
        "第3次作业",
        "第4次作业",
        "第5次作业",
        "第6次作业",
        "第7次作业",
        "第8次作业",
        "第9-1次作业",
        "第9-2次作业",
        "作业4",
        "第10-1次作业",
        "第12-1次作业",
        "作业15",
        "作业16",
    ]
    for name in expected_dirs:
        d = OUT_DIR / name
        assert d.is_dir(), f"Missing CAD output directory: {name}"
        dxfs = list(d.rglob("*.dxf"))
        pngs = list(d.rglob("*.png"))
        assert dxfs, f"No DXF generated in {name}"
        assert pngs, f"No PNG rendered in {name}"
        for p in dxfs + pngs:
            assert p.stat().st_size > 1024, f"Output file unexpectedly small: {p}"


def test_all_ten_paper_workbook_assignments_generated(generated_files):
    expected_counts = {
        "作业5": 3,
        "作业6": 2,
        "作业7": 3,
        "作业8": 3,
        "作业9": 4,
        "作业10": 2,
        "作业11": 2,
        "作业12": 2,
        "作业13": 3,
        "作业14": 3,
    }
    total = 0
    for name, count in expected_counts.items():
        d = OUT_DIR / name
        assert d.is_dir(), f"Missing workbook directory: {name}"
        jpgs = sorted(d.glob("*.jpg"))
        assert len(jpgs) == count, f"Expected {count} pages in {name}, got {len(jpgs)}"
        for p in jpgs:
            assert STUDENT_FILE_TAG in p.name, f"Missing '{STUDENT_FILE_TAG}' in {p.name}"
            assert p.stat().st_size > 200_000, f"Workbook page unexpectedly small: {p}"
            with Image.open(p) as im:
                assert im.width > im.height, f"Workbook page not upright landscape: {p} ({im.size})"
        total += len(jpgs)
    assert total == 27


def test_hw1_layers_and_seven_lines(generated_files):
    dxfs = list((OUT_DIR / "第1次作业").rglob("*.dxf"))
    assert len(dxfs) == 1
    assert STUDENT_ID in dxfs[0].name and STUDENT_NAME in dxfs[0].name
    doc = ezdxf.readfile(dxfs[0])
    for layer_name, _, _, _ in LAYER_SPECS:
        assert layer_name in doc.layers, f"Missing layer {layer_name}"
    lines = list(doc.modelspace().query("LINE"))
    assert len(lines) == 7


def test_all_cad_outputs_have_student_info_in_filename_and_drawing(generated_files):
    dxfs = sorted(OUT_DIR.rglob("*.dxf"))
    pngs = sorted(OUT_DIR.rglob("*.png"))
    assert len(dxfs) == 45
    assert len(pngs) == 45
    for p in dxfs + pngs:
        assert STUDENT_FILE_TAG in p.name, f"Missing '{STUDENT_FILE_TAG}' in filename: {p}"
    for dxf_path in dxfs:
        doc = ezdxf.readfile(dxf_path)
        joined = " ".join(e.dxf.text for e in doc.modelspace().query("TEXT"))
        assert STUDENT_ID in joined, f"Missing student ID in {dxf_path}"
        assert STUDENT_NAME in joined, f"Missing student name in {dxf_path}"
        assert ASSIGNMENT_DATE_DISPLAY in joined, f"Missing date in {dxf_path}"


def test_hw2_a4_origin_and_layer(generated_files):
    dxf_a4 = OUT_DIR / "第2次作业" / f"第2次作业_2_{STUDENT_FILE_TAG}.dxf"
    assert dxf_a4.exists()
    doc = ezdxf.readfile(dxf_a4)
    polys = list(doc.modelspace().query("LWPOLYLINE"))
    assert len(polys) == 1
    pts = [(round(p[0], 3), round(p[1], 3)) for p in polys[0].get_points("xy")]
    assert (0.0, 0.0) in pts
    assert (297.0, 210.0) in pts
    assert polys[0].dxf.layer == L_THIN


def test_hw3_title_block_clean_and_contains_student_info(generated_files):
    dxf_hw3 = OUT_DIR / "第3次作业" / f"第3次作业_{STUDENT_FILE_TAG}.dxf"
    doc = ezdxf.readfile(dxf_hw3)
    texts = [e.dxf.text for e in doc.modelspace().query("TEXT")]
    assert STUDENT_NAME in texts
    assert STUDENT_ID in texts
    assert ASSIGNMENT_DATE_DISPLAY in texts
    assert "设计" in texts
    assert "设计证号" in texts
    assert "日期" in texts
    joined = " ".join(texts)
    for forbidden in ("教学实训", "水利水电", "水利工程CAD", "课本P"):
        assert forbidden not in joined, f"Unexpected text in title block: {forbidden}"


def test_hw9_and_hw10_1_have_dimensions(generated_files):
    for folder in ("第9-1次作业", "第9-2次作业", "第10-1次作业", "作业4"):
        dxfs = list((OUT_DIR / folder).rglob("*.dxf"))
        assert dxfs
        total_dims = sum(len(list(ezdxf.readfile(p).modelspace().query("DIMENSION"))) for p in dxfs)
        assert total_dims > 10, f"Expected dimensions in {folder}, got {total_dims}"


def test_hw15_and_hw16_have_section_hatches_and_layers(generated_files):
    for folder in ("作业15", "作业16"):
        dxfs = list((OUT_DIR / folder).rglob("*.dxf"))
        assert dxfs
        total_hatches = sum(len(list(ezdxf.readfile(p).modelspace().query("HATCH"))) for p in dxfs)
        assert total_hatches >= 5, f"Expected section hatches in {folder}, got {total_hatches}"
