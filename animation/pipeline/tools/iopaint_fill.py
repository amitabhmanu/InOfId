"""Optional LaMa inpainting through the IOPaint CLI (Apache 2.0).

Used by cut.py when `iopaint` is installed and its LaMa weights can be downloaded
(pip install iopaint; first run fetches the model from GitHub). Otherwise cut.py falls
back to OpenCV's Telea inpainting, which is fine for lettering on plain paper.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def fill(rgb, mask):
    if not shutil.which("iopaint"):
        raise RuntimeError("iopaint is not installed")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        Image.fromarray(rgb).save(td / "img.png")
        Image.fromarray((mask > 0).astype(np.uint8) * 255).save(td / "mask.png")
        subprocess.run(["iopaint", "run", "--model=lama", "--device=cpu", f"--image={td / 'img.png'}",
                        f"--mask={td / 'mask.png'}", f"--output={td / 'out'}"], check=True, capture_output=True)
        return np.asarray(Image.open(td / "out" / "img.png").convert("RGB"))
