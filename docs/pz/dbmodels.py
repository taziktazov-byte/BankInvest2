#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Модели базы данных для раздела 2.2 пояснительной записки.

Оформление повторяет диаграммы из файла ПЗ_Пример.docx:

* инфологическая модель — «плоская» схема в нотации Чена: прямоугольники
  сущностей, ромбы связей, кардинальность у концов линий, подписи на русском
  языке и общая легенда под схемой;
* даталогическая модель — таблицы в стиле Microsoft SQL Server Management
  Studio (Database Diagram): серая шапка с именем таблицы, строки-реквизиты,
  пиктограмма ключа у первичного ключа, связи «птичья лапка» со стороны
  «многих»;
* физическая модель — те же таблицы, но в две графы «реквизит | тип данных»,
  как на физической схеме.

Всё рисуется в оттенках серого: так диаграммы выглядят как снимок из
инструмента моделирования, а не как цветная картинка.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diploma"))

from make_figures import Svg, BLACK, WHITE, GREY          # noqa: E402

GREY_HDR = "#e6e6e6"          # шапка таблицы, как в SSMS
GREY_ROW = "#f7f7f7"          # чередование строк
GREY_LINE = "#9a9a9a"          # линии-разделители строк
FONT_S = 11.5                 # кегль реквизитов
FONT_H = 13.5                 # кегль имени таблицы


# ------------------------------------------------------------------ помощники
def _key(s, x, y):
    """Пиктограмма ключа (первичный ключ), как в SSMS."""
    s.add(f'<circle cx="{x:.1f}" cy="{y - 3.5:.1f}" r="3.4" fill="{BLACK}"/>')
    s.add(f'<line x1="{x + 3:.1f}" y1="{y - 3.5:.1f}" x2="{x + 10:.1f}" '
          f'y2="{y - 3.5:.1f}" stroke="{BLACK}" stroke-width="1.6"/>')
    s.add(f'<line x1="{x + 7:.1f}" y1="{y - 3.5:.1f}" x2="{x + 7:.1f}" '
          f'y2="{y + 1.5:.1f}" stroke="{BLACK}" stroke-width="1.4"/>')


def table(s, x, y, name, cols, w=300, with_types=False, size=FONT_S, row_h=22):
    """Таблица в стиле SSMS. cols — список (имя, ключ, тип).

    Возвращает геометрию таблицы и функцию row(имя) — вертикальный центр
    строки реквизита, чтобы связи приходили точно в нужную строку.
    """
    head = 26
    h = head + row_h * len(cols)
    s.rect(x, y, w, h, fill=WHITE, sw=1.3)
    s.rect(x, y, w, head, fill=GREY_HDR, sw=1.3)
    s.text(x + w / 2, y + head / 2 + 4.6, name, size=FONT_H, bold=True)
    for i, (col, key, typ) in enumerate(cols):
        cy = y + head + row_h * i
        if i % 2 == 1:
            s.rect(x, cy, w, row_h, fill=GREY_ROW, sw=0)
        if i:
            s.add(f'<line x1="{x:.1f}" y1="{cy:.1f}" x2="{x + w:.1f}" y2="{cy:.1f}" '
                  f'stroke="{GREY_LINE}" stroke-width="0.7"/>')
        tx = x + 10
        if key == "PK":
            _key(s, x + 13, cy + row_h / 2)
            tx = x + 32
        basis = cy + row_h / 2 + 4
        s.text(tx, basis, col, size=size)
        if key == "FK":
            s.text(tx + s.text_w(col, size) + 6, basis, "FK", size=size - 1.5,
                   italic=True)
        if with_types:
            s.text(x + w - 9, basis, typ, size=size - 1.5, anchor="end")
    # внешняя рамка поверх заливки строк
    s.rect(x, y, w, h, fill="none", sw=1.3)

    def row(key_name):
        for i, (col, _k, _t) in enumerate(cols):
            if col == key_name:
                return y + head + row_h * i + row_h / 2
        raise KeyError(f"{name}.{key_name}")

    return {"x": x, "y": y, "w": w, "h": h, "name": name, "row": row,
            "top": y, "bottom": y + h, "cx": x + w / 2}


