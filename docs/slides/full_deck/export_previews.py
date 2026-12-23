"""
Export all 15 slides of C05_Randomized_SVD_Presentation.pptx to 1920x1080 PNG previews
and a companion PDF using local Microsoft PowerPoint COM automation (late binding).
"""

import os
import sys
from pathlib import Path

import pythoncom
import win32com.client

DECK_DIR = Path(__file__).resolve().parent
REPO_ROOT = DECK_DIR.parents[2]
PPTX_PATH = REPO_ROOT / "docs" / "slides" / "C05_Randomized_SVD_Presentation.pptx"
OUT_DIR = DECK_DIR / "output"
PREVIEW_DIR = OUT_DIR / "previews"
PDF_PATH = OUT_DIR / "C05_Randomized_SVD_Presentation.pdf"


def export_all():
    if not PPTX_PATH.exists():
        raise FileNotFoundError(f"PPTX not found: {PPTX_PATH}")

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    # Clean stale preview PNGs
    for old in PREVIEW_DIR.glob("*.png"):
        old.unlink()
    for old in PREVIEW_DIR.glob("*.PNG"):
        old.unlink()

    pythoncom.CoInitialize()
    app = None
    pres = None
    try:
        app = win32com.client.DispatchEx("PowerPoint.Application")
        # Keep PowerPoint hidden/minimized if allowed; WithWindow=False avoids focus hijack
        abs_pptx = os.path.abspath(str(PPTX_PATH))
        pres = app.Presentations.Open(abs_pptx, ReadOnly=True, Untitled=False, WithWindow=False)

        n_slides = pres.Slides.Count
        for idx in range(1, n_slides + 1):
            out_png = os.path.abspath(str(PREVIEW_DIR / f"Slide{idx:02d}.png"))
            pres.Slides(idx).Export(out_png, "PNG", 1920, 1080)

        # Export companion PDF (ppSaveAsPDF = 32)
        pres.SaveAs(os.path.abspath(str(PDF_PATH)), 32)
        print(f"[OK] Exported {n_slides} PNG previews -> {PREVIEW_DIR}")
        print(f"[OK] Exported companion PDF -> {PDF_PATH}")
    finally:
        if pres is not None:
            try:
                pres.Close()
            except Exception:
                pass
        if app is not None:
            try:
                app.Quit()
            except Exception:
                pass
        pythoncom.CoUninitialize()


if __name__ == "__main__":
    export_all()
