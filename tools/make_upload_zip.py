"""Makes a ZIP of the finished website for hosts where you upload files by hand
(GoDaddy cPanel, Hostinger hPanel). Run after `python build.py`:
    python tools/make_upload_zip.py
Output: Handover/biomerck-site-upload.zip. Upload it to public_html and click Extract.
"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "Handover" / "biomerck-site-upload.zip"

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    n = 0
    for f in sorted(SITE.rglob("*")):
        if f.is_file() and not f.name.startswith(("_probe", "_q_", "_t")):
            z.write(f, f.relative_to(SITE).as_posix())  # files sit at the ZIP root, ready for public_html
            n += 1
print(f"Wrote {OUT} with {n} files")
