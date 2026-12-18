"""Hard synthetic Punjab plate generator.
Templates matched to real PR-LPCD samples: green Punjab strip left,
two-line back plate (letters + year small, digits big) and one-line front plate.
Labels: YOLO char boxes, classes 0-25 A-Z, 26-35 0-9, 36 PUNJAB strip.
"""
import argparse
import hashlib
import json
import os
import random
import string
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DATASET_VERSION = "1.1.0"

NAMES = list(string.ascii_uppercase) + list(string.digits) + ['PUNJAB']
CLS = {c: i for i, c in enumerate(NAMES)}

# Cross-platform candidates, in preference order. Set PLATE_FONT (or pass
# --font) to pin an exact font file for byte-for-byte reproducibility.
FONTS = [
    'C:/Windows/Fonts/arialbd.ttf',
    'C:/Windows/Fonts/arial.ttf',
    '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
    '/Library/Fonts/Arial Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
]

def available_fonts(extra=()):
    """Return existing font paths from --font/PLATE_FONT plus fallbacks."""
    candidates = list(extra)
    if os.environ.get('PLATE_FONT'):
        candidates.append(os.environ['PLATE_FONT'])
    candidates += FONTS
    seen, found = set(), []
    for path in candidates:
        if path and path not in seen and os.path.exists(path):
            seen.add(path)
            found.append(path)
    return found

def _font(size, rng, font_paths=()):
    paths = available_fonts(font_paths)
    if paths:
        return ImageFont.truetype(rng.choice(paths), size)
    # Last resort: Pillow's bundled font (bitmap on old Pillow, scalable on
    # Pillow >= 10.1 when size is given). Never crash for a missing font.
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()

def _draw_text(draw, xy, text, font, fill=(10, 10, 10), tracking=2):
    """Draw text char by char, return list of (char, x0,y0,x1,y1)."""
    x, y = xy
    boxes = []
    for ch in text:
        if ch == ' ':
            x += font.size // 3
            continue
        bbox = draw.textbbox((x, y), ch, font=font)
        draw.text((x, y), ch, font=font, fill=fill)
        boxes.append((ch, bbox[0], bbox[1], bbox[2], bbox[3]))
        x = bbox[2] + tracking
    return boxes, x

def make_plate(rng, font_paths=()):
    two_line = rng.random() < 0.65
    W = rng.choice([416, 440, 470, 500])
    H = int(W * (rng.uniform(0.72, 0.92) if two_line else rng.uniform(0.30, 0.42)))
    bg = rng.choice([(245, 245, 240), (238, 238, 232), (250, 250, 248), (230, 232, 228)])
    img = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(img)
    # border
    d.rectangle([2, 2, W - 3, H - 3], outline=(30, 30, 30), width=rng.choice([2, 3, 4]))
    # green Punjab strip
    strip_w = int(W * rng.uniform(0.13, 0.18))
    green = rng.choice([(0, 128, 64), (0, 140, 70), (16, 120, 60), (0, 110, 55)])
    d.rectangle([3, 3, strip_w, H - 3], fill=green)
    # wheat-ish scribble + PUNJAB text vertical space
    for _ in range(14):
        x = rng.randint(6, max(7, strip_w - 6)); y = rng.randint(6, H - 30)
        d.line([x, y, x + rng.randint(-4, 4), y + rng.randint(10, 26)],
               fill=rng.choice([(240, 200, 60), (250, 220, 120), (255, 255, 255)]), width=2)
    boxes = [('PUNJAB', 3, 3, strip_w, H - 3)]

    # plate text: mostly Lahore-style LE/LEA/LEB + year, sometimes general 3 letters
    if rng.random() < 0.7:
        letters = rng.choice(['LE', 'LEA', 'LEB', 'LEC', 'LED', 'LEF', 'LEH', 'LEJ', 'LEK', 'LEL'])
    else:
        letters = ''.join(rng.choice(string.ascii_uppercase) for _ in range(rng.choice([2, 3, 3])))
    year = f"{rng.randint(5, 25):02d}"
    digits = str(rng.randint(1, 9999)).zfill(rng.choice([3, 4, 4]))
    suffix = rng.choice(['', '', '', 'A', 'B'])

    x0 = strip_w + int(W * 0.04)
    if two_line:
        f1 = _font(int(H * rng.uniform(0.30, 0.36)), rng, font_paths)
        b, xend = _draw_text(d, (x0, int(H * 0.06)), letters, f1, tracking=rng.randint(1, 5))
        boxes += b
        # year small at right of letters
        fy = _font(int(H * rng.uniform(0.16, 0.20)), rng, font_paths)
        yx = min(xend + int(W * 0.05), W - int(W * 0.20))
        d.text((yx - int(W * 0.035), int(H * 0.16)), '·', font=fy, fill=(10, 10, 10))
        b, _ = _draw_text(d, (yx, int(H * 0.10)), year, fy, tracking=1)
        boxes += b
        size2 = int(H * rng.uniform(0.38, 0.46)); f2 = _font(size2, rng, font_paths)
        while d.textlength(digits, font=f2) > W - x0 - int(W*0.16) and size2 > 16:
            size2 -= 4; f2 = _font(size2, rng, font_paths)
        b, xend = _draw_text(d, (x0, int(H * 0.50)), digits, f2, tracking=rng.randint(2, 7))
        boxes += b
        if suffix:
            fs = _font(int(H * 0.26), rng, font_paths)
            b, _ = _draw_text(d, (xend + 6, int(H * 0.62)), suffix, fs)
            boxes += b
    else:
        text = letters + digits + suffix
        size = int(H * rng.uniform(0.62, 0.78))
        f = _font(size, rng, font_paths)
        # shrink to fit
        while d.textlength(text, font=f) > W - x0 - 12 and size > 18:
            size -= 4; f = _font(size, rng, font_paths)
        b, _ = _draw_text(d, (x0, int(H * 0.12)), text, f, tracking=rng.randint(1, 4))
        boxes += b
        if rng.random() < 0.5:  # small year top-right
            fy = _font(int(H * 0.24), rng, font_paths)
            b, _ = _draw_text(d, (W - int(W * 0.13), int(H * 0.06)), year, fy, tracking=1)
            boxes += b
    return img, boxes

