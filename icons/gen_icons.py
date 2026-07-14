from PIL import Image, ImageDraw

INK = (28, 26, 23, 255)
GOLD = (184, 134, 44, 255)
PINE = (63, 107, 79, 255)
BRICK = (165, 74, 52, 255)
PAPER = (250, 246, 238, 255)

def make_icon(size, path, padding_ratio=0.0):
    img = Image.new("RGBA", (size, size), INK)
    draw = ImageDraw.Draw(img)

    pad = size * padding_ratio
    top = pad + size * 0.08
    bottom = size - pad - size * 0.08
    cx = size / 2
    line_w = max(size * 0.05, 3)

    # three colored segments of the "metro line" motif
    seg_h = (bottom - top) / 3
    colors = [GOLD, PINE, BRICK]
    for i, color in enumerate(colors):
        y0 = top + i * seg_h
        y1 = top + (i + 1) * seg_h
        draw.line([(cx, y0), (cx, y1)], fill=color, width=int(line_w))

    # stop circles at each segment boundary
    r = size * 0.045
    for i in range(4):
        y = top + i * seg_h
        color = PAPER
        draw.ellipse([cx - r, y - r, cx + r, y + r], fill=color, outline=INK, width=max(int(size*0.012), 1))

    img.save(path)
    print("wrote", path, size)

make_icon(192, "icon-192.png")
make_icon(512, "icon-512.png")
make_icon(512, "icon-512-maskable.png", padding_ratio=0.15)
make_icon(180, "apple-touch-icon.png")
