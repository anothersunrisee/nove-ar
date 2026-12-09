#!/usr/bin/env python3
"""
Generator Lembar Cetak A3+ (31.5 x 47.0 cm @ 300 DPI) Bolak-Balik Presisi (Duplex Imposition).
Menempatkan Sisi Depan (Halaman 1) & Sisi Belakang (Halaman 2, cermin horizontal exact-match)
secara simetris tepat terhadap titik tengah kertas A3+, lengkap dengan crop marks & crosshair registrasi.
"""
import argparse
import glob
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DPI = 300
CM_TO_PX = DPI / 2.54

A3P_W_CM = 31.5
A3P_H_CM = 47.0
SHEET_W = round(A3P_W_CM * CM_TO_PX)  # 3720 px
SHEET_H = round(A3P_H_CM * CM_TO_PX)  # 5551 px


def mm_to_px(mm: float) -> int:
    return round((mm / 10.0) * CM_TO_PX)


def draw_crop_marks(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, offset: int = 8, length: int = 28):
    col = (20, 24, 34)
    # 4 corners: top-left, top-right, bottom-left, bottom-right hairline crop ticks OUTSIDE card cutline
    corners = [
        (x, y, -1, -1),
        (x + w, y, 1, -1),
        (x, y + h, -1, 1),
        (x + w, y + h, 1, 1),
    ]
    for cx, cy, dx, dy in corners:
        # Horizontal tick
        draw.line([(cx + dx * offset, cy), (cx + dx * (offset + length), cy)], fill=col, width=2)
        # Vertical tick
        draw.line([(cx, cy + dy * offset), (cx, cy + dy * (offset + length))], fill=col, width=2)


def draw_reg_cross(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 24):
    col = (14, 116, 144)
    draw.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], outline=col, width=2)
    draw.line([(cx - r, cy), (cx + r, cy)], fill=col, width=2)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=col, width=2)


