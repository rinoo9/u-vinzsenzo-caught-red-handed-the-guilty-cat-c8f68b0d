import binascii
import os
import struct
import zlib

W = 1024
H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            inner = ((rx - thick) / rx) ** 2
            if inner <= v <= 1:
                put(x, y, c)


def polygon(points, c):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, thick, thick, c)


def paw(cx, cy, scale, c):
    ellipse(cx, cy, int(26 * scale), int(20 * scale), c)
    for dx, dy in ((-30, -24), (-10, -34), (12, -34), (32, -22)):
        ellipse(cx + int(dx * scale), cy + int(dy * scale),
                int(11 * scale), int(14 * scale), c)


FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def text(s, cx, y, scale, c):
    width = len(s) * 6 * scale - scale
    x = cx - width // 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 6 * scale


def draw():
    cream = (246, 220, 171)
    wall = (238, 199, 145)
    wood = (150, 94, 52)
    wood_dark = (116, 68, 38)
    orange = (232, 126, 38)
    orange_dark = (190, 82, 24)
    pale = (255, 236, 205)
    ink = (48, 32, 24)
    coffee = (92, 48, 24)
    teal = (24, 128, 138)
    pink = (238, 128, 142)
    white = (255, 252, 244)

    rect(0, 0, W, 700, wall)
    rect(0, 700, W, H, wood)
    for y in (760, 845, 935):
        rect(0, y, W, y + 8, wood_dark)
    ellipse(512, 735, 430, 58, (126, 76, 42))

    # Tail curling out, striped, tip twitching by the spill.
    for x, y in ((760, 760), (835, 745), (890, 700), (905, 640), (880, 590)):
        ellipse(x, y, 58, 46, orange)
    for x, y in ((850, 730), (900, 675), (895, 610)):
        line(x - 28, y - 30, x + 22, y + 34, 11, orange_dark)

    # Body and chest.
    ellipse(545, 650, 275, 235, orange)
    ellipse(545, 690, 165, 175, pale)
    for x in (350, 395, 700, 745):
        line(x, 560, x - 18, 700, 13, orange_dark)

    # Flattened guilty ears.
    polygon([(355, 300), (250, 205), (285, 390), (390, 390)], orange)
    polygon([(700, 300), (810, 205), (775, 390), (670, 390)], orange)
    polygon([(340, 305), (285, 245), (305, 360)], pink)
    polygon([(715, 305), (775, 245), (755, 360)], pink)

    # Head.
    ellipse(530, 400, 235, 215, orange)
    for x in (455, 530, 605):
        line(x, 205, x, 275, 13, orange_dark)
    ellipse(530, 500, 150, 95, pale)

    # Huge eyes, pupils slid toward the fallen mug.
    ellipse(440, 385, 72, 82, white)
    ellipse(625, 385, 72, 82, white)
    ellipse(412, 410, 30, 42, ink)
    ellipse(597, 410, 30, 42, ink)
    ellipse(402, 392, 10, 13, white)
    ellipse(587, 392, 10, 13, white)
    line(375, 285, 470, 262, 10, ink)
    line(690, 285, 595, 262, 10, ink)

    # Nose, tiny mouth, whiskers.
    polygon([(500, 478), (562, 478), (531, 512)], pink)
    line(531, 512, 531, 535, 6, ink)
    line(531, 535, 500, 552, 6, ink)
    line(531, 535, 562, 552, 6, ink)
    for y0, y1 in ((475, 450), (500, 500), (525, 550)):
        line(405, y0, 255, y1, 5, ink)
        line(660, y0, 810, y1, 5, ink)

    # Front legs; the left paw is stained with coffee.
    ellipse(425, 800, 72, 105, orange)
    ellipse(650, 800, 72, 105, orange)
    ellipse(425, 895, 88, 48, pale)
    ellipse(650, 895, 88, 48, pale)
    ellipse(405, 900, 52, 34, coffee)
    for x in (365, 405, 445, 610, 650, 690):
        line(x, 865, x, 918, 6, orange_dark)

    # Coffee spill spreading from the mug to the stained paw.
    ellipse(300, 930, 275, 62, coffee)
    ellipse(455, 905, 150, 42, coffee)
    ellipse(120, 885, 95, 34, coffee)
    for x, y, r in ((95, 955, 18), (560, 955, 15), (610, 920, 11), (205, 850, 12)):
        ellipse(x, y, r, max(6, r // 2), coffee)
    paw(300, 925, 0.85, (62, 31, 16))
    paw(455, 890, 0.7, (62, 31, 16))

    # Tipped mug on its side, mouth facing the spill.
    polygon([(105, 760), (300, 800), (275, 925), (80, 880)], teal)
    polygon([(105, 760), (300, 800), (292, 845), (95, 805)], (35, 158, 168))
    ellipse(288, 862, 28, 64, (16, 92, 102))
    ellipse(288, 862, 17, 48, coffee)
    ring(105, 815, 58, 58, 20, teal)
    ellipse(105, 815, 40, 40, wood)
    line(150, 790, 245, 812, 9, white)

    # Nervous sweat drops give the denial away.
    for x, y in ((300, 330), (770, 330), (790, 420)):
        polygon([(x, y - 34), (x - 18, y + 18), (x + 18, y + 18)], (110, 190, 225))
        ellipse(x, y + 18, 18, 16, (110, 190, 225))

    # Denial banner: the cat's whole defence.
    rect(72, 34, 952, 168, ink)
    rect(72, 34, 952, 46, orange)
    text("I HAVE NEVER", 512, 58, 7, cream)
    text("SEEN THAT MUG.", 512, 116, 7, cream)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))


def main():
    draw()
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    print(path, len(png))


if __name__ == "__main__":
    main()