def degrade(img, boxes, rng, np_rng=None):
    W, H = img.size
    # rotate with expanded canvas, transform boxes approx via corner rotation
    if rng.random() < 0.75:
        ang = rng.uniform(-9, 9)
        rad = np.deg2rad(ang)
        rot = img.rotate(ang, expand=True, fillcolor=(rng.randint(0, 60),) * 3)
        # transform points: PIL rotate is CCW around center; compute offset
        cx, cy = W / 2, H / 2
        ncx, ncy = rot.size[0] / 2, rot.size[1] / 2
        new_boxes = []
        for ch, x0, y0, x1, y1 in boxes:
            pts = []
            for (x, y) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
                dx, dy = x - cx, y - cy
                rx = dx * np.cos(rad) + dy * np.sin(rad)
                ry = -dx * np.sin(rad) + dy * np.cos(rad)
                pts.append((rx + ncx, ry + ncy))
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            new_boxes.append((ch, min(xs), min(ys), max(xs), max(ys)))
        img, boxes = rot, new_boxes
        W, H = img.size
    arr = np.asarray(img).astype(np.float32)
    # brightness / contrast / night
    arr = arr * rng.uniform(0.45, 1.15) + rng.uniform(-25, 25)
    # noise + speckle dirt
    if rng.random() < 0.8:
        noise = (np_rng or np.random.default_rng()).normal(0, rng.uniform(4, 18), arr.shape)
        arr += noise
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if rng.random() < 0.55:
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.6, 2.2)))
    if rng.random() < 0.35:  # downscale-upscale (distance/compression)
        s = rng.uniform(0.35, 0.7)
        img = img.resize((max(8, int(W * s)), max(8, int(H * s)))).resize((W, H))
    if rng.random() < 0.3:  # grayscale-ish
        img = img.convert('L').convert('RGB')
    return img, boxes

def generate(rng, np_rng=None, font_paths=()):
    img, boxes = make_plate(rng, font_paths)
    img, boxes = degrade(img, boxes, rng, np_rng)
    W, H = img.size
    lines = []
    for ch, x0, y0, x1, y1 in boxes:
        x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
        if x1 - x0 < 3 or y1 - y0 < 3:
            continue
        lines.append(f"{CLS[ch]} {(x0+x1)/2/W:.6f} {(y0+y1)/2/H:.6f} {(x1-x0)/W:.6f} {(y1-y0)/H:.6f}")
    return img, lines

