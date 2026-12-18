"""Hard synthetic Punjab plate generator.
Templates matched to real PR-LPCD samples: green Punjab strip left,
two-line back plate (letters + year small, digits big) and one-line front plate.
Labels: YOLO char boxes, classes 0-25 A-Z, 26-35 0-9, 36 PUNJAB strip.
"""
import random, string
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

NAMES = list(string.ascii_uppercase) + list(string.digits) + ['PUNJAB']
CLS = {c: i for i, c in enumerate(NAMES)}

FONTS = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
]

def _font(size, rng):
    import os
    paths = [f for f in FONTS if os.path.exists(f)]
    return ImageFont.truetype(rng.choice(paths), size)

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

def make_plate(rng):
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
        f1 = _font(int(H * rng.uniform(0.30, 0.36)), rng)
        b, xend = _draw_text(d, (x0, int(H * 0.06)), letters, f1, tracking=rng.randint(1, 5))
        boxes += b
        # year small at right of letters
        fy = _font(int(H * rng.uniform(0.16, 0.20)), rng)
        yx = min(xend + int(W * 0.05), W - int(W * 0.20))
        d.text((yx - int(W * 0.035), int(H * 0.16)), '·', font=fy, fill=(10, 10, 10))
        b, _ = _draw_text(d, (yx, int(H * 0.10)), year, fy, tracking=1)
        boxes += b
        size2 = int(H * rng.uniform(0.38, 0.46)); f2 = _font(size2, rng)
        while d.textlength(digits, font=f2) > W - x0 - int(W*0.16) and size2 > 16:
            size2 -= 4; f2 = _font(size2, rng)
        b, xend = _draw_text(d, (x0, int(H * 0.50)), digits, f2, tracking=rng.randint(2, 7))
        boxes += b
        if suffix:
            fs = _font(int(H * 0.26), rng)
            b, _ = _draw_text(d, (xend + 6, int(H * 0.62)), suffix, fs)
            boxes += b
    else:
        text = letters + digits + suffix
        size = int(H * rng.uniform(0.62, 0.78))
        f = _font(size, rng)
        # shrink to fit
        while d.textlength(text, font=f) > W - x0 - 12 and size > 18:
            size -= 4; f = _font(size, rng)
        b, _ = _draw_text(d, (x0, int(H * 0.12)), text, f, tracking=rng.randint(1, 4))
        boxes += b
        if rng.random() < 0.5:  # small year top-right
            fy = _font(int(H * 0.24), rng)
            b, _ = _draw_text(d, (W - int(W * 0.13), int(H * 0.06)), year, fy, tracking=1)
            boxes += b
    return img, boxes

def degrade(img, boxes, rng):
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
        arr += np.random.normal(0, rng.uniform(4, 18), arr.shape)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if rng.random() < 0.55:
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.6, 2.2)))
    if rng.random() < 0.35:  # downscale-upscale (distance/compression)
        s = rng.uniform(0.35, 0.7)
        img = img.resize((max(8, int(W * s)), max(8, int(H * s)))).resize((W, H))
    if rng.random() < 0.3:  # grayscale-ish
        img = img.convert('L').convert('RGB')
    return img, boxes

def generate(rng):
    img, boxes = make_plate(rng)
    img, boxes = degrade(img, boxes, rng)
    W, H = img.size
    lines = []
    for ch, x0, y0, x1, y1 in boxes:
        x0, x1 = max(0, x0), min(W, x1); y0, y1 = max(0, y0), min(H, y1)
        if x1 - x0 < 3 or y1 - y0 < 3:
            continue
        lines.append(f"{CLS[ch]} {(x0+x1)/2/W:.6f} {(y0+y1)/2/H:.6f} {(x1-x0)/W:.6f} {(y1-y0)/H:.6f}")
    return img, lines

if __name__ == '__main__':
    rng = random.Random(42); np.random.seed(42)
    W, H = 360, 240
    sheet = Image.new('RGB', (W * 3, H * 4), 'white')
    for i in range(12):
        img, lines = generate(rng)
        print(i, len(lines), 'boxes')
        im = img.copy(); im.thumbnail((W - 8, H - 8))
        sheet.paste(im, ((i % 3) * W + 4, (i // 3) * H + 4))
    sheet.save('/home/hatch/workspace/punjab-plate-training/hard_synth_sample.png')
    print('saved sample')