def _elbow(s, pts, dash=None, sw=1.5):
    """Ломаная линия связи с небольшими скруглениями в углах."""
    d = f'M {pts[0][0]:.1f} {pts[0][1]:.1f}'
    for px, py in pts[1:]:
        d += f' L {px:.1f} {py:.1f}'
    s.path(d, sw=sw, dash=dash)


def _crow(s, x, y, side, size=9):
    """«Птичья лапка» — сторона «многие». side: l, r, t, b (куда смотрит)."""
    if side == "l":
        s.line(x, y, x - size, y - size * 0.55, sw=1.4)
        s.line(x, y, x - size, y, sw=1.4)
        s.line(x, y, x - size, y + size * 0.55, sw=1.4)
    elif side == "r":
        s.line(x, y, x + size, y - size * 0.55, sw=1.4)
        s.line(x, y, x + size, y, sw=1.4)
        s.line(x, y, x + size, y + size * 0.55, sw=1.4)
    elif side == "t":
        s.line(x, y, x - size * 0.55, y - size, sw=1.4)
        s.line(x, y, x, y - size, sw=1.4)
        s.line(x, y, x + size * 0.55, y - size, sw=1.4)
    else:
        s.line(x, y, x - size * 0.55, y + size, sw=1.4)
        s.line(x, y, x, y + size, sw=1.4)
        s.line(x, y, x + size * 0.55, y + size, sw=1.4)


def _one(s, x, y, side):
    """Метка «один» — короткая поперечная черта у конца связи."""
    if side in ("l", "r"):
        s.line(x, y - 7, x, y + 7, sw=1.6)
    else:
        s.line(x - 7, y, x + 7, y, sw=1.6)


def _legend(s, x, y, lines, title="Условные обозначения"):
    s.text(x, y, title, size=12, bold=True, anchor="start")
    for i, t in enumerate(lines):
        s.text(x, y + 20 + i * 17, t, size=11, anchor="start")