def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def make_splits(names, seed, ratios=(0.8, 0.1, 0.1)):
    """Deterministic train/val/test split of file names for a given seed."""
    if abs(sum(ratios) - 1.0) > 1e-9 or any(r < 0 for r in ratios):
        raise ValueError("split ratios must be non-negative and sum to 1")
    shuffled = list(names)
    random.Random(seed).shuffle(shuffled)
    n = len(shuffled)
    n_train = int(n * ratios[0])
    n_val = int(n * ratios[1])
    return {
        "train": sorted(shuffled[:n_train]),
        "val": sorted(shuffled[n_train:n_train + n_val]),
        "test": sorted(shuffled[n_train + n_val:]),
    }

def generate_dataset(count, output_dir, seed=42, font_paths=(),
                     ratios=(0.8, 0.1, 0.1)):
    """Generate `count` plates + YOLO labels, splits and manifest.json.

    Same seed + same Pillow/NumPy/font set reproduces the same dataset.
    Returns the manifest dict.
    """
    if count < 1:
        raise ValueError("count must be >= 1")
    out = Path(output_dir)
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    fonts = available_fonts(font_paths)
    class_counts = Counter()
    files = []
    for i in range(count):
        img, lines = generate(rng, np_rng, font_paths)
        stem = f"plate_{i:06d}"
        img_path = out / "images" / f"{stem}.jpg"
        lbl_path = out / "labels" / f"{stem}.txt"
        img.save(img_path, quality=92)
        lbl_path.write_text("\n".join(lines) + ("\n" if lines else ""))
        for line in lines:
            class_counts[NAMES[int(line.split()[0])]] += 1
        files.append({
            "image": f"images/{stem}.jpg",
            "label": f"labels/{stem}.txt",
            "image_sha256": _sha256(img_path),
            "label_sha256": _sha256(lbl_path),
            "width": img.size[0],
            "height": img.size[1],
            "boxes": len(lines),
        })
    splits = make_splits([f"plate_{i:06d}" for i in range(count)], seed, ratios)
    for split, stems in splits.items():
        (out / f"{split}.txt").write_text(
            "".join(f"images/{stem}.jpg\n" for stem in stems))
    (out / "dataset.yaml").write_text(
        "path: .\ntrain: train.txt\nval: val.txt\ntest: test.txt\n"
        f"nc: {len(NAMES)}\nnames: {NAMES}\n")
    manifest = {
        "dataset": "hard-synthetic-punjab-plates",
        "version": DATASET_VERSION,
        "kind": "synthetic",
        "seed": seed,
        "count": count,
        "split_ratios": {"train": ratios[0], "val": ratios[1], "test": ratios[2]},
        "split_counts": {k: len(v) for k, v in splits.items()},
        "classes": NAMES,
        "class_counts": dict(sorted(class_counts.items())),
        "fonts_available": fonts,
        "font_fallback": "Pillow load_default" if not fonts else None,
        "annotation_format": "YOLO: class cx cy w h (normalised 0-1)",
        "files": files,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate hard synthetic Punjab plate images with "
                    "YOLO character labels, reproducible splits and a manifest.")
    parser.add_argument("--seed", type=int, default=42,
                        help="random seed (default: 42)")
    parser.add_argument("--count", type=int, default=12,
                        help="number of plates to generate (default: 12)")
    parser.add_argument("--output-dir", default="output/hard_synthetic",
                        help="output directory (default: output/hard_synthetic)")
    parser.add_argument("--font", action="append", default=[],
                        help="font file to prefer; repeatable. "
                             "Falls back to system fonts, then Pillow default.")
    parser.add_argument("--train-ratio", type=float, default=0.8)
    parser.add_argument("--val-ratio", type=float, default=0.1)
    parser.add_argument("--test-ratio", type=float, default=0.1)
    args = parser.parse_args(argv)
    manifest = generate_dataset(
        args.count, args.output_dir, seed=args.seed, font_paths=args.font,
        ratios=(args.train_ratio, args.val_ratio, args.test_ratio))
    print(f"generated {manifest['count']} plates (seed={args.seed}) "
          f"in {args.output_dir}")
    print(f"splits: {manifest['split_counts']}")
    print(f"manifest: {args.output_dir}/manifest.json")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
