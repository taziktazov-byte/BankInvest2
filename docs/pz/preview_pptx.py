#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Приблизительный рендер PPTX в PNG для визуальной проверки вёрстки.

В песочнице нет LibreOffice, поэтому слайды рисуются средствами Pillow:
прямоугольники, текст с переносом слов, картинки. Шрифт DejaVu Sans шире
Arial, поэтому перенос получается пессимистичным — переполнение видно.

    /tmp/venv2/bin/python preview_pptx.py "Презентация - Антипов.pptx" /tmp/prev
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

DPI = 150.0
EMU_IN = 914400.0
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def _font(size_pt, bold=False, italic=False):
    name = "DejaVuSans-Bold" if bold else "DejaVuSans"
    px = max(1, int(round(size_pt * DPI / 72.0)))
    return ImageFont.truetype(os.path.join(FONT_DIR, name + ".ttf"), px)


def px(emu):
    return emu / EMU_IN * DPI


def color_of(fmt, default=(0, 0, 0)):
    try:
        if fmt.type is None:
            return None
        return tuple(fmt.fore_color.rgb)
    except Exception:
        return default


def wrap(draw, text, font, width):
    out = []
    for raw in text.split("\n"):
        words = raw.split(" ")
        line = ""
        for w in words:
            t = (line + " " + w).strip() if line else w
            if draw.textlength(t, font=font) <= width or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def draw_text_frame(d, tf, x, y, w, h, warn, tag):
    ml = px(tf.margin_left or 0)
    mr = px(tf.margin_right or 0)
    mt = px(tf.margin_top or 0)
    mb = px(tf.margin_bottom or 0)
    avail_w = max(10, w - ml - mr)
    blocks = []
    total = 0.0
    for p in tf.paragraphs:
        runs = [r for r in p.runs if r.text]
        if not runs:
            blocks.append(([], p, 0, 0))
            continue
        size = max((r.font.size.pt if r.font.size else 18) for r in runs)
        bold = any(r.font.bold for r in runs)
        f = _font(size, bold=bold, italic=any(r.font.italic for r in runs))
        txt = "".join(r.text for r in runs)
        lines = wrap(d, txt, f, avail_w)
        ls = (p.line_spacing or 1.0) if isinstance(p.line_spacing, float) else 1.0
        lh = size * DPI / 72.0 * 1.22 * ls
        sa = (p.space_after.pt if p.space_after is not None else 0) * DPI / 72.0
        blocks.append((lines, p, f, lh))
        total += len(lines) * lh + sa

    inner_h = h - mt - mb
    if total > inner_h + 2:
        warn.append(f"{tag}: текст не влезает ({total:.0f} > {inner_h:.0f} px) "
                    f"«{(blocks[0][0][0] if blocks and blocks[0][0] else '')[:40]}»")

    anchor = tf.vertical_anchor
    cy = y + mt
    if anchor == MSO_ANCHOR.MIDDLE:
        cy = y + mt + (inner_h - total) / 2
    elif anchor == MSO_ANCHOR.BOTTOM:
        cy = y + h - mb - total

    for lines, p, f, lh in blocks:
        if not lines:
            cy += lh
            continue
        sa = (p.space_after.pt if p.space_after is not None else 0) * DPI / 72.0
        for i, line in enumerate(lines):
            tw = d.textlength(line, font=f)
            al = p.alignment
            if al == PP_ALIGN.CENTER:
                lx = x + ml + (avail_w - tw) / 2
            elif al == PP_ALIGN.RIGHT:
                lx = x + ml + (avail_w - tw)
            else:
                lx = x + ml
            col = (0, 0, 0)
            for r in p.runs:
                try:
                    if r.font.color and r.font.color.rgb is not None:
                        col = tuple(r.font.color.rgb)
                        break
                except Exception:
                    pass
            d.text((lx, cy), line, font=f, fill=col)
            cy += lh
        cy += sa


def render(path, outdir):
    prs = Presentation(path)
    W = int(px(prs.slide_width))
    H = int(px(prs.slide_height))
    os.makedirs(outdir, exist_ok=True)
    warnings = []

    for si, slide in enumerate(prs.slides, 1):
        img = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(img)
        for sh in slide.shapes:
            x, y = px(sh.left or 0), px(sh.top or 0)
            w, h = px(sh.width or 0), px(sh.height or 0)
            tag = f"слайд {si} [{sh.shape_type}]"
            if x < -2 or y < -2 or x + w > W + 2 or y + h > H + 2:
                warnings.append(f"{tag}: выходит за границы слайда")
            if sh.shape_type == 13:                       # картинка
                try:
                    pic = Image.open(sh.image.blob and
                                     __import__("io").BytesIO(sh.image.blob))
                    pic = pic.convert("RGB").resize((max(1, int(w)), max(1, int(h))))
                    img.paste(pic, (int(x), int(y)))
                except Exception as e:
                    warnings.append(f"{tag}: картинка не отрисована ({e})")
                continue
            if sh.shape_type == 9:                        # линия-коннектор
                d.line([(x, y), (x + w, y + h)], fill=(40, 55, 71), width=2)
                ang = __import__("math").atan2(h, w)
                L = 10
                x2, y2 = x + w, y + h
                d.polygon([(x2, y2),
                           (x2 - L * __import__("math").cos(ang - 0.4),
                            y2 - L * __import__("math").sin(ang - 0.4)),
                           (x2 - L * __import__("math").cos(ang + 0.4),
                            y2 - L * __import__("math").sin(ang + 0.4))],
                          fill=(40, 55, 71))
                continue
            fill = outline = None
            try:
                if sh.fill.type is not None and str(sh.fill.type) != "MSO_FILL_TYPE.BACKGROUND":
                    fill = tuple(sh.fill.fore_color.rgb)
            except Exception:
                fill = None
            try:
                if sh.line.color and sh.line.color.rgb is not None:
                    outline = tuple(sh.line.color.rgb)
            except Exception:
                outline = None
            lw = max(1, int(px(sh.line.width or 12700)))
            kind = None
            try:
                kind = str(sh.auto_shape_type)
            except Exception:
                kind = None
            if kind and "DIAMOND" in kind:
                d.polygon([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h),
                           (x, y + h / 2)], fill=fill, outline=outline, width=lw)
            elif kind and ("OVAL" in kind or "ELLIPSE" in kind):
                d.ellipse([x, y, x + w, y + h], fill=fill, outline=outline, width=lw)
            elif kind and "ROUNDED" in kind:
                d.rounded_rectangle([x, y, x + w, y + h], radius=min(h, w) * 0.28,
                                    fill=fill, outline=outline, width=lw)
            elif fill or outline:
                d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=lw)
            if sh.has_text_frame and sh.text_frame.text.strip():
                draw_text_frame(d, sh.text_frame, x, y, w, h, warnings, tag)

        img.save(os.path.join(outdir, f"slide{si:02d}.png"))
    return warnings


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else "/tmp/prev"
    ws = render(src, dst)
    print(f"слайдов: {len(os.listdir(dst))}")
    print("\n".join(ws) if ws else "переполнений не найдено")
