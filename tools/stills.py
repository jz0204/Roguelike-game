"""Capture the two unedited screenshots in the guide, after the gameplay takes."""

import os
import shutil
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FILM = Path(os.environ.get("BELL_FILM", "/tmp/bell/film"))
URL = "http://127.0.0.1:" + os.environ.get("PORT", "3000") + "/"
DOCS.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),
        headless=True,
        args=["--disable-dev-shm-usage"],
    )
    p = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    p.goto(URL, timeout=90000)
    p.wait_for_selector(".title", timeout=90000)
    p.evaluate("document.fonts.ready")
    p.wait_for_timeout(1450)
    p.screenshot(path=DOCS / "Title.jpg", quality=94)
    b.close()
subprocess.run(
    [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-i",
        FILM / "wheel/0053.png",
        "-frames:v",
        "1",
        "-q:v",
        "2",
        "-pix_fmt",
        "yuvj444p",
        DOCS / "Foundry.jpg",
    ],
    check=True,
)
print("Captured the title and Bell Foundry at 1920 × 1080.")