# ------------------------------------------------------------ инфологическая
def infological(path):
    """Инфологическая модель БД (нотация Чена): 13 сущностей и связи.

    Раскладка — сетка 4 x 4 с проверенными зазорами: сущности стоят в узлах,
    связи рисуются между соседними узлами, обходные маршруты проложены в
    промежутках между рядами. Поэтому линии не пересекают прямоугольники и
    подписи не наезжают друг на друга. Оформление монохромное, как на
    диаграммах в инструментах моделирования: белые прямоугольники, серые
    ромбы, чёрные линии и подписи.
    """
    s = Svg(1760, 1220)
    EW, EH = 216, 58
    CX = [155, 566, 977, 1388]        # центры колонок
    CY = [200, 470, 740, 1010]        # центры рядов

    G = {}

    def ent(key, col, row, name, w=EW):
        cx, cy = CX[col], CY[row]
        s.rect(cx - w / 2, cy - EH / 2, w, EH, fill=WHITE, sw=1.5)
        s.text(cx, cy + 5.5, name, size=13.5, bold=True)
        G[key] = {"cx": cx, "cy": cy, "w": w, "h": EH}

    def dia(cx, cy, name, w=124, h=54):
        s.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
               fill="#e8e8e8", sw=1.2)
        s.text(cx, cy + 4, name, size=11)

    def hlink(a, b, word, left_card, right_card):
        """Связь по горизонтали: сущность — ромб — сущность (a левее b)."""
        A, B = G[a], G[b]
        y = A["cy"]
        x1, x2 = A["cx"] + A["w"] / 2, B["cx"] - B["w"] / 2
        mx = (x1 + x2) / 2
        s.line(x1, y, mx - 30, y, sw=1.4)
        s.line(mx + 30, y, x2, y, sw=1.4)
        dia(mx, y, word)
        if left_card:
            s.label(x1 + 16, y - 15, left_card, size=11.5)
        if right_card:
            s.label(x2 - 16, y - 15, right_card, size=11.5)

    def vlink(a, b, word, top_card, bottom_card):
        """Связь по вертикали: сущность — ромб — сущность (a выше b)."""
        A, B = G[a], G[b]
        x = A["cx"]
        y1, y2 = A["cy"] + A["h"] / 2, B["cy"] - B["h"] / 2
        my = (y1 + y2) / 2
        s.line(x, y1, x, my - 30, sw=1.4)
        s.line(x, my + 30, x, y2, sw=1.4)
        dia(x, my, word)
        if top_card:
            s.label(x + 20, y1 + 22, top_card, size=11.5, anchor="start")
        if bottom_card:
            s.label(x + 20, y2 - 8, bottom_card, size=11.5, anchor="start")

    # ---------------- сущности
    ent("Users", 0, 0, "Пользователи")
    ent("Sessions", 1, 0, "Сеансы работы")
    ent("Issuers", 2, 0, "Эмитенты")
    ent("AuditLog", 3, 0, "Журнал действий")

    ent("Clients", 0, 1, "Клиенты")
    ent("DepositCertificates", 1, 1, "Депозитные сертификаты", w=250)
    ent("Securities", 2, 1, "Ценные бумаги")
    ent("Listings", 3, 1, "Предложения")

    ent("DepoAccounts", 0, 2, "Счета депо", w=232)
    ent("Holdings", 1, 2, "Позиции портфеля")
    ent("PriceHistory", 2, 2, "История цен")
    ent("Transactions", 3, 2, "Сделки")

    ent("InvestmentProjects", 1, 3, "Инвестиционные проекты", w=250)

    # ---------------- связи 1 : N
    hlink("Users", "Sessions", "авторизует", "1", "N")
    vlink("Users", "Clients", "владеет", "1", "N")
    hlink("Clients", "DepositCertificates", "оформляет", "1", "N")
    vlink("Clients", "DepoAccounts", "имеет", "1", "N")
    vlink("Issuers", "Securities", "выпускает", "1", "N")
    hlink("Securities", "Listings", "выставлено", "1", "N")
    vlink("Securities", "PriceHistory", "имеет", "1", "N")
    vlink("Listings", "Transactions", "порождает", "1", "N")
    hlink("DepoAccounts", "Holdings", "состоит из", "1", "N")

    # Holdings — Securities: N : 1; именно через Holdings разрешена связь M : N
    A, B = G["Securities"], G["Holdings"]
    s.path(f"M {A['cx'] - 88} {A['cy'] + A['h'] / 2} L {A['cx'] - 88} {660} "
           f"L {B['cx'] + 84} {660} L {B['cx'] + 84} {B['cy'] - B['h'] / 2}", sw=1.4)
    s.label(A["cx"] - 100, A["cy"] + A["h"] / 2 + 20, "1", size=11.5)
    s.label(B["cx"] + 96, B["cy"] - B["h"] / 2 - 26, "N", size=11.5, anchor="start")

    # DepoAccounts — Transactions: сделка проводится по счёту депо
    d, t = G["DepoAccounts"], G["Transactions"]
    y_low = 880
    s.path(f"M {d['cx'] - 70} {d['cy'] + d['h'] / 2} L {d['cx'] - 70} {y_low} "
           f"L {t['cx']} {y_low} L {t['cx']} {t['cy'] + t['h'] / 2}", sw=1.4)
    s.label(d["cx"] - 70, d["cy"] + d["h"] / 2 + 22, "1", size=11.5)
    s.label(t["cx"] + 16, y_low - 12, "N", size=11.5, anchor="start")

    # Securities — Transactions: бумага, по которой заключена сделка
    sec = G["Securities"]
    y_mid = 640
    s.path(f"M {sec['cx'] + 60} {sec['cy'] + sec['h'] / 2} L {sec['cx'] + 60} {y_mid} "
           f"L {t['cx'] - t['w'] / 2 - 34} {y_mid} "
           f"L {t['cx'] - t['w'] / 2 - 34} {t['cy']} L {t['cx'] - t['w'] / 2} {t['cy']}", sw=1.4)
    s.label(sec["cx"] + 72, sec["cy"] + sec["h"] / 2 + 20, "1", size=11.5, anchor="start")
    s.label(t["cx"] - t["w"] / 2 - 46, t["cy"] - 13, "N", size=11.5, anchor="end")

    # Users — AuditLog: журнал ведётся по логину, внешнего ключа нет
    u, al = G["Users"], G["AuditLog"]
    s.path(f"M {u['cx']} {u['cy'] - u['h'] / 2} L {u['cx']} 112 L {al['cx']} 112 "
           f"L {al['cx']} {al['cy'] - al['h'] / 2}", sw=1.4, dash="7,5")
    s.label(u["cx"] + 18, u["cy"] - u["h"] / 2 - 10, "1", size=11.5, anchor="start")
    s.label(al["cx"] + 18, al["cy"] - al["h"] / 2 - 10, "N", size=11.5, anchor="start")

    # ---------------- условные обозначения
    y0 = 1105
    s.text(880, y0, "Типы связей: 1 : N — «один ко многим», все связи схемы "
                    "реализованы внешними ключами;", size=13)
    s.text(880, y0 + 26, "M : N — «многие ко многим» между счётом депо и выпуском "
                         "ценной бумаги, разрешена ассоциативной", size=13)
    s.text(880, y0 + 47, "сущностью «Позиции портфеля» (пара «счёт — выпуск» уникальна);",
           size=13)
    s.text(880, y0 + 73, "пунктир — запись создаёт система, а не пользователь; "
                         "«Инвестиционные проекты» связей не имеют:", size=13)
    s.text(880, y0 + 94, "проект не относится ни к бумаге, ни к счёту депо и "
                         "оценивается отдельно.", size=13)
    open(path, "w", encoding="utf-8").write(s.svg())
    return path