def _nat_key(p: Path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def load_ordered_images(target: str):
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    p = Path(target)
    if p.is_dir():
        return sorted([f for f in p.iterdir() if f.is_file() and f.suffix.lower() in exts], key=_nat_key)
    if p.is_file() and p.suffix.lower() in exts:
        return [p]
    matches = [Path(m) for m in glob.glob(target) if Path(m).is_file() and Path(m).suffix.lower() in exts]
    return sorted(matches, key=_nat_key)


def get_label_font(size: int = 22):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def fit_card_300dpi(img_path: Path, card_w: int, card_h: int, radius_bleed: bool = False) -> Image.Image:
    im = Image.open(img_path).convert("RGBA")
    # Flatten onto crisp light card margin plate (#FFFFFF or Platinum Pearl) for duplex clean edge
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    comp = Image.alpha_composite(bg, im).convert("RGB")
    if comp.size != (card_w, card_h):
        comp = comp.resize((card_w, card_h), Image.Resampling.LANCZOS)
    return comp


def build_imposition(
    front_paths: list[Path],
    back_paths: list[Path],
    out_pdf: Path,
    cols: int = 3,
    rows: int = 2,
    card_w_mm: float = 80.0,
    card_h_mm: float = 120.0,
    gutter_mm: float = 6.0,
    flip: str = "long",
    preview_dir: Path | None = None,
):
    card_w = mm_to_px(card_w_mm)
    card_h = mm_to_px(card_h_mm)
    gutter = mm_to_px(gutter_mm)

    grid_w = cols * card_w + (cols - 1) * gutter
    grid_h = rows * card_h + (rows - 1) * gutter
    if grid_w > SHEET_W - mm_to_px(10) or grid_h > SHEET_H - mm_to_px(10):
        raise ValueError(
            f"Grid {cols}x{rows} ({grid_w}x{grid_h} px) melebihi area aman kertas A3+ ({SHEET_W}x{SHEET_H} px)."
        )

    # Exact symmetrical margins around sheet center!
    margin_x = (SHEET_W - grid_w) // 2
    margin_y = (SHEET_H - grid_h) // 2

    slots_per_sheet = cols * rows
    total_cards = len(front_paths)
    if len(back_paths) == 1 and total_cards > 1:
        back_paths = back_paths * total_cards
    if len(back_paths) != total_cards:
        raise ValueError(f"Jumlah front ({total_cards}) tidak sama dengan back ({len(back_paths)}).")

    pdf_pages = []
    sheet_idx = 0

    for start in range(0, total_cards, slots_per_sheet):
        sheet_idx += 1
        chunk_f = front_paths[start:start + slots_per_sheet]
        chunk_b = back_paths[start:start + slots_per_sheet]

        page_front = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        page_back = Image.new("RGB", (SHEET_W, SHEET_H), (255, 255, 255))
        df = ImageDraw.Draw(page_front)
        db = ImageDraw.Draw(page_back)

        # Symmetrical registration crosshairs on both sheets (0-px mirror invariant)
        reg_y_top = margin_y // 2
        reg_y_bot = SHEET_H - reg_y_top
        for reg_x in (SHEET_W // 2 - mm_to_px(110), SHEET_W // 2 + mm_to_px(110)):
            draw_reg_cross(df, reg_x, reg_y_top)
            draw_reg_cross(df, reg_x, reg_y_bot)
            draw_reg_cross(db, reg_x, reg_y_top)
            draw_reg_cross(db, reg_x, reg_y_bot)

        # Subtle label strictly outside cut margins (does NOT affect registration)
        font = get_label_font(22)
        df.text((margin_x, max(16, reg_y_top - 48)), f"A3+ 31.5x47.0 cm @ 300 DPI | SISI DEPAN (SHEET {sheet_idx}) | FLIP={flip.upper()} | POTONG DI GARIS CROP", fill=(80, 90, 105), font=font)
        db.text((margin_x, max(16, reg_y_top - 48)), f"A3+ 31.5x47.0 cm @ 300 DPI | SISI BELAKANG MIRROR (SHEET {sheet_idx}) | FLIP={flip.upper()} | POTONG DI GARIS CROP", fill=(80, 90, 105), font=font)

        for i, (fp, bp) in enumerate(zip(chunk_f, chunk_b)):
            r = i // cols
            c = i % cols
            fx = margin_x + c * (card_w + gutter)
            fy = margin_y + r * (card_h + gutter)

            card_f_img = fit_card_300dpi(fp, card_w, card_h)
            page_front.paste(card_f_img, (fx, fy))
            draw_crop_marks(df, fx, fy, card_w, card_h)

            if flip == "long":
                # Exact 0-px horizontal mirror across SHEET_W center (handles odd/even grid parity cleanly)
                bx = SHEET_W - (fx + card_w)
                by = fy
                card_b_img = fit_card_300dpi(bp, card_w, card_h)
            else:  # short-edge tumble flip
                bx = fx
                by = SHEET_H - (fy + card_h)
                card_b_img = fit_card_300dpi(bp, card_w, card_h).rotate(180)

            page_back.paste(card_b_img, (bx, by))
            draw_crop_marks(db, bx, by, card_w, card_h)

        if preview_dir:
            preview_dir.mkdir(parents=True, exist_ok=True)
            page_front.save(preview_dir / f"sheet_{sheet_idx}_front_300dpi.png", dpi=(DPI, DPI))
            page_back.save(preview_dir / f"sheet_{sheet_idx}_back_300dpi.png", dpi=(DPI, DPI))

        pdf_pages.extend([page_front, page_back])

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf_pages[0].save(
        out_pdf,
        "PDF",
        resolution=float(DPI),
        save_all=True,
        append_images=pdf_pages[1:],
    )

    print("=== A3+ DUPLEX IMPOSITION COMPLETE ===")
    print(f"Kertas A3+      : {A3P_W_CM} x {A3P_H_CM} cm ({SHEET_W} x {SHEET_H} px @ {DPI} DPI)")
    print(f"Ukuran Kartu    : {card_w_mm/10:.1f} x {card_h_mm/10:.1f} cm ({card_w} x {card_h} px)")
    print(f"Grid & Margin   : {cols} col x {rows} row | gutter={gutter_mm}mm | margin_x={margin_x/CM_TO_PX:.2f}cm | margin_y={margin_y/CM_TO_PX:.2f}cm")
    print(f"Duplex Mode     : {flip}-edge flip | Halaman PDF: {len(pdf_pages)} (Depan/Belakang selang-seling)")
    print(f"Output PDF      : {out_pdf.resolve()}")


def main():
    p = argparse.ArgumentParser(description="Susun flashcard depan-belakang ke lembar cetak A3+ (31.5x47 cm @ 300 DPI) presisi.")
    p.add_argument("--front", required=True, help="Folder gambar kartu depan berurutan (mis. CARD-01..06.png).")
    p.add_argument("--back", required=True, help="Folder gambar kartu belakang berurutan (1 file universal atau sejumlah front).")
    p.add_argument("--out", required=True, help="Path file PDF output siap cetak.")
    p.add_argument("--cols", type=int, default=3)
    p.add_argument("--rows", type=int, default=2)
    p.add_argument("--card-w-mm", type=float, default=80.0)
    p.add_argument("--card-h-mm", type=float, default=120.0)
    p.add_argument("--gutter-mm", type=float, default=6.0)
    p.add_argument("--flip", choices=["long", "short"], default="long")
    p.add_argument("--preview-dir", default="", help="Opsional: simpan PNG per halaman untuk dicek.")
    args = p.parse_args()

    fronts = load_ordered_images(args.front)
    backs = load_ordered_images(args.back)
    if not fronts or not backs:
        raise SystemExit("Folder front/back kosong atau tidak valid.")

    build_imposition(
        fronts,
        backs,
        Path(args.out),
        cols=args.cols,
        rows=args.rows,
        card_w_mm=args.card_w_mm,
        card_h_mm=args.card_h_mm,
        gutter_mm=args.gutter_mm,
        flip=args.flip,
        preview_dir=Path(args.preview_dir) if args.preview_dir else None,
    )


if __name__ == "__main__":
    main()
