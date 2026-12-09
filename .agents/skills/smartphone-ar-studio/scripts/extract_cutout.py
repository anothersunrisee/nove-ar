#!/usr/bin/env python3
"""
Ekstraktor Cutout PNG Transparan Bersih dari ilustrasi berlatar solid/gradien/komik.
Menghapus latar dari tepi gambar dengan BFS agar detail di bagian tengah objek tetap aman,
lalu melakukan tight crop berpadding halus.
"""
import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image


def extract_clean_cutout(src: Path, dst: Path, tol: int = 38, pad: int = 8):
    im = Image.open(src).convert("RGBA")
    arr = np.array(im)
    h, w = arr.shape[:2]
    rgb = arr[:, :, :3].astype(np.int16)

    # Estimasi warna latar dominan di 4 sudut luar
    corners = np.vstack([
        rgb[0:8, 0:8].reshape(-1, 3),
        rgb[0:8, w - 8:w].reshape(-1, 3),
        rgb[h - 8:h, 0:8].reshape(-1, 3),
        rgb[h - 8:h, w - 8:w].reshape(-1, 3),
    ])
    bg_samples = np.unique(corners // 16 * 16, axis=0)

    vis = np.zeros((h, w), dtype=bool)
    q = deque()

    def is_bg_pixel(y, x):
        if arr[y, x, 3] < 40:
            return True
        px = rgb[y, x]
        # Jangan makan outline tinta gelap (#0F172A) atau warna sangat gelap
        if px.max() < 65:
            return False
        diffs = np.abs(bg_samples - px).max(axis=1)
        return diffs.min() <= tol

    # Seed dari seluruh 4 sisi tepi luar
    for x in range(w):
        for y in (0, h - 1):
            if not vis[y, x] and is_bg_pixel(y, x):
                vis[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not vis[y, x] and is_bg_pixel(y, x):
                vis[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx]:
                if is_bg_pixel(ny, nx):
                    vis[ny, nx] = True
                    q.append((ny, nx))

    arr[:, :, 3] = np.where(vis, 0, arr[:, :, 3])
    out = Image.fromarray(arr)
    bb = out.getbbox()
    if bb:
        x0, y0, x1, y1 = bb
        out = out.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))

    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst)
    print(f"Cutout saved: {dst} ({out.size[0]}x{out.size[1]})")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Bersihkan background ilustrasi jadi cutout PNG transparan.")
    p.add_argument("--input", required=True, help="Path gambar input.")
    p.add_argument("--output", required=True, help="Path PNG cutout output.")
    p.add_argument("--tol", type=int, default=38, help="Toleransi kemiripan warna background tepi (default 38).")
    p.add_argument("--pad", type=int, default=8, help="Padding transparan tepi setelah trim (default 8).")
    args = p.parse_args()
    extract_clean_cutout(Path(args.input), Path(args.output), tol=args.tol, pad=args.pad)