# --------------------------------------------------------------- даталогическая
# --------------------------------------------------- общий каркас контуров
CLIENTS_COLS = {
    "Clients": [("Id", "PK", "INT IDENTITY"), ("Name", "", "NVARCHAR(200)"),
                ("UNP", "", "CHAR(9)"), ("Kind", "", "NVARCHAR(10)"),
                ("Address", "", "NVARCHAR(300)"), ("Contacts", "", "NVARCHAR(200)"),
                ("Status", "", "NVARCHAR(30)")],
    "Users": [("Id", "PK", "INT IDENTITY"), ("CompanyId", "", "NVARCHAR(30)"),
              ("Login", "", "NVARCHAR(50)"), ("PasswordHash", "", "CHAR(64)"),
              ("Role", "", "NVARCHAR(20)"), ("ClientId", "FK", "INT"),
              ("IsActive", "", "BIT")],
    "Sessions": [("Token", "PK", "NVARCHAR(64)"), ("UserId", "FK", "INT"),
                 ("Login", "", "NVARCHAR(50)"), ("Role", "", "NVARCHAR(20)"),
                 ("ClientId", "", "INT"), ("Client", "", "NVARCHAR(200)"),
                 ("Lang", "", "NVARCHAR(5)"), ("CreatedAt", "", "DATETIME2"),
                 ("SeenAt", "", "DATETIME2")],
    "AuditLog": [("Id", "PK", "BIGINT IDENTITY"), ("At", "", "DATETIME2"),
                 ("UserLogin", "", "NVARCHAR(50)"), ("Action", "", "NVARCHAR(100)"),
                 ("Details", "", "NVARCHAR(500)")],
    "DepoAccounts": [("Id", "PK", "INT IDENTITY"), ("ClientId", "FK", "INT"),
                     ("Number", "", "NVARCHAR(30)"), ("Opened", "", "DATE")],
    "Holdings": [("Id", "PK", "INT IDENTITY"), ("DepoAccountId", "FK", "INT"),
                 ("SecurityId", "FK", "INT"), ("Quantity", "", "INT"),
                 ("TargetPct", "", "DECIMAL(5,2)")],
    "DepositCertificates": [("Id", "PK", "INT IDENTITY"), ("ClientId", "FK", "INT"),
                            ("Amount", "", "DECIMAL(18,2)"), ("Rate", "", "DECIMAL(5,2)"),
                            ("DemandRate", "", "DECIMAL(5,2)"), ("StartDate", "", "DATE"),
                            ("EndDate", "", "DATE"), ("Status", "", "NVARCHAR(20)")],
    "InvestmentProjects": [("Id", "PK", "INT IDENTITY"), ("Name", "", "NVARCHAR(200)"),
                           ("Rate", "", "DECIMAL(6,2)"), ("CashFlows", "", "NVARCHAR(500)")],
    "Issuers": [("Id", "PK", "INT IDENTITY"), ("Name", "", "NVARCHAR(200)")],
    "Securities": [("Id", "PK", "INT IDENTITY"), ("Symbol", "", "NVARCHAR(20)"),
                   ("Name", "", "NVARCHAR(200)"), ("IssuerId", "FK", "INT"),
                   ("Kind", "", "NVARCHAR(50)"), ("Segment", "", "NVARCHAR(50)"),
                   ("Nominal", "", "DECIMAL(18,2)"), ("Volume", "", "INT"),
                   ("Rate", "", "DECIMAL(5,2)"), ("ExpenseRatio", "", "DECIMAL(5,2)"),
                   ("Status", "", "NVARCHAR(30)"), ("Price", "", "DECIMAL(18,2)"),
                   ("PrevPrice", "", "DECIMAL(18,2)")],
    "PriceHistory": [("Id", "PK", "BIGINT IDENTITY"), ("SecurityId", "FK", "INT"),
                     ("At", "", "DATETIME2"), ("Price", "", "DECIMAL(18,2)")],
    "Listings": [("Id", "PK", "INT IDENTITY"), ("SellerClientId", "FK", "INT"),
                 ("SecurityId", "FK", "INT"), ("Quantity", "", "INT"),
                 ("Price", "", "DECIMAL(18,2)"), ("Status", "", "NVARCHAR(20)"),
                 ("CreatedAt", "", "DATETIME2")],
    "Transactions": [("Id", "PK", "INT IDENTITY"), ("DepoAccountId", "FK", "INT"),
                     ("SecurityId", "FK", "INT"), ("Type", "", "NVARCHAR(10)"),
                     ("Quantity", "", "INT"), ("Price", "", "DECIMAL(18,2)"),
                     ("Commission", "", "DECIMAL(18,2)"), ("Status", "", "NVARCHAR(20)"),
                     ("Date", "", "DATETIME2")],
}


