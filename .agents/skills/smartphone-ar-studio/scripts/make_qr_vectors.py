#!/usr/bin/env python3
"""
Pembuat Vektor Path QR SVG per Vanity Slug Kartu + Verifikasi Decode OpenCV.
Contoh:
  python make_qr_vectors.py --base-url https://projek.vercel.app --slugs pcfullsetup motherboard cpu --out qrs.json
"""
import argparse
import json
import re
import subprocess
import urllib.request
from pathlib import Path


QR_LIB_CACHE = Path(__file__).parent / "_qrcode.min.js"


def load_qr_js():
    if QR_LIB_CACHE.exists():
        return QR_LIB_CACHE.read_text(encoding="utf-8")
    js = urllib.request.urlopen("https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.min.js").read().decode("utf-8")
    QR_LIB_CACHE.write_text(js, encoding="utf-8")
    return js


def verify_qr_path(path_str: str, n: int, expected_url: str):
    try:
        import cv2
        import numpy as np
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    scale, quiet = 8, 4
    img = Image.new("L", ((n + quiet * 2) * scale, (n + quiet * 2) * scale), 255)
    draw = ImageDraw.Draw(img)
    for c_s, r_s in re.findall(r"M(\d+),(\d+)h1v1h-1z", path_str):
        x0 = (int(c_s) + quiet) * scale
        y0 = (int(r_s) + quiet) * scale
        draw.rectangle([x0, y0, x0 + scale - 1, y0 + scale - 1], fill=0)
    val, _, _ = cv2.QRCodeDetector().detectAndDecode(np.array(img))
    return val == expected_url


def main():
    p = argparse.ArgumentParser(description="Generate QR vector SVG paths per card vanity slug.")
    p.add_argument("--base-url", required=True, help="Misal: https://faj-ar.vercel.app")
    p.add_argument("--slugs", nargs="+", required=True, help="Daftar slug berurutan, mis: jantung paruparu otak")
    p.add_argument("--out", default="qr_vectors.json", help="File JSON output.")
    args = p.parse_args()

    base = args.base_url.rstrip("/")
    js = load_qr_js()
    results = {}

    for idx, slug in enumerate(args.slugs, start=1):
        code = f"{idx:02d}"
        clean_slug = slug.strip("/")
        url = f"{base}/{clean_slug}"
        tail = f"""
        const q = qrcode(0, 'M');
        q.addData({json.dumps(url)});
        q.make();
        const n = q.getModuleCount();
        const d = [];
        for (let r = 0; r < n; r++) {{
          for (let c = 0; c < n; c++) {{
            if (q.isDark(r, c)) d.push('M' + c + ',' + r + 'h1v1h-1z');
          }}
        }}
        process.stdout.write(JSON.stringify({{ n, url: {json.dumps(url)}, path: d.join('') }}));
        """
        data = json.loads(subprocess.check_output(["node", "-e", js + "\n" + tail], text=True))
        ok = verify_qr_path(data["path"], data["n"], url)
        results[code] = {"slug": clean_slug, "display_url": url.replace("https://", ""), **data, "verified_cv2": ok}
        print(f"CARD-{code} -> {url} ({data['n']}x{data['n']}, verified={ok})")

    out_path = Path(args.out)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved: {out_path.resolve()}")


if __name__ == "__main__":
    main()
