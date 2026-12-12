#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Рамка окна для скриншотов пояснительной записки."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
OUT = os.path.join(SHOTS, "framed")

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TITLE_BG = (243, 243, 243)
TITLE_LINE = (214, 214, 214)
TEXT = (32, 32, 32)
MUTED = (110, 110, 110)
GREEN = (56, 189, 150)

TITLES = {
    "screen_login": ("Беларусбанк — Вход в систему", "http://server:8787/"),
    "screen_register": ("Беларусбанк — Регистрация клиента", "http://server:8787/#register"),
    "screen_home": ("Беларусбанк — Главная", "http://server:8787/#home"),
    "screen_clients": ("Беларусбанк — Клиенты", "http://server:8787/#clients"),
    "screen_portfolio": ("Беларусбанк — Инвестиционный портфель клиента",
                         "http://server:8787/#portfolio"),
    "screen_buy": ("Беларусбанк — Покупка ценных бумаг", "http://server:8787/#portfolio"),
    "screen_sell": ("Беларусбанк — Продажа ценных бумаг", "http://server:8787/#portfolio"),
    "screen_stock": ("Беларусбанк — Выпуск ценной бумаги", "http://server:8787/#stock"),
    "screen_transactions": ("Беларусбанк — Транзакции", "http://server:8787/#transactions"),
    "screen_projects": ("Беларусбанк — Инвестиционные проекты", "http://server:8787/#projects"),
    "screen_project_dialog": ("Беларусбанк — Новый инвестиционный проект",
                              "http://server:8787/#projects"),
    "screen_reports": ("Беларусбанк — Отчёты и аналитика", "http://server:8787/#reports"),
    "screen_admin": ("Беларусбанк — Управление пользователями", "http://server:8787/#admin"),
    "screen_client_home": ("Беларусбанк — Личный кабинет", "http://server:8787/#home"),
    "screen_client_portfolio": ("Беларусбанк — Мои активы", "http://server:8787/#portfolio"),
    "screen_offers": ("Беларусбанк — Мои предложения", "http://server:8787/#offers"),
    "screen_help": ("Беларусбанк — Помощь", "http://server:8787/#help"),
    "screen_desktop": ("BankInvest — Настольное приложение сотрудника", "BankInvest.exe"),
}


def _icon(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=GREEN)
    f = ImageFont.truetype(FONT_B, int(s * 0.62))
    d.text((x + s / 2, y + s / 2 - 1), "B", font=f, fill=(255, 255, 255), anchor="mm")


def frame(path, out_path, bar=44, pad=22):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    W, H = w + 2 * pad, h + bar + 2 * pad

    canvas = Image.new("RGB", (W, H), (230, 233, 237))
    d = ImageDraw.Draw(canvas)

    # тень окна
    d.rounded_rectangle([pad - 4, pad - 2, W - pad + 3, H - pad + 3], radius=10,
                        fill=(203, 208, 214))

    # заголовок окна
    d.rounded_rectangle([pad, pad, W - pad, pad + bar], radius=8, fill=TITLE_BG)
    d.rectangle([pad, pad + bar - 12, W - pad, pad + bar], fill=TITLE_BG)
    d.line([pad, pad + bar, W - pad, pad + bar], fill=TITLE_LINE, width=1)

    name = os.path.basename(path)[:-4]
    title, sub = TITLES.get(name, ("BankInvest", "http://server:8787/"))

    _icon(d, pad + 13, pad + (bar - 24) / 2, 24)
    f_title = ImageFont.truetype(FONT, 17)
    f_sub = ImageFont.truetype(FONT, 14)
    d.text((pad + 47, pad + bar / 2), title, font=f_title, fill=TEXT, anchor="lm")
    x_sub = pad + 60 + d.textlength(title, font=f_title)
    if x_sub + d.textlength(sub, font=f_sub) < W - pad - 150:
        d.text((x_sub, pad + bar / 2 + 1), sub, font=f_sub, fill=MUTED, anchor="lm")

    # кнопки окна: свернуть, развернуть, закрыть
    cy = pad + bar // 2
    cx = W - pad - 20
    d.line([cx - 7, cy, cx + 7, cy], fill=TEXT, width=2)
    cx2 = cx - 33
    d.rectangle([cx2 - 7, cy - 7, cx2 + 7, cy + 7], outline=TEXT, width=2)
    cx3 = cx - 66
    d.line([cx3 - 7, cy - 7, cx3 + 7, cy + 7], fill=TEXT, width=2)
    d.line([cx3 + 7, cy - 7, cx3 - 7, cy + 7], fill=TEXT, width=2)

    # содержимое окна
    canvas.paste(img, (pad, pad + bar))
    d.line([pad, pad + bar + h - 1, W - pad, pad + bar + h - 1], fill=(188, 194, 201))

    canvas.save(out_path, optimize=True)
    return out_path


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    names = argv or sorted(f[:-4] for f in os.listdir(SHOTS)
                           if f.startswith("screen_") and f.endswith(".png"))
    for n in names:
        src = os.path.join(SHOTS, n + ".png")
        if not os.path.exists(src):
            print("  ! нет файла", src)
            continue
        out = frame(src, os.path.join(OUT, n + ".png"))
        print("  ✔", os.path.relpath(out, HERE), Image.open(out).size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