def _clients_layout(path, with_types):
    """Клиентский и портфельный контуры: логическая или физическая схема."""
    s = Svg(1700, 1160)
    W = 320

    def t(name, x, y, w=W):
        cols = CLIENTS_COLS[name]
        if not with_types:
            cols = [(c, k, "") for c, k, _t in cols]
        return table(s, x, y, name, cols, w=w, with_types=with_types)

    clients = t("Clients", 40, 100)
    users = t("Users", 40, 400)
    sessions = t("Sessions", 40, 690)
    audit = t("AuditLog", 40, 1020)
    depo = t("DepoAccounts", 640, 100)
    holdings = t("Holdings", 640, 320)
    certs = t("DepositCertificates", 640, 570)
    projects = t("InvestmentProjects", 640, 880)

    R = clients["x"] + W                       # правый край левой колонки

    # Clients → DepoAccounts
    y = clients["row"]("Id")
    _elbow(s, [(R, y), (R + 60, y), (R + 60, depo["row"]("ClientId")),
               (depo["x"], depo["row"]("ClientId"))])
    _one(s, R + 14, y, "r")
    _crow(s, depo["x"] - 1, depo["row"]("ClientId"), "l")

    # DepoAccounts → Holdings
    x = depo["x"] + 160
    _elbow(s, [(x, depo["bottom"]), (x, holdings["top"])])
    _one(s, x, depo["bottom"] + 13, "b")
    _crow(s, x, holdings["top"] - 1, "t")

    # Clients → DepositCertificates
    y = clients["bottom"] - 8
    _elbow(s, [(R, y), (R + 76, y), (R + 76, certs["row"]("ClientId")),
               (certs["x"], certs["row"]("ClientId"))])
    _one(s, R + 14, y, "r")
    _crow(s, certs["x"] - 1, certs["row"]("ClientId"), "l")

    # Users → Clients
    y = users["row"]("ClientId")
    _elbow(s, [(users["x"], y), (16, y), (16, clients["row"]("Id")),
               (clients["x"], clients["row"]("Id"))])
    _crow(s, clients["x"] - 1, clients["row"]("Id"), "l")

    # Users → Sessions
    x = users["x"] + 150
    _elbow(s, [(x, users["bottom"]), (x, sessions["top"])])
    _one(s, x, users["bottom"] + 13, "b")
    _crow(s, x, sessions["top"] - 1, "t")

    # Users → AuditLog: обход справа, иначе линия прошла бы по таблице Sessions
    x_out = 470
    y = users["row"]("Login")
    y2 = audit["row"]("UserLogin")
    _elbow(s, [(users["x"] + W, y), (x_out, y), (x_out, y2), (audit["x"] + W, y2)],
           dash="7 5")
    for i, txt in enumerate(("по логину,", "без внешнего", "ключа")):
        s.text(x_out + 8, y2 - 46 + i * 15, txt, size=10.5, anchor="start")

    _legend(s, 1080, 120, [
        "PK — первичный ключ (пиктограмма ключа);",
        "FK — внешний ключ;",
        "«птичья лапка» — сторона «многие»;",
        "пунктир — связь по значению, без внешнего ключа;",
        "серые строки — чередование записей таблицы.",
    ])
    s.text(1080, 232, "Инвестиционные проекты внешних ключей не имеют:", size=11.5,
           anchor="start")
    s.text(1080, 252, "проект не относится ни к бумаге, ни к счёту депо", size=11.5,
           anchor="start")
    s.text(1080, 272, "и оценивается методами дисконтирования.", size=11.5, anchor="start")

    if with_types:
        s.text(1080, 330, "Типы данных:", size=12, bold=True, anchor="start")
        for i, txt in enumerate([
                "INT IDENTITY — целое с автоинкрементом;",
                "BIGINT IDENTITY — для истории цен;",
                "NVARCHAR(n) — строка переменной длины;",
                "CHAR(n) — строка фиксированной длины;",
                "DECIMAL(p,s) — денежная величина;",
                "DATE / DATETIME2 — дата и дата-время;",
                "BIT — логическое значение."]):
            s.text(1080, 352 + i * 18, txt, size=11, anchor="start")
        s.text(1080, 500, "Ограничения и индексы:", size=12, bold=True, anchor="start")
        for i, txt in enumerate([
                "PK — первичные ключи таблиц;",
                "FK — внешние ключи с ON DELETE CASCADE;",
                "UX_Holdings — уникальная пара",
                "     «счёт депо — выпуск»;",
                "IX_Listings — «выпуск — статус»;",
                "UX_PriceHistory — «выпуск — время»."]):
            s.text(1080, 522 + i * 18, txt, size=11, anchor="start")

    open(path, "w", encoding="utf-8").write(s.svg())
    return path


