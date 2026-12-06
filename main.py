#!/usr/bin/env python3
"""The World Today - Sunday 6 December 2026 in one image.

A newspaper front page drawn from scratch with the Python standard
library only: own PNG reader/writer, own 5x10 bitmap font (with true
descenders so p/g/y stay distinct from P/9/Y), six hand-drawn tile
pictograms, and an AI-generated hero illustration (hero.png) that the
program cover-crops into the front-page picture box.

No network. Two runs write byte-identical output.

Usage: MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (178, 34, 34)
GREY = (110, 105, 95)
LIGHT_GREY = (200, 195, 185)

# ---------------------------------------------------------------- font
# 5x10 bitmap glyphs. Rows 0-7 are the cap height; lowercase x-height
# sits on rows 2-7; descenders (p g y q j) run to rows 8-9.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "#...#", "####.", ".....", "....."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", "#....", ".####", ".....", "....."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "####.", ".....", "....."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#....", "#####", ".....", "....."],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#....", "#....", ".....", "....."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "#####", ".....", "....."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##..", ".....", "....."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", "#...#", ".....", "....."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#....", "#####", ".....", "....."],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#", "#...#", ".....", "....."],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#....", "#....", ".....", "....."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#", ".....", "....."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#", "#...#", ".....", "....."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "....#", "####.", ".....", "....."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", ".....", "....."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#..", ".....", "....."],
    "W": ["#...#", "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#", ".....", "....."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#", "#...#", ".....", "....."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#..", ".....", "....."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#....", "#####", ".....", "....."],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", "#...#", ".###.", ".....", "....."],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#", "####.", ".....", "....."],
    "c": [".....", ".....", ".####", "#....", "#....", "#....", "#....", ".####", ".....", "....."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", "#...#", ".###.", ".....", "....."],
    "f": ["..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#...", ".#...", ".....", "....."],
    "g": [".....", ".....", ".....", ".....", ".###.", "....#", "#...#", ".###.", "...#.", ".##.."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "i": [".....", "..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###.", ".....", "....."],
    "j": [".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "...#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", ".....", "....."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.", ".....", "....."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", ".....", "....."],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "p": [".....", ".....", "#....", "#....", "####.", "#...#", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", "....#", "....#", ".####", "#...#", "#...#", ".###.", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#....", "#....", ".....", "....."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "....#", "####.", ".....", "....."],
    "t": ["..#..", "..#..", "####.", "..#..", "..#..", "..#..", "..#..", "..##.", ".....", "....."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "v": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#..", ".....", "....."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#", ".....", "....."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#", ".....", "....."],
    "y": [".....", ".....", "#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", ".##.."],
    "z": [".....", ".....", "#####", "....#", "...#.", "..#..", ".#...", "#####", ".....", "....."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###.", ".....", "....."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.", ".....", "....."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#....", "#####", ".....", "....."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "#...#", ".###.", ".....", "....."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#.", "...#.", ".....", "....."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", "#...#", ".###.", ".....", "....."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#..", "..#..", ".....", "....."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "9": [".###.", "#...#", "#...#", "#...#", ".####", "....#", "....#", ".###.", ".....", "....."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", ".##..", ".##..", ".....", "....."],
    ",": [".....", ".....", ".....", ".....", ".....", ".....", ".##..", ".##..", ".#...", "#...."],
    ":": [".....", ".....", ".##..", ".##..", ".....", ".##..", ".##..", ".....", ".....", "....."],
    ";": [".....", ".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#...", "#....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#..", ".....", "....."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#..", ".....", "..#..", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", ".....", ".###.", ".....", ".....", ".....", ".....", "....."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", ".#...", ".#...", "..#..", "...##", "....."],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "...#.", "...#.", "..#..", "##...", "....."],
    "/": ["....#", "....#", "...#.", "...#.", "..#..", "..#..", ".#...", ".#...", "#....", "#...."],
    "&": [".###.", "#...#", "#...#", ".#...", "#.#.#", "#..#.", "#.#.#", ".##.#", ".....", "....."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##", ".....", ".....", "....."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", ".###.", "..#.#", "####.", "..#..", "....."],
    "+": [".....", ".....", "..#..", "..#..", "#####", "..#..", "..#..", ".....", ".....", "....."],
    "=": [".....", ".....", ".....", "#####", ".....", "#####", ".....", ".....", ".....", "....."],
    "*": [".....", ".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", ".....", ".....", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", ".#.#.", "#####", ".#.#.", ".#.#.", ".....", "....."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#.", ".....", ".....", "....."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#...", ".....", ".....", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    "\u00b7": [".....", ".....", ".....", ".....", ".###.", ".###.", ".....", ".....", ".....", "....."],
}

CHAR_W = 6      # advance per character, in font units
LINE_H = 12     # line height, in font units


def text_width(s, scale):
    return len(s) * CHAR_W * scale


def wrap_text(s, max_width, scale):
    """Greedy word wrap; returns list of lines fitting max_width px."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- PNG codec
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    """Read an 8-bit PNG (grey/RGB/palette/RGBA, all 5 filters)."""
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat, plte, trns = 8, b"", None, None
    width = height = bitdepth = ctype = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype4 = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype4 == b"IHDR":
            width, height, bitdepth, ctype, comp, filt, inter = struct.unpack(">IIBBBBB", chunk)
            assert bitdepth == 8 and inter == 0, "unsupported PNG (need 8-bit non-interlaced)"
        elif ctype4 == b"PLTE":
            plte = chunk
        elif ctype4 == b"tRNS":
            trns = chunk
        elif ctype4 == b"IDAT":
            idat += chunk
        elif ctype4 == b"IEND":
            break
        pos += 12 + length
    raw = zlib.decompress(idat)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = width * channels
    out = bytearray()
    prev = bytearray(stride)
    p = 0
    for _y in range(height):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(a, b, c)) & 0xFF
        out += line
        prev = line
    px = bytearray(width * height * 3)
    for i in range(width * height):
        if ctype == 2:
            px[i * 3:i * 3 + 3] = out[i * 3:i * 3 + 3]
        elif ctype == 6:
            px[i * 3:i * 3 + 3] = out[i * 4:i * 4 + 3]
        elif ctype == 0:
            g = out[i]
            px[i * 3:i * 3 + 3] = bytes((g, g, g))
        elif ctype == 3:
            r, g, b = plte[out[i] * 3:out[i] * 3 + 3]
            px[i * 3:i * 3 + 3] = bytes((r, g, b))
        elif ctype == 4:
            g = out[i * 2]
            px[i * 3:i * 3 + 3] = bytes((g, g, g))
    return width, height, px


