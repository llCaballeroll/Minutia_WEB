"""Regenera los iconos y las imágenes para compartir del sitio de Minutia.

Fuente única: assets/img/source/icon.png (cuadrado, ideal 1024 px; sirve desde 512).
Para cambiar el ícono: reemplaza ese archivo y corre

    python3 -m venv .venv && .venv/bin/pip install pillow   # solo la primera vez
    .venv/bin/python tools/make_assets.py

Genera:
    assets/img/icon-32.png, icon-180.png, icon-192.png, icon-512.png
    assets/img/og-image.jpg     (1200x630, lema en inglés)
    assets/img/og-image-es.jpg  (1200x630, lema en español)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")
SOURCE = os.path.join(IMG, "source", "icon.png")

BG = (11, 13, 18)          # #0B0D12
BLUE = (20, 132, 255)      # #1484FF
INDIGO = (64, 52, 220)     # #4034DC
CHAMPAGNE = (217, 192, 140)  # #D9C08C
WHITE = (245, 246, 248)
MUTED = (161, 166, 179)

FONT_CANDIDATES = [
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial.ttf",
]

OG = {
    "og-image.jpg": ("Every detail. Every decision.", "AI meeting minutes for iPhone, Mac and Apple Watch"),
    "og-image-es.jpg": ("Cada detalle. Cada acuerdo.", "Minutas con IA para iPhone, Mac y Apple Watch"),
}


def font(size, weight=600):
    for path in FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        try:
            f = ImageFont.truetype(path, size)
            try:  # SF Pro es variable: ancho normal, tamaño óptico y peso
                axes = f.get_variation_axes()
                vals = []
                for a in axes:
                    n = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
                    if n == "Weight":
                        vals.append(weight)
                    elif n == "Optical Size":
                        vals.append(max(a["minimum"], min(a["maximum"], size)))
                    else:
                        vals.append(a["default"])
                f.set_variation_by_axes(vals)
            except Exception:
                pass
            return f
        except OSError:
            continue
    return ImageFont.load_default(size)


def rounded_icon(src, size):
    """Ícono con esquinas redondeadas (para la imagen de compartir)."""
    icon = src.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * 4, size * 4), radius=int(size * 4 * 0.225), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(icon, (0, 0), mask)
    return out


def make_icons(src):
    for px in (32, 180, 192, 512):
        out = src.resize((px, px), Image.LANCZOS)
        if px == 180:  # apple-touch-icon: sin transparencia
            flat = Image.new("RGB", out.size, BG)
            flat.paste(out, (0, 0), out)
            out = flat
        out.save(os.path.join(IMG, f"icon-{px}.png"), optimize=True)
        print(f"  icon-{px}.png")


def glow(w, h, center, radius, color, alpha):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy = center
    ImageDraw.Draw(layer).ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=color + (alpha,))
    return layer.filter(ImageFilter.GaussianBlur(radius * 0.55))


def gradient_text(text, fnt):
    box = fnt.getbbox(text)
    w, h = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((-box[0], -box[1]), text, font=fnt, fill=255)
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for x in range(w):
        t = x / max(1, w - 1)
        c = tuple(int(BLUE[i] + (INDIGO[i] - BLUE[i]) * t * 0.85) for i in range(3))
        # aclara un poco para que se lea sobre el fondo oscuro
        c = tuple(min(255, int(v * 0.75 + 255 * 0.25)) for v in c)
        gd.line([(x, 0), (x, h)], fill=c + (255,))
    grad.putalpha(mask)
    return grad


def make_og(src, name, lema, sub):
    W, H = 1200, 630
    img = Image.new("RGBA", (W, H), BG + (255,))
    img = Image.alpha_composite(img, glow(W, H, (260, 315), 260, INDIGO, 110))
    img = Image.alpha_composite(img, glow(W, H, (180, 240), 180, BLUE, 70))

    icon = rounded_icon(src, 300)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((110, 185, 410, 485), radius=68, fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(24)))
    img.paste(icon, (100, 165), icon)

    d = ImageDraw.Draw(img)
    x = 480
    d.text((x, 168), "MINUTIA", font=font(26, 600), fill=CHAMPAGNE)
    d.line([(x, 214), (x + 56, 214)], fill=CHAMPAGNE, width=2)

    # El lema en dos líneas: "Every detail." / "Every decision."
    parts = [p.strip() + "." for p in lema.split(".") if p.strip()]
    size = 74
    f = font(size, 650)
    while max(f.getlength(p) for p in parts) > W - x - 60 and size > 40:
        size -= 2
        f = font(size, 650)
    y = 245
    for i, p in enumerate(parts):
        if i == len(parts) - 1:
            g = gradient_text(p, f)
            img.alpha_composite(g, (x, y + 8))
        else:
            d.text((x, y), p, font=f, fill=WHITE)
        y += int(size * 1.12)

    fs = font(26, 400)
    while fs.getlength(sub) > W - x - 50:
        fs = font(int(fs.size) - 1, 400)
    d.text((x, y + 34), sub, font=fs, fill=MUTED)
    img.convert("RGB").save(os.path.join(IMG, name), quality=90, optimize=True, progressive=True)
    print(f"  {name}")


def main():
    if not os.path.exists(SOURCE):
        sys.exit(f"Falta {SOURCE}")
    src = Image.open(SOURCE).convert("RGBA")
    if src.width != src.height:
        sys.exit("El ícono debe ser cuadrado.")
    print("Generando desde", os.path.relpath(SOURCE, ROOT))
    make_icons(src)
    for name, (lema, sub) in OG.items():
        make_og(src, name, lema, sub)
    print("Listo.")


if __name__ == "__main__":
    main()