def _market_layout(path, with_types):
    """Рыночный контур и сделки: логическая или физическая схема."""
    s = Svg(1780, 1150)
    W = 300
    L1, L2, R1 = 40, 400, 1180

    def t(name, x, y):
        cols = CLIENTS_COLS[name]
        if not with_types:
            cols = [(c, k, "") for c, k, _t in cols]
        return table(s, x, y, name, cols, w=W, with_types=with_types)

    issuers = t("Issuers", L1, 90)
    securities = t("Securities", L1, 240)
    prices = t("PriceHistory", L1, 640)
    listings = t("Listings", L2, 640)
    tx = t("Transactions", R1, 240)
    clients = t("Clients", R1, 790)
    depo = t("DepoAccounts", R1, 540)

    # Issuers → Securities
    x = L1 + 150
    _elbow(s, [(x, issuers["bottom"]), (x, securities["top"])])
    _one(s, x, issuers["bottom"] + 13, "b")
    _crow(s, x, securities["top"] - 1, "t")

    # Securities → PriceHistory
    x = L1 + 90
    _elbow(s, [(x, securities["bottom"]), (x, prices["top"])])
    _one(s, x, securities["bottom"] + 13, "b")
    _crow(s, x, prices["top"] - 1, "t")

    # Securities → Listings
    _elbow(s, [(L1 + W, securities["row"]("Price")),
               (370, securities["row"]("Price")), (370, listings["row"]("SecurityId")),
               (L2, listings["row"]("SecurityId"))])
    _one(s, L1 + W + 14, securities["row"]("Price"), "r")
    _crow(s, L2 - 1, listings["row"]("SecurityId"), "l")

    # Securities → Transactions
    _elbow(s, [(L1 + W, securities["row"]("Name")),
               (700, securities["row"]("Name")), (700, 400),
               (R1, 400), (R1, tx["row"]("SecurityId"))])
    _one(s, L1 + W + 14, securities["row"]("Name"), "r")
    _crow(s, R1 - 1, tx["row"]("SecurityId"), "l")

    # DepoAccounts → Transactions
    x = depo["x"] + 90
    _elbow(s, [(x, depo["top"]), (x, tx["bottom"])])
    _one(s, x, depo["top"] - 13, "t")
    _crow(s, x, tx["bottom"] + 1, "b")

    # Clients → DepoAccounts
    x = clients["x"] + 120
    _elbow(s, [(x, clients["top"]), (x, depo["bottom"])])
    _one(s, x, clients["top"] - 13, "t")
    _crow(s, x, depo["bottom"] + 1, "b")

    # Clients → Listings
    _elbow(s, [(clients["x"], clients["row"]("Name")),
               (1120, clients["row"]("Name")), (1120, 800),
               (L2 + W, 800), (L2 + W, listings["bottom"] - 8)])
    _one(s, clients["x"] - 14, clients["row"]("Name"), "l")
    _crow(s, L2 + W + 1, listings["bottom"] - 8, "r")

    _legend(s, 780, 90, [
        "PK — первичный ключ, FK — внешний ключ;",
        "«птичья лапка» — сторона «многие»;",
        "серые строки — чередование записей.",
    ])
    s.text(780, 165, "Связь Listings → Transactions выполнена по смыслу:", size=11.5,
           anchor="start")
    s.text(780, 185, "исполненное предложение создаёт запись сделки,", size=11.5,
           anchor="start")
    s.text(780, 205, "поэтому внешнего ключа между ними нет.", size=11.5, anchor="start")
    if with_types:
        s.text(780, 245, "Типы данных: INT IDENTITY, BIGINT IDENTITY,", size=11.5,
               anchor="start")
        s.text(780, 265, "NVARCHAR(n), CHAR(n), DECIMAL(p,s), DATETIME2.", size=11.5,
               anchor="start")

    open(path, "w", encoding="utf-8").write(s.svg())
    return path


# ------------------------------------------------------------ точки входа
def datalogical_clients(path):
    """Даталогическая модель (клиентский и портфельный контуры)."""
    return _clients_layout(path, with_types=False)


def datalogical_market(path):
    """Даталогическая модель (рыночный контур и сделки)."""
    return _market_layout(path, with_types=False)


def physical_clients(path):
    """Физическая модель (клиентский и портфельный контуры) с типами данных."""
    return _clients_layout(path, with_types=True)


def physical_market(path):
    """Физическая модель (рыночный контур и сделки) с типами данных."""
    return _market_layout(path, with_types=True)