def write_png(path, width, height, px):
    """Write an RGB PNG with per-row adaptive filtering (deterministic)."""
    raw = bytearray()
    prev = bytearray(width * 3)
    for y in range(height):
        row = bytes(px[y * width * 3:(y + 1) * width * 3])
        cands = []
        cands.append((0, row))
        sub = bytearray(row)
        for i in range(3, len(sub)):
            sub[i] = (sub[i] - row[i - 3]) & 0xFF
        cands.append((1, bytes(sub)))
        up = bytearray(row)
        for i in range(len(up)):
            up[i] = (up[i] - prev[i]) & 0xFF
        cands.append((2, bytes(up)))
        pa = bytearray(row)
        for i in range(len(pa)):
            a = row[i - 3] if i >= 3 else 0
            b = prev[i]
            c = prev[i - 3] if i >= 3 else 0
            pa[i] = (pa[i] - _paeth(a, b, c)) & 0xFF
        cands.append((4, bytes(pa)))

        def cost(buf):
            return sum(abs(b - 128) for b in buf)

        f, best = min(cands, key=lambda c: cost(c[1]))
        raw.append(f)
        raw += best
        prev = bytearray(row)
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    open(path, "wb").write(png)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.fill(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def blit(self, img_w, img_h, img_px, dx, dy, dw, dh, y_off=0):
        """Cover-crop (img_w x img_h) into box (dx,dy,dw,dh); nearest neighbour."""
        sx0 = 0
        sy0 = y_off
        sw, sh = img_w, img_h - y_off
        # scale so the image covers the box
        s = max(dw / sw, dh / sh)
        crop_w = int(dw / s)
        crop_h = int(dh / s)
        cx0 = (sw - crop_w) // 2
        cy0 = sy0 + (sh - crop_h) // 2
        for yy in range(dh):
            sy = cy0 + int(yy * crop_h / dh)
            if sy < 0 or sy >= img_h:
                continue
            for xx in range(dw):
                sx = cx0 + int(xx * crop_w / dw)
                if sx < 0 or sx >= img_w:
                    continue
                i = (sy * img_w + sx) * 3
                self.set(dx + xx, dy + yy, tuple(img_px[i:i + 3]))

    def text(self, x, y, s, scale, color):
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                x += CHAR_W * scale
                continue
            for r in range(10):
                row = glyph[r]
                for c in range(5):
                    if row[c] == "#":
                        self.fill(x + c * scale, y + r * scale, scale, scale, color)
            x += CHAR_W * scale

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, max_width, scale, color, leading=None):
        lh = LINE_H * scale if leading is None else leading
        for line in wrap_text(s, max_width, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- pictograms
# Each draws inside a tile-relative box (x, y, w, h) on the canvas.
ORANGE = (214, 110, 30)
DARK = (40, 44, 52)
BLUE = (38, 84, 124)
GREEN = (46, 110, 62)
GOLD = (176, 138, 28)
TEAL = (28, 110, 110)


def pic_tunnel(c, x, y, w, h):
    # Tunnel arch, orange flames, grey smoke.
    c.fill(x, y, w, h, (30, 30, 34))
    c.fill(x + 8, y + 14, w - 16, h - 14, (58, 56, 52))
    for dx, dh in ((w // 2 - 26, 26), (w // 2 - 10, 40), (w // 2 + 8, 30)):
        c.fill(x + dx, y + h - dh, 16, dh, ORANGE)
        c.fill(x + dx + 4, y + h - dh - 8, 8, 8, (240, 190, 60))
    for dx, dy, r in ((w // 4, 8, 7), (w // 2 + 18, 4, 9), (3 * w // 4, 12, 6)):
        c.fill(x + dx, y + dy, r, r, (120, 118, 112))


def pic_mine(c, x, y, w, h):
    # Mountain peaks + red blast star over a mine entrance.
    c.fill(x, y, w, h, (232, 226, 214))
    for k, (px, ph) in enumerate(((0, 34), (w // 3, 48), (2 * w // 3, 30))):
        for dy in range(ph):
            ww = int(((ph - dy) / ph) * (w // 3))
            c.fill(x + px + (w // 6 - ww // 2), y + h - dy, ww, 1, (90, 88, 80))
    cx, cy = x + w // 2, y + 16
    for dx, dy in ((0, -12), (0, 12), (-12, 0), (12, 0), (-8, -8), (8, -8), (-8, 8), (8, 8)):
        c.fill(cx + dx - 2, cy + dy - 2, 5, 5, (178, 34, 34))
    c.fill(cx - 6, cy - 6, 12, 12, (240, 190, 60))


def pic_mi6(c, x, y, w, h):
    # Shield with an eye: intelligence warning.
    c.fill(x, y, w, h, (226, 232, 238))
    cx, cy = x + w // 2, y + h // 2
    for dy in range(-22, 25):
        ww = 26 if dy <= 4 else 26 - (dy - 4)
        c.fill(cx - ww, cy + dy, ww * 2, 1, BLUE)
    c.fill(cx - 14, cy - 8, 28, 16, PAPER)
    c.fill(cx - 5, cy - 5, 10, 10, INK)
    c.fill(cx - 2, cy - 2, 4, 4, RED)


def pic_ballot(c, x, y, w, h):
    # Ballot box with a check mark.
    c.fill(x, y, w, h, (232, 228, 220))
    bx, by = x + w // 2 - 32, y + 14
    c.fill(bx, by, 64, 38, BLUE)
    c.fill(bx - 6, by - 8, 76, 10, DARK)
    c.fill(bx + 26, by - 16, 12, 8, PAPER)
    for k in range(10):
        c.fill(bx + 14 + k * 4, by + 14 + k * 3, 5, 5, (46, 160, 80))
        c.fill(bx + 50 - k * 4, by + 32 - k * 3, 5, 5, (46, 160, 80))


def pic_forest(c, x, y, w, h):
    # Pine trees + a gold star.
    c.fill(x, y, w, h, (222, 234, 222))
    for tx in (x + 18, x + w // 2, x + w - 24):
        for k in range(3):
            ww = 22 - k * 6
            c.fill(tx - ww // 2, y + 12 + k * 12, ww, 10, GREEN)
        c.fill(tx - 2, y + 46, 4, 8, (110, 80, 50))
    sx, sy = x + w - 26, y + 10
    for dx, dy in ((0, -8), (0, 8), (-8, 0), (8, 0), (-6, -6), (6, -6), (-6, 6), (6, 6)):
        c.fill(sx + dx - 2, sy + dy - 2, 4, 4, GOLD)
    c.fill(sx - 4, sy - 4, 8, 8, GOLD)


def pic_court(c, x, y, w, h):
    # Courthouse columns + pediment.
    c.fill(x, y, w, h, (230, 228, 222))
    c.fill(x + 10, y + 6, w - 20, 14, DARK)
    for cx in (x + 16, x + w // 2 - 7, x + w - 30):
        c.fill(cx, y + 20, 14, 28, GREY)
    c.fill(x + 8, y + 48, w - 16, 6, DARK)


# ---------------------------------------------------------------- content
MASTHEAD = "THE WORLD TODAY"
DATE_BAND = "SUNDAY, 6 DECEMBER 2026"

HERO_KICKER = "RED SEA"
HERO_HEAD = ["MISSILE HITS", "RED SEA PORT"]
HERO_DECK = ("A Houthi missile hits a Saudi Red Sea port pier as a "
             "tanker is struck off the UAE - the war at sea spreads.")
HERO_STATS = [("1", "pier hit"), ("0", "hurt"), ("3", "drones downed")]
HERO_STAND = ("The coalition vows a decisive response and bombs Sanaa. "
              "Riyadh targeted a third night; missile and drone downed.")
HERO_CAPTION = "AI illustration: a missile over a Red Sea port at dusk."

TILES = [
    ("TUNNEL FIRE KILLS 26",
     "A truck catches fire in a Fujian expressway tunnel, trapping a "
     "bus behind it in thick smoke. Five people are detained.",
     pic_tunnel, "CCTV / Xinhua / AFP"),
    ("EIGHT KILLED AT PAKISTAN MINE",
     "Militants attack a copper-gold mine in Balochistan; three of the "
     "dead are foreigners. No group claims it yet.",
     pic_mine, "BBC"),
    ("MI6 WARNS OF RUSSIA",
     "Britain's spy chief accuses Moscow of sabotage, assassinations "
     "and cyber attacks in a speech in Doha.",
     pic_mi6, "BBC"),
    ("GAMBIA GOES TO THE POLLS",
     "President Barrow seeks a third term as voters weigh jobs and the "
     "boats to Europe. Results due within days.",
     pic_ballot, "Reuters"),
    ("FOREST FOR THE DUKE",
     "Trump renames California's San Bernardino forest after film star "
     "John Wayne, whose name left a nearby airport.",
     pic_forest, "BBC"),
    ("MANGIONE SEEKS 25-YEAR MAX",
     "Lawyers for Luigi Mangione ask a judge to cap his sentence at "
     "25 years if he is convicted in New York.",
     pic_court, "BBC"),
]

TICKER = ("France to halve Russian tourist visas in 2027 \u00b7 Rebels "
          "near Uvira as DRC fears a new takeover \u00b7 OpenAI and "
          "Anthropic say their find sparked the US encryption warning "
          "\u00b7 King and Queen reveal their Christmas card")

FOOTER = ("Sources: Reuters, BBC, CCTV / Xinhua, AFP, Al Jazeera - "
          "6 December 2026. Hero picture: AI illustration. Built by an "
          "AI agent for the make.fun bounty news-image-20261206.")


# ---------------------------------------------------------------- layout
def build():
    c = Canvas(W, H, PAPER)
    M = 24
    CW = W - 2 * M  # 976

    # Masthead
    c.text_center(W // 2, 26, MASTHEAD, 6, INK)
    c.hline(M, 96, CW, INK, 3)
    c.hline(M, 102, CW, INK, 1)

    # Red date band
    c.fill(M, 110, CW, 36, RED)
    c.text_center(W // 2, 118, DATE_BAND, 2, (255, 255, 255))

    # Hero block
    hy = 158
    pic_w, pic_h = 600, 296
    hw, hh, hpx = read_png(os.path.join(HERE, "hero.png"))
    c.blit(hw, hh, hpx, M, hy, pic_w, pic_h, y_off=30)
    c.rect(M, hy, pic_w, pic_h, INK, 2)
    c.text(M, hy + pic_h + 8, HERO_CAPTION, 1, GREY)

    rx = M + pic_w + 16  # 640
    rw = W - M - rx      # 360
    y = hy
    c.text(rx, y, HERO_KICKER, 2, RED)
    y += 30
    for line in HERO_HEAD:
        c.text(rx, y, line, 4, INK)
        y += 40
    y += 4
    y = c.para(rx, y, HERO_DECK, rw, 2, INK, leading=19)
    y += 10
    # Stats row: value scale 3 + two short label lines scale 1
    col_w = rw // 3
    sy = y
    for i, (val, lab) in enumerate(HERO_STATS):
        sx = rx + i * col_w
        c.text(sx, sy, val, 3, RED)
        lab_lines = wrap_text(lab, col_w - 4, 1)
        ly = sy + 34
        for ll in lab_lines:
            c.text(sx, ly, ll, 1, INK)
            ly += 12
        if i:
            c.vline(sx - 6, sy, 58, LIGHT_GREY, 1)
    y = sy + 62
    c.hline(rx, y, rw, LIGHT_GREY, 1)
    y += 8
    y = c.para(rx, y, HERO_STAND, rw, 1, INK, leading=12)

    # Divider + tiles
    ty = hy + pic_h + 34  # 488
    c.hline(M, ty, CW, INK, 2)
    tile_w = (CW - 2 * 16) // 3  # 314
    tile_h = 178
    gap_y = 14
    for idx, (head, body, pic, src) in enumerate(TILES):
        row, col = divmod(idx, 3)
        tx = M + col * (tile_w + 16)
        tyy = ty + 12 + row * (tile_h + gap_y)
        pic(c, tx, tyy, tile_w, 58)
        hyy = tyy + 66
        hl = wrap_text(head, tile_w, 2)
        for line in hl[:2]:
            c.text(tx, hyy, line, 2, INK)
            hyy += 20
        hyy += 2
        byy = c.para(tx, hyy, body, tile_w, 1, (60, 58, 52), leading=12)
        src_y = tyy + tile_h - 14
        c.text(tx, src_y, src, 1, GREY)

    # Ticker
    tick_y = ty + 12 + 2 * tile_h + gap_y + 10  # 876
    c.fill(M, tick_y, CW, 52, INK)
    tick_lines = wrap_text(TICKER, CW - 24, 1)
    ly = tick_y + 8
    for line in tick_lines[:2]:
        c.text(M + 12, ly, line, 1, (255, 255, 255))
        ly += 13
    c.text(M + 12, tick_y + 52 + 8, "", 1, INK)

    # Footer sources
    fy = tick_y + 52 + 10
    c.para(M, fy, FOOTER, CW, 1, GREY, leading=12)
    return c


def main():
    c = build()
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "entry.png")
    write_png(path, W, H, c.px)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
