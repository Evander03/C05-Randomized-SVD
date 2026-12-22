"""
Automated Structural, Geometry, Asset & Numerical Consistency Validator for the 15-Slide Deck.
Runs after assemble_pptx.py to catch missing charts, out-of-bounds shapes, empty speaker notes,
or numerical drift before exporting PowerPoint PNG previews.
"""

import json
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation

DECK_DIR = Path(__file__).resolve().parent
REPO_ROOT = DECK_DIR.parents[2]
PPTX_PATH = REPO_ROOT / "docs" / "slides" / "C05_Randomized_SVD_Presentation.pptx"

if str(DECK_DIR) not in sys.path:
    sys.path.insert(0, str(DECK_DIR))

from chart_specs import CHART_SPECS, MANIFEST_PATH
from metrics import load_all_metrics
from ppt_theme import CANVAS_H, CANVAS_W, TOTAL_PAGES

EMU_PER_INCH = 914400.0


def validate() -> int:
    errors = []
    warnings = []

    if not PPTX_PATH.exists():
        print(f"[FAIL] PPTX not found: {PPTX_PATH}")
        return 1

    # 1. Verify chart manifest & exact pixel dimensions
    if not MANIFEST_PATH.exists():
        errors.append(f"Chart manifest missing: {MANIFEST_PATH}")
    else:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for cid, spec in CHART_SPECS.items():
            if cid not in manifest:
                errors.append(f"Manifest missing chart_id: {cid}")
            if not spec.path.exists():
                errors.append(f"Chart PNG missing: {spec.path}")
            else:
                with Image.open(spec.path) as im:
                    w_px, h_px = im.size
                if abs(w_px - spec.width_px) > 2 or abs(h_px - spec.height_px) > 2:
                    errors.append(
                        f"Chart {cid} pixel mismatch: got {w_px}x{h_px}, expected {spec.width_px}x{spec.height_px}"
                    )

    # 2. Load PPTX & verify slide count, canvas size, bounds, notes, and text markers
    prs = Presentation(str(PPTX_PATH))
    if len(prs.slides) != TOTAL_PAGES:
        errors.append(f"Slide count mismatch: got {len(prs.slides)}, expected {TOTAL_PAGES}")

    w_in = prs.slide_width / EMU_PER_INCH
    h_in = prs.slide_height / EMU_PER_INCH
    if abs(w_in - CANVAS_W) > 0.02 or abs(h_in - CANVAS_H) > 0.02:
        errors.append(f"Canvas size mismatch: {w_in:.3f}x{h_in:.3f} in")

    all_text_by_slide = {}
    picture_count = 0

    for idx, slide in enumerate(prs.slides, start=1):
        slide_texts = []
        # Speaker notes check
        note_txt = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            note_txt = slide.notes_slide.notes_text_frame.text.strip()
        if len(note_txt) < 40:
            errors.append(f"Slide {idx:02d}: speaker notes missing or too short ({len(note_txt)} chars)")

        for shp in slide.shapes:
            left = shp.left / EMU_PER_INCH
            top = shp.top / EMU_PER_INCH
            width = shp.width / EMU_PER_INCH
            height = shp.height / EMU_PER_INCH
            right = left + width
            bottom = top + height

            if left < -0.05 or top < -0.05 or right > CANVAS_W + 0.08 or bottom > CANVAS_H + 0.08:
                errors.append(
                    f"Slide {idx:02d}: shape '{shp.name}' out of bounds "
                    f"(L={left:.2f}, T={top:.2f}, R={right:.2f}, B={bottom:.2f})"
                )

            if shp.shape_type == 13:  # PICTURE
                picture_count += 1

            if shp.has_text_frame:
                slide_texts.append(shp.text_frame.text)
            if shp.has_table:
                for row in shp.table.rows:
                    for cell in row.cells:
                        slide_texts.append(cell.text)

        all_text_by_slide[idx] = "\n".join(slide_texts)

    if picture_count != len(CHART_SPECS):
        warnings.append(f"Embedded picture count is {picture_count} (expected {len(CHART_SPECS)} custom charts)")

    # 3. Key numerical & academic phrasing checks against single source of truth
    m = load_all_metrics(REPO_ROOT)
    full_text = "\n".join(all_text_by_slide.values())

    required_tokens = [
        ("P01", 1, "主奇异方向"),
        ("P06", 6, "162"),
        ("P09", 9, "27"),
        ("P11", 11, "33.64"),
        ("P12", 12, "82.40"),
        ("P12", 12, "0.201"),
        ("P13", 13, f"{m['primary_runtime_q2']['1000x800']['speedup']:.1f}"),
        ("P14", 14, "68"),
        ("P14", 14, f"{m['controlled_1000x800']['by_q'][2]['speedup']:.1f}"),
        ("P15", 15, "82.40"),
    ]
    for label, slide_num, token in required_tokens:
        if token not in all_text_by_slide.get(slide_num, ""):
            errors.append(f"{label} (Slide {slide_num:02d}) missing required verified token '{token}'")

    forbidden_phrases = [
        ("主成分", "Use '主奇异方向' instead of '主成分'"),
        ("162 个独立实验", "Use '162 条实验记录' instead of '162 个独立实验'"),
        ("无损复现", "Do not claim '无损复现' for runtime"),
    ]
    for phrase, reason in forbidden_phrases:
        if phrase in full_text:
            errors.append(f"Forbidden phrasing detected ('{phrase}'): {reason}")

    print(f"Slides: {len(prs.slides)} | Charts embedded: {picture_count} | Errors: {len(errors)} | Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR]  {e}")

    if errors:
        return 1
    print("[PASS] All structural, asset, bounds, notes & numerical consistency checks passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
