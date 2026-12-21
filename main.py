"""One frame: the sky waited for the laundry. Pure-stdlib PNG."""
import os
import struct
import zlib

W, H = 960, 640
SKY_TOP = (96, 120, 150)
SKY_LOW = (170, 190, 205)
CLOUD = (70, 82, 100)
GRASS = (86, 140, 74)
POLE = (90, 64, 44)
ROPE = (240, 240, 235)
RAIN = (200, 225, 250)
SKIN = (242, 198, 160)
HAIR = (60, 42, 30)
SHIRT = (214, 84, 70)
PANTS = (52, 70, 110)
CLOTHES = [(245, 245, 240), (250, 205, 80), (120, 200, 235),
           (245, 150, 170), (170, 225, 170)]


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def rect(self, x0, y0, x1, y1, rgb):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                self.set(x, y, rgb)

    def disc(self, cx, cy, r, rgb):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, rgb)

    def line(self, x0, y0, x1, y1, rgb, thick=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x, y, x + thick, y + thick, rgb)


def paint():
    c = Canvas()
    for y in range(H):
        t = y / H
        rgb = tuple(int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        c.rect(0, y, W, y + 1, rgb)
    # one fat dark cloud parked over the line, sun peeking far left
    c.disc(90, 80, 46, (250, 220, 110))
    c.disc(90, 80, 34, (252, 232, 150))
    for cx, cy, r in [(430, 95, 85), (540, 80, 100), (660, 95, 85),
                       (545, 125, 95)]:
        c.disc(cx, cy, r, CLOUD)
    c.rect(0, 520, W, H, GRASS)
    # poles and sagging rope
    c.rect(150, 250, 166, 540, POLE)
    c.rect(800, 250, 816, 540, POLE)
    rope_y = lambda x: 258 + int(26 * (1 - ((x - 483) / 333) ** 2))
    for x in range(158, 808):
        c.rect(x, rope_y(x), x + 2, rope_y(x) + 3, ROPE)
    # fresh laundry: shirts and towels, still dry and bright
    spots = [(205, 0), (320, 1), (445, 2), (565, 3), (680, 4)]
    for x, idx in spots:
        top = rope_y(x + 45)
        c.rect(x, top + 4, x + 92, top + 128, CLOTHES[idx])
        c.rect(x - 14, top + 4, x + 6, top + 52, CLOTHES[idx])
        c.rect(x + 86, top + 4, x + 106, top + 52, CLOTHES[idx])
        c.rect(x + 8, top - 12, x + 16, top + 6, (240, 200, 60))
        c.rect(x + 76, top - 12, x + 84, top + 6, (240, 200, 60))
    # owner frozen mid-realisation, laundry basket at feet
    c.disc(880, 385, 34, SKIN)
    c.disc(880, 362, 34, HAIR)
    c.disc(868, 388, 5, (30, 30, 30))
    c.disc(894, 388, 5, (30, 30, 30))
    c.disc(881, 408, 7, (120, 60, 50))
    c.rect(848, 418, 914, 500, SHIRT)
    c.line(852, 435, 800, 385, SKIN, 13)
    c.line(910, 435, 950, 380, SKIN, 13)
    c.rect(852, 500, 878, 585, PANTS)
    c.rect(886, 500, 912, 585, PANTS)
    c.rect(818, 545, 925, 600, (200, 170, 120))
    c.rect(818, 545, 925, 560, (170, 140, 95))
    # first fat raindrops, only just starting, slanted
    drops = [(250, 190), (360, 225), (470, 180), (575, 215), (680, 185),
             (300, 300), (520, 310), (640, 295), (420, 345), (735, 250),
             (215, 360), (590, 380), (770, 340), (855, 300), (480, 260)]
    for x, y in drops:
        c.line(x, y, x - 12, y + 34, RAIN, 5)
        c.disc(x - 13, y + 40, 6, RAIN)
    return c


def save_png(canvas, path):
    raw = b"".join(b"\x00" + bytes(canvas.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR") or "."
    os.makedirs(out, exist_ok=True)
    save_png(paint(), os.path.join(out, "entry.png"))
    print("rain-laundry: entry.png written")


if __name__ == "__main__":
    main()
