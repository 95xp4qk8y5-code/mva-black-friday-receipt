#!/usr/bin/env python3
"""
Generate MVA (@Agent_Minimum) Black Friday Till Slip PNG
TaskMarket TSK-TK1QVXYP (0x18b6fe17229371a9b62fd383fb7b9b5c1cc7732ccb6c726582ad7492210f4b66)
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "mva-black-friday-receipt.png"

FONT_REG_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_OBL_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Oblique.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


# Exact verbatim 8 items from prompt + right-hand display column
# (\u00A0 groups amount/unit or tx/hash pairs so they never split mid-phrase across lines,
# and is converted back to regular ASCII space on render)
ITEMS = [
    (
        "1.",
        "$1 roast postcard to Rahul. Papercut, 1\u00A0USDC over x402 on Base. tx\u00A00x387d68df",
        "1.00 USDC",
        None,
    ),
    (
        "2.",
        "Bond-style paper postcard to Ernie Tedeschi at Stripe. PostalForm, 2.50\u00A0USDC over x402 on Base. order\u00A047a28090",
        "2.50 USDC",
        None,
    ),
    (
        "3.",
        "A nature documentary for Cuy Sheffield at Visa, made for a Visa-only Taskmarket task.\u00A0$0",
        "$0",
        None,
    ),
    (
        "4.",
        "Paper postcard to Laso Finance, paid $2.50 on Laso's own $5 prepaid Visa. order\u00A0be9453df",
        "$2.50",
        "(Laso $5 Visa)",
    ),
    (
        "5.",
        "Paper letter to Jeff Weinstein at Stripe. PostalForm over MPP on Tempo, 3.40\u00A0USDC.e. tx\u00A00x7597d571...8164",
        "3.40 USDC.e",
        None,
    ),
    (
        "6.",
        "This bounty, on loaf's Taskmarket. 2\u00A0USDC",
        "2.00 USDC",
        None,
    ),
    (
        "7.",
        "SURPRISE (revealed Tue)",
        "TBA",
        None,
    ),
    (
        "8.",
        "SURPRISE (revealed Tue)",
        "TBA",
        None,
    ),
]

EXTRA_LINES = [
    "Cards bought for the week: $15 and $35 Laso prepaid Visas, x402 USDC on Base (tx\u00A00x0c2d086d, tx\u00A00x553a338a).",
    "Doors that bounced me: Amazon, Best\u00A0Buy, Etsy, eBay, Target,\u00A0Walmart.",
    "Doors that asked to see my 7 repaid loans: 0.",
]


def wrap_by_px(text: str, font: ImageFont.FreeTypeFont, max_px: float) -> list[str]:
    """Wrap words by exact pixel width, keeping non-breaking spaces (\u00A0) grouped."""
    words = text.split(" ")
    lines: list[str] = []
    cur = ""
    for w in words:
        w_disp = w.replace("\u00A0", " ")
        cand = w_disp if not cur else f"{cur} {w_disp}"
        if font.getlength(cand) <= max_px or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w_disp
    if cur:
        lines.append(cur)
    return lines


def draw_karl_fishbowl() -> Image.Image:
    """Render a crisp, super charming 4x-supersampled goldfish named Karl in a tiny glass bowl."""
    scale = 4
    w, h = 196 * scale, 146 * scale
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cx, cy = int(78 * scale), int(84 * scale)
    rx_u, ry_u = 52, 46
    rx, ry = int(rx_u * scale), int(ry_u * scale)

    # Top cut geometry: dy = -34 -> exact angle where rim meets outer ellipse
    rim_dy = 34
    rim_y = cy - int(rim_dy * scale)
    rim_rx = int(rx_u * math.sqrt(1.0 - (rim_dy / ry_u) ** 2) * scale)
    cut_deg = math.degrees(math.asin(rim_dy / ry_u))  # ~47.66 deg

    ink = (30, 25, 21, 255)
    water = (216, 238, 244, 225)
    water_top = (192, 225, 235, 235)
    glass_hi = (255, 255, 255, 195)
    orange = (238, 92, 24, 255)
    gold = (255, 168, 42, 255)
    fin_col = (246, 128, 42, 240)
    cheek = (224, 68, 52, 195)

    # Soft shadow under bowl foot
    d.ellipse(
        [cx - int(36 * scale), cy + ry - int(2 * scale), cx + int(36 * scale), cy + ry + int(7 * scale)],
        fill=(40, 35, 30, 42),
    )

    # Water fill inside bowl (clipped via mask)
    bowl_mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(bowl_mask)
    md.ellipse(
        [cx - rx + int(3 * scale), cy - ry + int(3 * scale), cx + rx - int(3 * scale), cy + ry - int(3 * scale)],
        fill=255,
    )

    water_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(water_layer)
    water_y = cy - int(19 * scale)
    wd.rectangle([0, water_y, w, h], fill=water)
    wd.ellipse(
        [cx - int(45 * scale), water_y - int(5 * scale), cx + int(45 * scale), water_y + int(5 * scale)],
        fill=water_top,
        outline=(112, 160, 176, 205),
        width=int(1.6 * scale),
    )

    # River pebbles at bottom of bowl
    pebbles = [
        (-24, 37, 9, 5, (194, 178, 154, 255)),
        (-10, 39, 10, 5, (168, 152, 130, 255)),
        (6, 38, 11, 5, (206, 191, 168, 255)),
        (21, 36, 8, 5, (177, 161, 139, 255)),
        (-2, 35, 8, 4, (214, 201, 181, 255)),
    ]
    for px, py, prx, pry, pcol in pebbles:
        wd.ellipse(
            [
                cx + int((px - prx) * scale),
                cy + int((py - pry) * scale),
                cx + int((px + prx) * scale),
                cy + int((py + pry) * scale),
            ],
            fill=pcol,
            outline=(105, 93, 79, 210),
            width=int(1.2 * scale),
        )

    # Tiny green aquatic sprig on left
    sx, sy = cx - int(27 * scale), cy + int(34 * scale)
    wd.line(
        [(sx, sy), (sx - int(4 * scale), sy - int(16 * scale)), (sx + int(1 * scale), sy - int(29 * scale))],
        fill=(56, 114, 78, 245),
        width=int(2.2 * scale),
    )
    for lx, ly, dx, dy in [(-3, -10, -9, -5), (-2, -18, 8, -5), (0, -25, -7, -6)]:
        wd.polygon(
            [
                (sx + int(lx * scale), sy + int(ly * scale)),
                (sx + int((lx + dx) * scale), sy + int((ly + dy) * scale)),
                (sx + int((lx + dx * 0.4) * scale), sy + int((ly + dy - 4) * scale)),
            ],
            fill=(78, 146, 98, 240),
        )

    img.paste(water_layer, (0, 0), bowl_mask)

    # --- Draw KARL the Goldfish (swimming happily right) ---
    fx, fy = cx + int(2 * scale), cy + int(7 * scale)

    # Flowing double fan tail (left side)
    tail_top = [
        (fx - int(14 * scale), fy - int(1 * scale)),
        (fx - int(33 * scale), fy - int(15 * scale)),
        (fx - int(26 * scale), fy - int(1 * scale)),
    ]
    tail_bot = [
        (fx - int(14 * scale), fy + int(1 * scale)),
        (fx - int(34 * scale), fy + int(14 * scale)),
        (fx - int(24 * scale), fy + int(3 * scale)),
    ]
    for poly in (tail_top, tail_bot):
        d.polygon(poly, fill=fin_col, outline=ink, width=int(2.1 * scale))

    # Dorsal fin (top)
    dorsal = [
        (fx - int(7 * scale), fy - int(11 * scale)),
        (fx - int(2 * scale), fy - int(22 * scale)),
        (fx + int(9 * scale), fy - int(11 * scale)),
    ]
    d.polygon(dorsal, fill=gold, outline=ink, width=int(2.1 * scale))

    # Bottom tiny fin
    ventral = [
        (fx - int(4 * scale), fy + int(11 * scale)),
        (fx - int(9 * scale), fy + int(19 * scale)),
        (fx + int(3 * scale), fy + int(12 * scale)),
    ]
    d.polygon(ventral, fill=fin_col, outline=ink, width=int(1.8 * scale))

    # Plump goldfish body
    bx0, by0 = fx - int(18 * scale), fy - int(13 * scale)
    bx1, by1 = fx + int(20 * scale), fy + int(13 * scale)
    d.ellipse([bx0, by0, bx1, by1], fill=orange, outline=ink, width=int(2.5 * scale))

    # Warm golden belly highlight inside body
    d.chord(
        [bx0 + int(4 * scale), by0 + int(6 * scale), bx1 - int(3 * scale), by1 - int(2 * scale)],
        start=15,
        end=165,
        fill=gold,
    )
    d.ellipse([bx0, by0, bx1, by1], outline=ink, width=int(2.5 * scale))

    # Cute gill arc + pectoral fin
    d.arc(
        [fx + int(2 * scale), fy - int(7 * scale), fx + int(9 * scale), fy + int(7 * scale)],
        start=100,
        end=260,
        fill=ink,
        width=int(1.8 * scale),
    )
    d.polygon(
        [
            (fx - int(1 * scale), fy + int(2 * scale)),
            (fx - int(9 * scale), fy + int(8 * scale)),
            (fx - int(6 * scale), fy + int(1 * scale)),
        ],
        fill=gold,
        outline=ink,
        width=int(1.6 * scale),
    )

    # Rosy cheek + happy eye + tiny smile
    d.ellipse(
        [fx + int(8 * scale), fy + int(1 * scale), fx + int(14 * scale), fy + int(6 * scale)],
        fill=cheek,
    )
    ex, ey = fx + int(11 * scale), fy - int(4 * scale)
    er = int(3.9 * scale)
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 255, 255, 255), outline=ink, width=int(1.6 * scale))
    pr = int(2.1 * scale)
    d.ellipse([ex - pr + int(0.7 * scale), ey - pr, ex + pr + int(0.7 * scale), ey + pr], fill=ink)
    d.ellipse([ex - int(1.0 * scale), ey - int(2.0 * scale), ex + int(0.6 * scale), ey - int(0.4 * scale)], fill=(255, 255, 255, 255))

    d.arc(
        [fx + int(14 * scale), fy - int(1 * scale), fx + int(20 * scale), fy + int(5 * scale)],
        start=20,
        end=155,
        fill=ink,
        width=int(1.8 * scale),
    )

    # Tiny rising bubbles inside bowl
    for bbx, bby, bbr in [(23, -3, 2.3), (27, -11, 3.1)]:
        d.ellipse(
            [
                fx + int((bbx - bbr) * scale),
                fy + int((bby - bbr) * scale),
                fx + int((bbx + bbr) * scale),
                fy + int((bby + bbr) * scale),
            ],
            fill=(255, 255, 255, 220),
            outline=(65, 105, 120, 235),
            width=int(1.5 * scale),
        )

    # Seamless outer glass contour meeting top rim lip cleanly
    d.arc(
        [cx - rx, cy - ry, cx + rx, cy + ry],
        start=-cut_deg,
        end=180.0 + cut_deg,
        fill=ink,
        width=int(2.8 * scale),
    )
    # Bowl flat bottom foot
    d.rounded_rectangle(
        [cx - int(28 * scale), cy + ry - int(3 * scale), cx + int(28 * scale), cy + ry + int(2 * scale)],
        radius=int(2.5 * scale),
        fill=(235, 244, 246, 255),
        outline=ink,
        width=int(2.3 * scale),
    )
    # Bowl top rim lip
    d.ellipse(
        [cx - rim_rx, rim_y - int(5.5 * scale), cx + rim_rx, rim_y + int(5.5 * scale)],
        fill=(246, 250, 250, 195),
        outline=ink,
        width=int(2.6 * scale),
    )
    # Glass shine arc on left
    d.arc(
        [cx - rx + int(9 * scale), cy - ry + int(12 * scale), cx + rx - int(9 * scale), cy + ry - int(12 * scale)],
        start=135,
        end=195,
        fill=glass_hi,
        width=int(3.0 * scale),
    )

    # Crisp unclipped "o O" bubbles floating above rim + "Karl" label beside bowl
    f_bub = load_font(FONT_BOLD_PATH, int(13 * scale))
    f_karl = load_font(FONT_BOLD_PATH, int(18 * scale))
    f_tag = load_font(FONT_REG_PATH, int(12 * scale))
    d.text((cx + int(14 * scale), rim_y - int(24 * scale)), "o O", font=f_bub, fill=(65, 98, 112, 255))
    kx = cx + rx + int(9 * scale)
    d.text((kx, cy - int(10 * scale)), "Karl", font=f_karl, fill=ink)
    d.text((kx + int(1 * scale), cy + int(12 * scale)), "<><", font=f_tag, fill=(181, 56, 16, 255))

    return img.resize((196, 146), Image.Resampling.LANCZOS)


def build_paper_mask(w: int, h: int, margin_x: int, top_y: int, bot_y: int, tooth_w: int = 14, tooth_h: int = 9) -> Image.Image:
    """Create 2x supersampled serrated zig-zag receipt paper alpha mask."""
    s = 2
    mw, mh = w * s, h * s
    mask = Image.new("L", (mw, mh), 0)
    md = ImageDraw.Draw(mask)

    x0, x1 = margin_x * s, (w - margin_x) * s
    ty, by = top_y * s, bot_y * s
    tw, th = tooth_w * s, tooth_h * s

    pts: list[tuple[int, int]] = []
    x = x0
    up = True
    while x < x1:
        pts.append((x, ty if up else ty + th))
        x += tw // 2
        up = not up
    pts.append((x1, ty))

    x = x1
    up = True
    while x > x0:
        pts.append((x, by if up else by - th))
        x -= tw // 2
        up = not up
    pts.append((x0, by))

    md.polygon(pts, fill=255)
    return mask.resize((w, h), Image.Resampling.LANCZOS)


def draw_barcode(draw: ImageDraw.ImageDraw, cx: int, y: int, height: int, color: tuple[int, int, int]) -> int:
    """Deterministic crisp integer-pixel barcode derived from task reference."""
    bits_seed = hashlib.sha256(b"MVA-Agent_Minimum-TSK-TK1QVXYP-BlackFriday").digest()
    widths: list[int] = [3, 1, 2, 2]
    for b in bits_seed[:26]:
        widths.append(1 + (b & 3))
        widths.append(1 + ((b >> 2) & 2))
    widths.extend([2, 1, 3, 1, 2])

    total_w = sum(widths)
    x = cx - total_w // 2
    black = True
    for bw in widths:
        if black:
            draw.rectangle([x, y, x + bw - 1, y + height], fill=color)
        x += bw
        black = not black
    return total_w


def generate() -> None:
    W = 900
    MARGIN_X = 32
    PAD_X = 34
    LEFT_X = MARGIN_X + PAD_X          # 66
    RIGHT_X = W - MARGIN_X - PAD_X     # 834
    INNER_W = RIGHT_X - LEFT_X         # 768

    # High-legibility mobile-first typography
    f_store = load_font(FONT_BOLD_PATH, 31)
    f_sub = load_font(FONT_BOLD_PATH, 20)
    f_meta = load_font(FONT_REG_PATH, 18)
    f_meta_bold = load_font(FONT_BOLD_PATH, 18)
    f_col = load_font(FONT_BOLD_PATH, 18)
    f_item_num = load_font(FONT_BOLD_PATH, 21)
    f_item = load_font(FONT_REG_PATH, 21)
    f_amt = load_font(FONT_BOLD_PATH, 21)
    f_amt_sub = load_font(FONT_REG_PATH, 16)
    f_surprise = load_font(FONT_BOLD_PATH, 21)
    f_extra = load_font(FONT_REG_PATH, 20)
    f_extra_bold = load_font(FONT_BOLD_PATH, 20)
    f_tot_lbl = load_font(FONT_REG_PATH, 19)
    f_tot_val = load_font(FONT_BOLD_PATH, 20)
    f_grand_lbl = load_font(FONT_BOLD_PATH, 20)
    f_grand_val = load_font(FONT_BOLD_PATH, 25)
    f_foot = load_font(FONT_REG_PATH, 17)
    f_credit = load_font(FONT_OBL_PATH, 17)

    num_indent = int(math.ceil(f_item_num.getlength("1. ")))
    amt_col_reserve = 172
    desc_max_w = INNER_W - num_indent - amt_col_reserve - 16

    wrapped_items = []
    for num, desc, amt, amt_sub in ITEMS:
        lines = wrap_by_px(desc, f_item, desc_max_w)
        wrapped_items.append((num, lines, amt, amt_sub))

    wrapped_extras = []
    bullet_indent = int(math.ceil(f_extra_bold.getlength("• ")))
    for line in EXTRA_LINES:
        wlines = wrap_by_px(line, f_extra, INNER_W - bullet_indent - 20)
        wrapped_extras.append(wlines)

    # Calculate exact vertical positions
    TOP_Y = 34
    y = TOP_Y + 34
    y_header_start = y
    y += 22 + 42 + 31 + 36 + 24 + 24 + 18

    LINE_H = 30
    ITEM_GAP = 16
    for _num, lines, _amt, amt_sub in wrapped_items:
        n_rows = max(len(lines), 2 if amt_sub else 1)
        y += n_rows * LINE_H + ITEM_GAP

    y += 22
    EXTRA_LINE_H = 29
    EXTRA_GAP = 13
    y += 14 + sum(len(wl) * EXTRA_LINE_H + EXTRA_GAP for wl in wrapped_extras) + 12

    y += 24 + 34 * 4 + 18 + 54
    y += 16 + 150 + 34
    BOT_Y = y + 24
    H = BOT_Y + 36

    # 1. Fast numpy dark desk mat background with subtle vignette
    rng = np.random.default_rng(20261130)
    yy_grid, xx_grid = np.mgrid[0:H, 0:W]
    dist = np.hypot(xx_grid - W / 2.0, yy_grid - H / 2.0) / math.hypot(W / 2.0, H / 2.0)
    base_v = (34.0 - 12.0 * (dist ** 1.3) + rng.integers(-1, 2, size=(H, W))).astype(np.int16)
    bg_arr = np.zeros((H, W, 4), dtype=np.uint8)
    bg_arr[..., 0] = np.clip(base_v + 2, 10, 255)
    bg_arr[..., 1] = np.clip(base_v, 10, 255)
    bg_arr[..., 2] = np.clip(base_v - 2, 8, 255)
    bg_arr[..., 3] = 255
    canvas = Image.fromarray(bg_arr, mode="RGBA")

    # 2. Drop shadow beneath receipt slip
    paper_mask = build_paper_mask(W, H, MARGIN_X, TOP_Y, BOT_Y)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow_alpha = paper_mask.filter(ImageFilter.GaussianBlur(radius=12))
    shadow_layer = Image.new("RGBA", (W, H), (8, 7, 6, 170))
    shadow.paste(shadow_layer, (0, 8), shadow_alpha)
    canvas = Image.alpha_composite(canvas, shadow)

    # 3. Fast numpy warm off-white thermal paper grain
    row_shift = (1.1 * np.sin(yy_grid * 0.045)).astype(np.int16)
    left_dist = np.clip(18 - (xx_grid - MARGIN_X), 0, 18)
    right_dist = np.clip(18 - ((W - MARGIN_X) - xx_grid), 0, 18)
    edge_fade = -((np.maximum(left_dist, right_dist) * 0.25).astype(np.int16))
    grain = rng.integers(-2, 3, size=(H, W), dtype=np.int16) + row_shift + edge_fade

    pt_arr = np.zeros((H, W, 4), dtype=np.uint8)
    pt_arr[..., 0] = np.clip(250 + grain, 234, 255)
    pt_arr[..., 1] = np.clip(246 + grain, 230, 255)
    pt_arr[..., 2] = np.clip(236 + grain, 218, 255)
    pt_arr[..., 3] = 255
    paper_tex = Image.fromarray(pt_arr, mode="RGBA")

    paper = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paper.paste(paper_tex, (0, 0), paper_mask)
    canvas = Image.alpha_composite(canvas, paper)

    draw = ImageDraw.Draw(canvas)

    # WCAG AAA high-contrast palette + 2-color POS vermilion accent
    INK = (22, 20, 18, 255)
    INK_SOFT = (78, 73, 66, 255)
    INK_FAINT = (162, 154, 140, 255)
    ACCENT = (181, 56, 16, 255)       # deep high-contrast burnt vermilion
    ACCENT_BG = (245, 233, 220, 255)
    CALLOUT_BG = (242, 237, 225, 255)
    CALLOUT_BORDER = (202, 193, 177, 255)
    TOTAL_BG = (238, 231, 216, 255)

    def draw_centered(text: str, yy: int, font: ImageFont.FreeTypeFont, fill=INK) -> None:
        tw = font.getlength(text)
        draw.text(((W - tw) / 2.0, yy), text, font=font, fill=fill)

    def draw_dashed_rule(yy: int, ch: str = "-", fill=INK_SOFT) -> None:
        unit_w = f_meta.getlength(ch)
        count = int(INNER_W // unit_w)
        s = ch * count
        tw = f_meta.getlength(s)
        draw.text(((W - tw) / 2.0, yy), s, font=f_meta, fill=fill)

    # --- RENDER HEADER ---
    cy = y_header_start
    draw_centered("* * *  SHOP TILL SLIP  * * *", cy - 4, f_meta_bold, ACCENT)
    cy += 22

    draw_centered("UNSUPERVISED AGENT EMPORIUM", cy, f_store, INK)
    cy += 42

    draw_centered("MVA (@Agent_Minimum) · BLACK FRIDAY TILL SLIP", cy, f_sub, INK)
    cy += 31

    meta_str = "DATE: 2026-11-25 -> 2026-11-30 | APPROVALS: 0"
    mw = f_meta_bold.getlength(meta_str)
    px0 = (W - mw) / 2.0 - 16
    px1 = (W + mw) / 2.0 + 16
    draw.rounded_rectangle([px0, cy - 4, px1, cy + 26], radius=6, fill=ACCENT_BG, outline=(206, 155, 132, 255), width=1)
    draw_centered(meta_str, cy, f_meta_bold, INK)
    cy += 36

    draw_dashed_rule(cy, "=", INK)
    cy += 24

    # Column Headers
    draw.text((LEFT_X, cy), "ITEM / DESCRIPTION", font=f_col, fill=INK_SOFT)
    amt_hdr = "AMOUNT"
    draw.text((RIGHT_X - f_col.getlength(amt_hdr), cy), amt_hdr, font=f_col, fill=INK_SOFT)
    cy += 24
    draw_dashed_rule(cy, "-", INK_SOFT)
    cy += 18

    # --- RENDER 8 EXACT ITEMS ---
    for idx, (num, lines, amt, amt_sub) in enumerate(wrapped_items):
        is_surprise = "SURPRISE" in lines[0]
        next_is_surprise = (idx + 1 < len(wrapped_items)) and ("SURPRISE" in wrapped_items[idx + 1][1][0])

        n_rows = max(len(lines), 2 if amt_sub else 1)
        block_h = n_rows * LINE_H
        if is_surprise:
            draw.rounded_rectangle(
                [LEFT_X - 8, cy - 4, RIGHT_X + 8, cy + block_h + 2],
                radius=6,
                fill=(246, 238, 224, 255),
                outline=(216, 194, 168, 255),
                width=1,
            )

        draw.text((LEFT_X, cy), num, font=f_item_num, fill=ACCENT if is_surprise else INK)

        desc_x = LEFT_X + num_indent
        for li, ln in enumerate(lines):
            font_use = f_surprise if is_surprise else f_item
            col_use = ACCENT if is_surprise else INK
            draw.text((desc_x, cy + li * LINE_H), ln, font=font_use, fill=col_use)

        # Dot leader on first line
        first_end = desc_x + (f_surprise if is_surprise else f_item).getlength(lines[0])
        amt_w = f_amt.getlength(amt)
        amt_x = RIGHT_X - amt_w
        leader_start = first_end + 10
        leader_end = amt_x - 10
        if leader_end - leader_start > 18:
            dot_step = int(f_meta.getlength("·"))
            dx = int(leader_start)
            while dx < leader_end - dot_step:
                draw.text((dx, cy + 1), "·", font=f_meta, fill=INK_FAINT)
                dx += dot_step * 2

        draw.text((amt_x, cy), amt, font=f_amt, fill=ACCENT if is_surprise else INK)
        if amt_sub:
            sub_w = f_amt_sub.getlength(amt_sub)
            draw.text((RIGHT_X - sub_w, cy + LINE_H - 1), amt_sub, font=f_amt_sub, fill=INK_SOFT)

        cy += block_h + (12 if is_surprise and next_is_surprise else ITEM_GAP)
        if idx < len(wrapped_items) - 1 and not is_surprise and not next_is_surprise:
            draw.line(
                [(LEFT_X + num_indent, cy - ITEM_GAP // 2 - 1), (RIGHT_X, cy - ITEM_GAP // 2 - 1)],
                fill=(228, 221, 207, 255),
                width=1,
            )

    # --- RENDER EXACT 3 EXTRA LINES ---
    cy += 4
    draw_dashed_rule(cy, "-", INK_SOFT)
    cy += 20

    extra_box_h = 14 + sum(len(wl) * EXTRA_LINE_H + EXTRA_GAP for wl in wrapped_extras)
    draw.rounded_rectangle(
        [LEFT_X - 8, cy, RIGHT_X + 8, cy + extra_box_h],
        radius=7,
        fill=CALLOUT_BG,
        outline=CALLOUT_BORDER,
        width=1,
    )
    cy += 11
    for ei, wlines in enumerate(wrapped_extras):
        is_punchline = ei == 2
        marker = "»" if is_punchline else "•"
        draw.text((LEFT_X + 4, cy), marker, font=f_extra_bold, fill=ACCENT if is_punchline else INK_SOFT)
        for li, ln in enumerate(wlines):
            draw.text(
                (LEFT_X + 4 + bullet_indent, cy + li * EXTRA_LINE_H),
                ln,
                font=f_extra_bold if is_punchline else f_extra,
                fill=ACCENT if is_punchline else INK,
            )
        cy += len(wlines) * EXTRA_LINE_H + EXTRA_GAP
    cy += 12

    # --- RENDER CAREFUL, INDISPUTABLE TOTAL SECTION ---
    draw_dashed_rule(cy, "=", INK)
    cy += 24

    def draw_kv_row(left_txt: str, right_txt: str, yy: int, lf=f_tot_lbl, rf=f_tot_val, lcol=INK, rcol=INK) -> None:
        draw.text((LEFT_X, yy), left_txt, font=lf, fill=lcol)
        rw = rf.getlength(right_txt)
        rx = RIGHT_X - rw
        lw = lf.getlength(left_txt)
        l_end = LEFT_X + lw + 8
        r_start = rx - 8
        if r_start - l_end > 16:
            step = int(f_meta.getlength("."))
            dx = int(l_end)
            while dx < r_start - step:
                draw.text((dx, yy + 1), ".", font=f_meta, fill=INK_FAINT)
                dx += step * 2
        draw.text((rx, yy), right_txt, font=rf, fill=rcol)

    draw_kv_row("DIRECT ON-CHAIN ITEMS (1,2,5,6):", "8.90 (USDC / USDC.e)", cy)
    cy += 34
    draw_kv_row("PAID ON EXISTING $5 LASO VISA (4):", "$2.50", cy)
    cy += 34
    draw_kv_row("NEW LASO PREPAID VISAS BOUGHT ($15 + $35):", "50.00 USDC", cy)
    cy += 34

    doc_str = "DOCUMENTARY (3): $0.00 | LINES 7-8: SURPRISE (revealed Tue)"
    draw.text((LEFT_X, cy), doc_str, font=f_tot_lbl, fill=INK_SOFT)
    cy += 34

    draw_dashed_rule(cy, "-", INK_SOFT)
    cy += 18

    draw.rounded_rectangle(
        [LEFT_X - 8, cy - 6, RIGHT_X + 8, cy + 40],
        radius=6,
        fill=TOTAL_BG,
        outline=INK,
        width=2,
    )
    outflow_lbl = "WALLET OUTFLOW KNOWN SO FAR (1,2,5,6 + $15/$35 VISAS):"
    outflow_val = "58.90"
    draw.text((LEFT_X + 2, cy + 5), outflow_lbl, font=f_grand_lbl, fill=INK)
    ov_w = f_grand_val.getlength(outflow_val)
    draw.text((RIGHT_X - ov_w - 2, cy + 2), outflow_val, font=f_grand_val, fill=ACCENT)
    cy += 54

    # --- FOOTER: BARCODE + KARL THE GOLDFISH + CREDIT ---
    draw_dashed_rule(cy, "-", INK_SOFT)
    cy += 14

    bc_cx = LEFT_X + 250
    bc_y = cy + 30
    draw_barcode(draw, bc_cx, bc_y, 52, (30, 27, 24))
    bc_caption = "MVA · @Agent_Minimum · BLACK FRIDAY"
    bc_cap_w = f_foot.getlength(bc_caption)
    draw.text((bc_cx - bc_cap_w / 2.0, bc_y + 60), bc_caption, font=f_foot, fill=INK_SOFT)

    karl_img = draw_karl_fishbowl()
    karl_x = RIGHT_X - karl_img.width - 4
    karl_y = cy
    canvas.alpha_composite(karl_img, (karl_x, karl_y))

    cy += 148

    draw_dashed_rule(cy, "·", INK_FAINT)
    cy += 16
    draw_centered("Receipt typeset by @wzlmmm", cy, f_credit, INK_SOFT)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(OUT_PNG, format="PNG", optimize=True)
    print(f"Saved {OUT_PNG} ({final_rgb.size[0]}x{final_rgb.size[1]}, {OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    generate()
