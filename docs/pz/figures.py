#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Диаграммы пояснительной записки BankInvest.

Часть диаграмм (варианты использования, классы, последовательность, кооперация,
состояния, деятельность, компоненты, размещение) уже построена для предыдущей
работы — они переиспользуются из docs/diploma/make_figures.py с небольшими
поправками под текущий текст. Здесь добавлены новые:

  * инфологическая модель (сущности и связи);
  * даталогическая модель (таблицы с ключами и типами);
  * варианты использования по ролям;
  * схемы алгоритмов покупки, продажи, авторизации, добавления пользователя
    и добавления выпуска ценных бумаг.

Отрисовка — в SVG тем же примитивным набором, что и раньше (Svg из
make_figures.py), затем SVG превращается в PNG конвейером svg2png.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diploma"))

from make_figures import Svg, BLACK, WHITE, GREY          # noqa: E402

GREY2 = "#eceff2"
BLUE_L = "#e8f1f8"
GREEN_L = "#e8f5ef"


# ---------------------------------------------------------------- инфологическая модель
def er_model(path):
    """ER-диаграмма (нотация Чена): 13 сущностей базы и типы связей.

    Прямоугольник — сущность, ромб — связь, 1 / N у концов — кардинальность.
    Раскладка сеткой 4 × 4: связи рисуются только между соседними узлами,
    поэтому линии не пересекают блоки.
    """
    s = Svg(1760, 1220)
    s.text(880, 44, "ER-диаграмма предметной области", size=18, bold=True)
    s.text(880, 72, "прямоугольник — сущность, ромб — связь, 1 / N — кардинальность",
           size=13, italic=True)

    EW, EH = 216, 58
    CX = [155, 566, 977, 1388]        # центры колонок
    CY = [200, 470, 740, 1010]        # центры рядов

    G = {}

    def ent(key, col, row, name, w=EW):
        cx, cy = CX[col], CY[row]
        s.rect(cx - w / 2, cy - EH / 2, w, EH, fill=WHITE, sw=1.4)
        s.text(cx, cy + 6, name, size=14, bold=True)
        G[key] = {"cx": cx, "cy": cy, "w": w, "h": EH, "col": col, "row": row}

    def dia(cx, cy, name, w=124, h=54):
        s.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
               fill=GREY2)
        s.text(cx, cy + 4, name, size=12)

    def hlink(a, b, word, left_card, right_card, dy=0):
        """Связь по горизонтали: сущность — ромб — сущность (a левее b)."""
        A, B = G[a], G[b]
        y = A["cy"] + dy
        x1, x2 = A["cx"] + A["w"] / 2, B["cx"] - B["w"] / 2
        mx = (x1 + x2) / 2
        s.line(x1, y, mx - 30, y)
        s.line(mx + 30, y, x2, y)
        dia(mx, y, word)
        s.label(x1 + 16, y - 16, left_card, size=12)
        s.label(x2 - 16, y - 16, right_card, size=12)

    def vlink(a, b, word, top_card, bottom_card):
        """Связь по вертикали: сущность — ромб — сущность (a выше b)."""
        A, B = G[a], G[b]
        x = A["cx"]
        y1, y2 = A["cy"] + A["h"] / 2, B["cy"] - B["h"] / 2
        my = (y1 + y2) / 2
        s.line(x, y1, x, my - 30)
        s.line(x, my + 30, x, y2)
        dia(x, my, word)
        s.label(x + 20, y1 + 24, top_card, size=12, anchor="start")
        s.label(x + 20, y2 - 10, bottom_card, size=12, anchor="start")

    # ---------------- сущности
    ent("Users", 0, 0, "Users")
    ent("Sessions", 1, 0, "Sessions")
    ent("Issuers", 2, 0, "Issuers")
    ent("AuditLog", 3, 0, "AuditLog")

    ent("Clients", 0, 1, "Clients")
    ent("DepositCertificates", 1, 1, "DepositCertificates", w=250)
    ent("Securities", 2, 1, "Securities")
    ent("Listings", 3, 1, "Listings")

    ent("DepoAccounts", 0, 2, "DepoAccounts", w=232)
    ent("Holdings", 1, 2, "Holdings")
    ent("PriceHistory", 2, 2, "PriceHistory")
    ent("Transactions", 3, 2, "Transactions")

    ent("InvestmentProjects", 1, 3, "InvestmentProjects", w=250)

    # ---------------- связи 1 : N внутри колонок и рядов
    hlink("Users", "Sessions", "авторизует", "1", "N")
    vlink("Users", "Clients", "владеет", "1", "N")
    hlink("Clients", "DepositCertificates", "оформляет", "1", "N")
    vlink("Clients", "DepoAccounts", "имеет", "1", "N")
    vlink("Issuers", "Securities", "выпускает", "1", "N")
    hlink("Securities", "Listings", "выставлено", "1", "N")
    hlink("Holdings", "PriceHistory", "", "", "") if False else None
    vlink("Securities", "PriceHistory", "имеет", "1", "N")
    vlink("Listings", "Transactions", "порождает", "1", "N")

    # счёт депо — позиция портфеля (1 : N)
    hlink("DepoAccounts", "Holdings", "состоит из", "1", "N")
    # позиция портфеля — выпуск бумаги (N : 1)
    hlink("Holdings", "PriceHistory", "", "", "") if False else None

    # Holdings → Securities: N : 1 (на одну бумагу приходится много позиций),
    # именно через Holdings разрешается M : N между счётом депо и выпуском
    A, B = G["Securities"], G["Holdings"]
    s.path(f"M {A['cx'] - 40} {A['cy'] + A['h'] / 2} L {A['cx'] - 40} {716} "
           f"L {B['cx'] + 84} {716} L {B['cx'] + 84} {B['cy'] - B['h'] / 2}")
    s.label(A["cx"] - 52, A["cy"] + A["h"] / 2 + 22, "1", size=12)
    s.label(B["cx"] + 96, B["cy"] - B["h"] / 2 - 8, "N", size=12, anchor="start")


    # ---------------- маршруты между рядами
    # DepoAccounts → Transactions: сделка проводится по счёту депо (1 : N)
    d, t = G["DepoAccounts"], G["Transactions"]
    y_low = 880
    s.path(f"M {d['cx'] - 70} {d['cy'] + d['h'] / 2} L {d['cx'] - 70} {y_low} "
           f"L {t['cx']} {y_low} L {t['cx']} {t['cy'] + t['h'] / 2}")
    s.label(d["cx"] - 70, d["cy"] + d["h"] / 2 + 24, "1", size=12)
    s.text(800, y_low - 14, "", size=12)
    s.label(t["cx"] + 16, y_low - 12, "N", size=12, anchor="start")
    s.text(800, y_low - 14, "сделка проводится по счёту депо (1 : N)",
           size=12, italic=True)

    # Securities → Transactions: бумага, по которой заключена сделка (1 : N)
    sec = G["Securities"]
    y_mid = 640
    s.path(f"M {sec['cx'] + 60} {sec['cy'] + sec['h'] / 2} L {sec['cx'] + 60} {y_mid} "
           f"L {t['cx'] - t['w'] / 2 - 34} {y_mid} "
           f"L {t['cx'] - t['w'] / 2 - 34} {t['cy']} L {t['cx'] - t['w'] / 2} {t['cy']}")
    s.label(sec["cx"] + 72, sec["cy"] + sec["h"] / 2 + 22, "1", size=12, anchor="start")
    s.label(t["cx"] - t["w"] / 2 - 46, t["cy"] - 14, "N", size=12, anchor="end")
    s.text(1150, y_mid - 14, "бумага в сделке (N : 1)", size=12, italic=True)

    # Users → AuditLog: журнал действий (1 : N)
    u, al = G["Users"], G["AuditLog"]
    s.path(f"M {u['cx']} {u['cy'] - u['h'] / 2} L {u['cx']} 112 L {al['cx']} 112 "
           f"L {al['cx']} {al['cy'] - al['h'] / 2}", dash="6,4")
    s.label(u["cx"] + 18, u["cy"] - u["h"] / 2 - 10, "1", size=12, anchor="start")
    s.label(al["cx"] + 18, al["cy"] - al["h"] / 2 - 10, "N", size=12, anchor="start")

    # ---------------- пояснения под диаграммой
    y0 = 1105
    s.text(880, y0,
           "Типы связей: 1 : N — «один ко многим» (все внешние ключи базы данных);",
           size=13)
    s.text(880, y0 + 26,
           "M : N — «многие ко многим» между счётом депо и выпуском бумаги, "
           "разрешена ассоциативной сущностью Holdings;", size=13)
    s.text(880, y0 + 52,
           "пунктир — запись создаётся системой (журнал действий, сеансы), "
           "а не вводится пользователем;", size=13)
    s.text(880, y0 + 78,
           "Issuers, InvestmentProjects и AuditLog не имеют внешних ключей и "
           "существуют самостоятельно.", size=13)
    open(path, "w", encoding="utf-8").write(s.svg())


# ---------------------------------------------------------------- даталогическая модель
def _dt_table(s, x, y, name, cols, w=330):
    """Таблица базы: шапка, строки «PK/FK имя — тип». Возвращает геометрию."""
    h = 34 + 21 * len(cols) + 8
    s.rect(x, y, w, h, fill=WHITE, sw=1.2)
    s.rect(x, y, w, 34, fill=GREY2, sw=1.2)
    s.text(x + w / 2, y + 23, name, size=15, bold=True)
    for i, (c, t, k) in enumerate(cols):
        yy = y + 34 + 17 + i * 21
        mark = {"PK": "PK ", "FK": "FK "}.get(k, "   ")
        s.text(x + 12, yy, mark + c, size=13, anchor="start", bold=(k == "PK"))
        s.text(x + w - 12, yy, t, size=12, anchor="end")
    return {"x": x, "y": y, "w": w, "h": h, "mid": y + h / 2}


def _elbow(s, pts, dashed=True):
    d = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    s.path(d, sw=1.0, dash="6,4" if dashed else None)


def _db_schema(path, title, left_title, right_title, logical):
    """Схема БД из двух колонок: клиентский/портфельный или рыночный контуры.

    logical=True  — логическая схема: только имена таблиц и реквизитов с
                    пометками PK/FK (типы данных не показываются);
    logical=False — физическая схема: те же реквизиты с типами данных SQL Server.
    """
    s = Svg(880, 1210)
    s.text(440, 40, title, size=16, bold=True)
    s.text(24, 74, left_title, size=14, bold=True, anchor="start")
    s.text(430, 74, right_title, size=14, bold=True, anchor="start")

    def tbl(x, y, name, cols):
        if logical:
            cols = [(c, "", k) for c, _t, k in cols]
        return _dt_table(s, x, y, name, cols)

    clients = tbl(24, 88, "Clients", [
        ("Id", "INT IDENTITY", "PK"), ("Name", "NVARCHAR(200)", ""),
        ("UNP", "CHAR(9)", ""), ("Address", "NVARCHAR(300)", ""),
        ("Contacts", "NVARCHAR(200)", ""), ("Kind", "NVARCHAR(10)", ""),
        ("Status", "NVARCHAR(30)", "")])
    depo = tbl(24, 320, "DepoAccounts", [
        ("Id", "INT IDENTITY", "PK"), ("ClientId", "INT", "FK"),
        ("Number", "NVARCHAR(30)", ""), ("Opened", "DATE", "")])
    users = tbl(24, 480, "Users", [
        ("Id", "INT IDENTITY", "PK"), ("CompanyId", "NVARCHAR(30)", ""),
        ("Login", "NVARCHAR(50)", ""), ("PasswordHash", "CHAR(64)", ""),
        ("Role", "NVARCHAR(20)", ""), ("ClientId", "INT", "FK"),
        ("IsActive", "BIT", "")])
    sess = tbl(24, 730, "Sessions", [
        ("Token", "NVARCHAR(64)", "PK"), ("UserId", "INT", "FK"),
        ("Login", "NVARCHAR(50)", ""), ("Role", "NVARCHAR(20)", ""),
        ("ClientId", "INT", ""), ("Client", "NVARCHAR(200)", ""),
        ("Lang", "NVARCHAR(5)", ""), ("CreatedAt", "DATETIME", ""),
        ("SeenAt", "DATETIME", "")])
    audit = tbl(24, 1000, "AuditLog", [
        ("Id", "INT IDENTITY", "PK"), ("At", "DATETIME", ""),
        ("UserLogin", "NVARCHAR(50)", ""), ("Action", "NVARCHAR(100)", ""),
        ("Details", "NVARCHAR(500)", "")])

    hold = tbl(430, 88, "Holdings", [
        ("Id", "INT IDENTITY", "PK"), ("DepoAccountId", "INT", "FK"),
        ("SecurityId", "INT", "FK"), ("Quantity", "INT", ""),
        ("TargetPct", "DECIMAL(5,2)", "")])
    cert = tbl(430, 300, "DepositCertificates", [
        ("Id", "INT IDENTITY", "PK"), ("ClientId", "INT", "FK"),
        ("Amount", "DECIMAL(18,2)", ""), ("Rate", "DECIMAL(5,2)", ""),
        ("DemandRate", "DECIMAL(5,2)", ""), ("StartDate", "DATE", ""),
        ("EndDate", "DATE", ""), ("Status", "NVARCHAR(20)", "")])
    tbl(430, 560, "InvestmentProjects", [
        ("Id", "INT IDENTITY", "PK"), ("Name", "NVARCHAR(200)", ""),
        ("Rate", "DECIMAL(6,2)", ""), ("CashFlows", "NVARCHAR(500)", "")])

    # клиент → счёт депо
    _elbow(s, [(120, clients["y"] + clients["h"]), (120, depo["y"])])
    # счёт депо → позиция портфеля
    _elbow(s, [(354, depo["mid"]), (392, depo["mid"]), (392, hold["mid"]),
               (430, hold["mid"])])
    # клиент → депозитный сертификат
    _elbow(s, [(354, clients["y"] + 70), (410, clients["y"] + 70),
               (410, cert["mid"]), (430, cert["mid"])])
    # учётная запись → сеанс
    _elbow(s, [(120, users["y"] + users["h"]), (120, sess["y"])])
    open(path, "w", encoding="utf-8").write(s.svg())


def class_model(path):
    """Диаграмма классов объектной модели (UML): сущности базы, сервисы, клиенты."""
    s = Svg(1580, 1200)
    s.text(790, 40, "Диаграмма классов объектной модели системы", size=17, bold=True)

    CW = 344
    COLS = [26, 424, 822, 1220]
    GAP = 54
    TOP = 64
    VGAP = 34

    def cls(col, name, attrs, ops, stereo=None):
        return {"col": col, "name": name, "attrs": attrs, "ops": ops,
                "stereo": stereo}

    def height(c):
        head = 44 if c["stereo"] else 34
        return head + 26 + 18 * len(c["attrs"]) + 14 + 18 * len(c["ops"]) + 12

    def draw(c, y):
        x = COLS[c["col"]]
        head = 44 if c["stereo"] else 34
        h = height(c)
        s.rect(x, y, CW, h, fill=WHITE, sw=1.3)
        s.rect(x, y, CW, head, fill=BLUE_L if c["stereo"] else GREY2, sw=1.3)
        if c["stereo"]:
            s.text(x + CW / 2, y + 16, c["stereo"], size=12, italic=True)
            s.text(x + CW / 2, y + 35, c["name"], size=15, bold=True)
        else:
            s.text(x + CW / 2, y + 23, c["name"], size=15, bold=True)
        div2 = y + head + 26 + 18 * len(c["attrs"]) + 10
        s.line(x, div2, x + CW, div2)
        yy = y + head + 22
        for a in c["attrs"]:
            s.text(x + 10, yy, a, size=12, anchor="start")
            yy += 18
        yy = div2 + 20
        for o in c["ops"]:
            s.text(x + 10, yy, o, size=12, anchor="start")
            yy += 18
        return {"x": x, "y": y, "w": CW, "h": h, "name": c["name"],
                "col": c["col"]}

    # ---------------- состав классов по колонкам
    clients = cls(0, "Clients", [
        "- Id: int", "- Name: string", "- UNP: string", "- Kind: string",
        "- Address: string", "- Contacts: string", "- Status: string",
        "- accounts: DepoAccounts[*]"], [
        "+ Add(dto): Clients", "+ Update(dto): void",
        "+ Accounts(): DepoAccounts[*]"])
    depo = cls(0, "DepoAccounts", [
        "- Id: int", "- ClientId: int", "- Number: string", "- Opened: date",
        "- holdings: Holdings[*]"], [
        "+ OfClient(id): DepoAccounts[*]", "+ Open(): DepoAccounts"])
    hold = cls(0, "Holdings", [
        "- Id: int", "- DepoAccountId: int", "- SecurityId: int", "- Quantity: int",
        "- TargetPct: decimal"], [
        "+ Reserved(): int", "+ Free(): int", "+ Recalc(price): Position"])
    desk = cls(0, "DesktopClient", [
        "- api: ApiClient", "- token: string"], [
        "+ Login(login, pwd): void", "+ Refresh(): void", "+ Buy(): void"],
        stereo="«client»")

    iss = cls(1, "Issuers", [
        "- Id: int", "- Name: string", "- securities: Securities[*]"], [
        "+ Add(name): Issuers", "+ Securities(): Securities[*]"])
    sec = cls(1, "Securities", [
        "- Id: int", "- Symbol: string", "- IssuerId: int", "- Kind: string",
        "- Segment: string", "- Nominal: money", "- Volume: int", "- Rate: decimal",
        "- ExpenseRatio: decimal", "- Status: string", "- Price: money"], [
        "+ Publish(): void", "+ SetPrice(p): void", "+ History(): PriceHistory[*]"])
    ph = cls(1, "PriceHistory", [
        "- Id: bigint", "- SecurityId: int", "- At: datetime", "- Price: money"], [
        "+ Points(period): Point[]", "+ LastPrice(): money"])
    svc = cls(1, "TradingService", [
        "- db: ConnectionPool", "- rules: IRules"], [
        "+ Buy(listingId, buyerId, qty): Deal",
        "+ Sell(clientId, secId, qty, price): Listings",
        "+ Portfolio(clientId): Position[]"], stereo="«service»")

    lst = cls(2, "Listings", [
        "- Id: int", "- SellerClientId: int", "- SecurityId: int", "- Quantity: int",
        "- Price: money", "- Status: string", "- CreatedAt: datetime"], [
        "+ Create(): Listings", "+ Withdraw(): void", "+ IsActive(): boolean"])
    tr = cls(2, "Transactions", [
        "- Id: int", "- DepoAccountId: int", "- SecurityId: int", "- Type: string",
        "- Quantity: int", "- Price: money", "- Commission: money",
        "- Date: datetime"], [
        "+ Report(from, to): ReportRow[]", "+ TopSecurities(n): SecurityRow[]"])
    proj = cls(2, "InvestmentProjects", [
        "- Id: int", "- Name: string", "- Rate: decimal", "- CashFlows: string"], [
        "+ NPV(): money", "+ IRR(): decimal", "+ PI(): decimal",
        "+ Payback(): decimal"])
    prt = cls(2, "ReportsService", [
        "- logic: Logic"], [
        "+ Period(from, to): Report", "+ Export(fmt): File"],
        stereo="«service»")

    ses = cls(3, "Sessions", [
        "- Token: string", "- UserId: int", "- Login: string", "- Role: string",
        "- ClientId: int", "- Client: string", "- Lang: string",
        "- SeenAt: datetime"], [
        "+ Create(user): Sessions", "+ Touch(): void", "+ Close(): void"])
    usr = cls(3, "Users", [
        "- Id: int", "- CompanyId: string", "- Login: string",
        "- PasswordHash: string", "- Role: string", "- ClientId: int",
        "- IsActive: bit"], [
        "+ Authenticate(login, pwd): Users", "+ Hash(pwd): string",
        "+ Block(): void"])
    aud = cls(3, "AuditLog", [
        "- Id: int", "- At: datetime", "- UserLogin: string", "- Action: string",
        "- Details: string"], [
        "+ Write(action, details): void", "+ Tail(n): AuditLog[]"])
    web = cls(3, "WebClient", [
        "- api: fetch()", "- state: ViewState"], [
        "+ Render(route): void", "+ Buy(): void", "+ SetLang(lang): void"],
        stereo="«client»")

    cols = [[clients, depo, hold, desk], [iss, sec, ph, svc],
            [lst, tr, proj, prt], [ses, usr, aud, web]]
    G = {}
    for col_list in cols:
        y = TOP
        for c in col_list:
            G[c["name"]] = draw(c, y)
            y += height(c) + VGAP

    def rgt(n):  c = G[n]; return (c["x"] + c["w"], c["y"] + c["h"] / 2)
    def lft(n):  c = G[n]; return (c["x"], c["y"] + c["h"] / 2)
    def bot(n):  c = G[n]; return (c["x"] + c["w"] / 2, c["y"] + c["h"])
    def top(n):  c = G[n]; return (c["x"] + c["w"] / 2, c["y"])

    def vlink(a, b, label="1..*", arrow=True):
        x1, y1 = bot(a); x2, y2 = top(b)
        s.line(x1, y1, x2, y2 - 12)
        if arrow:
            s.poly([(x2, y2), (x2 - 6, y2 - 12), (x2 + 6, y2 - 12)], fill=WHITE)
        if label:
            s.text(x1 + 12, (y1 + y2) / 2 + 4, label, size=11, anchor="start")

    def hlink(a, b, label="", kind="dep"):
        if G[a]["col"] < G[b]["col"]:
            x1, y1 = rgt(a); x2, y2 = lft(b)
            mx = x1 + GAP / 2
        else:                                   # связь справа налево
            x1, y1 = lft(a); x2, y2 = rgt(b)
            mx = x1 - GAP / 2
        s.path(f"M {x1} {y1} L {mx} {y1} L {mx} {y2} L {x2} {y2}",
               dash="5,4" if kind == "dep" else None)
        if label:
            s.text(mx, min(y1, y2) - 8, label, size=11)

    # ассоциации внутри колонок
    vlink("Clients", "DepoAccounts")
    vlink("DepoAccounts", "Holdings")
    vlink("Issuers", "Securities")
    vlink("Securities", "PriceHistory")
    vlink("Listings", "Transactions")
    vlink("Users", "AuditLog")

    # ассоциации между колонками
    hlink("Clients", "Issuers", "")
    hlink("Securities", "Listings", "1..*", "assoc")
    hlink("Transactions", "Sessions", "", "assoc")
    hlink("DepoAccounts", "Securities", "N:1", "assoc")
    hlink("Holdings", "PriceHistory", "N:1", "assoc")
    hlink("Transactions", "InvestmentProjects", "", "assoc")

    # зависимости: сервисы и клиенты
    s.path(f"M {top('TradingService')[0]} {top('TradingService')[1]} "
           f"L {top('TradingService')[0]} {bot('PriceHistory')[1] + 14} "
           f"L {bot('PriceHistory')[0]} {bot('PriceHistory')[1] + 14} "
           f"L {bot('PriceHistory')[0]} {bot('PriceHistory')[1]}", dash="5,4")
    s.path(f"M {top('ReportsService')[0]} {top('ReportsService')[1]} "
           f"L {top('ReportsService')[0]} {bot('InvestmentProjects')[1]}", dash="5,4")
    hlink("Holdings", "TradingService", "", "dep")
    hlink("DesktopClient", "TradingService", "", "dep")
    hlink("WebClient", "ReportsService", "", "dep")

    s.text(760, 1160, "Сплошная линия — ассоциация «один ко многим», пунктир — "
                      "зависимость (вызов метода); «service» — серверные "
                      "модули, «client» — клиентские приложения", size=12,
           italic=True)
    open(path, "w", encoding="utf-8").write(s.svg())


def _db_market(path, logical):
    """Рыночный контур и сделки: общий код для логической и физической схем."""
    s = Svg(880, 830)
    s.text(440, 40, ("Логическая схема базы данных" if logical else
                     "Физическая схема базы данных") + ": рыночный контур и сделки",
           size=16, bold=True)
    s.text(24, 74, "Рыночный контур", size=14, bold=True, anchor="start")
    s.text(430, 74, "Сделки и цены", size=14, bold=True, anchor="start")

    def tbl(x, y, name, cols):
        if logical:
            cols = [(c, "", k) for c, _t, k in cols]
        return _dt_table(s, x, y, name, cols)

    iss = tbl(24, 88, "Issuers", [
        ("Id", "INT IDENTITY", "PK"), ("Name", "NVARCHAR(200)", "")])
    sec = tbl(24, 220, "Securities", [
        ("Id", "INT IDENTITY", "PK"), ("Symbol", "NVARCHAR(20)", ""),
        ("Name", "NVARCHAR(200)", ""), ("IssuerId", "INT", "FK"),
        ("Kind", "NVARCHAR(50)", ""), ("Segment", "NVARCHAR(50)", ""),
        ("Nominal", "DECIMAL(18,2)", ""), ("Volume", "INT", ""),
        ("Rate", "DECIMAL(5,2)", ""), ("ExpenseRatio", "DECIMAL(5,2)", ""),
        ("Status", "NVARCHAR(30)", ""), ("Price", "DECIMAL(18,2)", ""),
        ("PrevPrice", "DECIMAL(18,2)", "")])
    lst = tbl(24, 620, "Listings", [
        ("Id", "INT IDENTITY", "PK"), ("SellerClientId", "INT", "FK"),
        ("SecurityId", "INT", "FK"), ("Quantity", "INT", ""),
        ("Price", "DECIMAL(18,2)", ""), ("Status", "NVARCHAR(20)", ""),
        ("CreatedAt", "DATETIME", "")])
    tx = tbl(430, 220, "Transactions", [
        ("Id", "INT IDENTITY", "PK"), ("DepoAccountId", "INT", "FK"),
        ("SecurityId", "INT", "FK"), ("Type", "NVARCHAR(10)", ""),
        ("Quantity", "INT", ""), ("Price", "DECIMAL(18,2)", ""),
        ("Commission", "DECIMAL(18,2)", ""), ("Status", "NVARCHAR(20)", ""),
        ("Date", "DATETIME", "")])
    ph = tbl(430, 540, "PriceHistory", [
        ("Id", "BIGINT IDENTITY", "PK"), ("SecurityId", "INT", "FK"),
        ("At", "DATETIME", ""), ("Price", "DECIMAL(18,2)", "")])

    _elbow(s, [(120, iss["y"] + iss["h"]), (120, sec["y"])])
    _elbow(s, [(120, sec["y"] + sec["h"]), (120, lst["y"])])
    _elbow(s, [(354, sec["y"] + 60), (392, sec["y"] + 60), (392, tx["y"] + 40),
               (430, tx["y"] + 40)])
    _elbow(s, [(354, sec["y"] + 250), (412, sec["y"] + 250), (412, ph["mid"]),
               (430, ph["mid"])])
    open(path, "w", encoding="utf-8").write(s.svg())


def datalogic_clients(path):
    """Физическая схема, часть 1: клиентский и портфельный контуры (с типами)."""
    _db_schema(path, "Физическая схема базы данных: клиентский "
                     "и портфельный контуры", "Клиентский контур",
               "Портфельный контур", logical=False)


def datalogic_market(path):
    """Физическая схема, часть 2: рыночный контур и сделки (с типами)."""
    _db_market(path, logical=False)


def logical_clients(path):
    """Логическая схема, часть 1: клиентский и портфельный контуры (без типов)."""
    _db_schema(path, "Логическая схема базы данных: клиентский "
                     "и портфельный контуры", "Клиентский контур",
               "Портфельный контур", logical=True)


def logical_market(path):
    """Логическая схема, часть 2: рыночный контур и сделки (без типов)."""
    _db_market(path, logical=True)


def context_diagram(path):
    """Контекстная диаграмма (IDEF0, уровень A-0): входы, выходы, управление, механизмы."""
    s = Svg(1500, 880)
    s.text(750, 40, "Контекстная диаграмма системы управления инвестициями "
                    "и ценными бумагами банка", size=16, bold=True)

    BX, BY, BW, BH = 500, 290, 520, 260
    s.rect(BX, BY, BW, BH, fill=WHITE, sw=1.6)
    s.lines(BX + BW / 2, BY + 85, ["Сетевая программная система",
                                   "управления инвестициями", "и ценными бумагами банка"],
            size=16, lh=26, bold=True)
    s.text(BX + BW - 20, BY + BH - 24, "A-0", size=14, anchor="end")

    # входы слева: подпись, затем стрелка до рамки
    inputs = [
        (350, ["Сведения о клиентах", "(УНП, реквизиты, счета депо)"]),
        (430, ["Выпуски ценных бумаг", "(эмитент, вид, номинал)"]),
        (510, ["Заявки клиентов", "на покупку и продажу"]),
    ]
    for y, lines in inputs:
        s.lines(70, y - 8, lines, size=13, anchor="start", lh=19)
        s.line(360, y, BX, y, arrow=True)

    # выходы справа
    outputs = [
        (350, ["Портфель клиента, доли", "и суммы к действию"]),
        (430, ["Исполненные сделки", "и выписка по счёту депо"]),
        (510, ["Отчёты о доходе банка", "и востребованных бумагах"]),
    ]
    for y, lines in outputs:
        s.line(BX + BW, y, 1140, y, arrow=True)
        s.lines(1155, y - 8, lines, size=13, anchor="start", lh=19)

    # управление сверху
    for x, lines in ((BX + 120, ["Правила банка,", "тарифы, комиссия 0,5 %"]),
                     (BX + 400, ["Требования к учёту", "ценных бумаг"])):
        s.line(x, 205, x, BY, arrow=True)
        s.lines(x, 168, lines, size=13, lh=19)
    s.text(750, 130, "Управление", size=13, bold=True)

    # механизмы снизу
    for x, lines in ((BX + 120, ["Сотрудник банка, клиент", "(настольное приложение,",
                                 "веб-браузер)"]),
                     (BX + 400, ["Сервер приложений Node.js", "и СУБД SQL Server"])):
        s.line(x, BY + BH, x, 640, arrow=True)
        s.lines(x, 665, lines, size=13, lh=19)
    s.text(750, 745, "Механизмы", size=13, bold=True)

    s.text(90, 130, "Входы", size=13, bold=True, anchor="start")
    s.text(1155, 130, "Выходы", size=13, bold=True, anchor="start")
    s.text(750, 820, "Слева — входы, справа — выходы, сверху — управление "
                     "(правила и ограничения), снизу — механизмы (исполнители)",
           size=13, italic=True)
    open(path, "w", encoding="utf-8").write(s.svg())


def work_scheme(path):
    """Схема работы системы: путь запроса от одного из клиентов до базы данных.

    Два клиента сверху (настольное приложение и браузер) показывают главное
    свойство системы — оба работают с одним сервером и одной базой.
    """
    s = Svg(1500, 760)
    s.text(750, 44, "Схема работы системы", size=17, bold=True)

    def box(x, y, w, h, title, lines):
        s.rect(x, y, w, h, fill=WHITE, sw=1.3)
        s.rect(x, y, w, 42, fill=GREY2, sw=1.3)
        s.text(x + w / 2, y + 29, title, size=15, bold=True)
        s.lines(x + w / 2, y + 74, lines, size=13, lh=20)
        return {"x": x, "y": y, "w": w, "h": h}

    box(60, 80, 320, 130, "Настольное приложение", ["Windows Forms, C#, .NET 8"])
    box(620, 80, 320, 130, "Веб-приложение", ["браузер, HTML и JavaScript"])
    box(340, 290, 620, 150, "Сервер приложений Node.js",
        ["проверка сеанса и прав по роли, бизнес-логика,",
         "REST API и раздача веб-приложения"])
    box(340, 480, 620, 150, "База данных SQL Server",
        ["13 таблиц, хранимые процедуры usp_BuyListing",
         "и usp_UpdatePrices, журналы Transactions и AuditLog"])

    # оба клиента обращаются к серверу; стрелки двусторонние (запрос и ответ)
    s.line(220, 210, 220, 250)
    s.line(220, 250, 470, 250)
    s.line(470, 250, 470, 290, arrow=True, start_arrow=True)
    s.line(780, 210, 780, 250)
    s.line(780, 250, 830, 250)
    s.line(830, 250, 830, 290, arrow=True, start_arrow=True)
    s.label(300, 240, "HTTP + JSON", size=12)
    s.label(880, 240, "HTTP + JSON", size=12)

    # сервер обращается к базе данных
    s.line(650, 440, 650, 480, arrow=True)
    s.label(668, 462, "T-SQL, порт 1433", size=12, anchor="start")

    s.text(750, 700, "Стрелки двусторонние: клиент отправляет запрос и получает ответ. "
                     "Изменение данных одним клиентом", size=13, italic=True)
    s.text(750, 726, "сразу видно второму клиенту — оба работают с одним сервером "
                     "и одной базой данных", size=13, italic=True)
    open(path, "w", encoding="utf-8").write(s.svg())


# ---------------------------------------------------------------- варианты использования по ролям
def use_case_roles(path):
    """Варианты использования по ролям: актёр слева, эллипсы справа от него."""
    s = Svg(1480, 740)
    s.text(740, 38, "Варианты использования системы по ролям пользователей",
           size=17, bold=True)

    def actor(x, y):
        s.ellipse(x, y, 15, 18)
        s.line(x, y + 18, x, y + 60)
        s.line(x - 26, y + 32, x + 26, y + 32)
        s.line(x, y + 60, x - 20, y + 92)
        s.line(x, y + 60, x + 20, y + 92)

    def uc(cx, cy, text_, w=300, h=56):
        s.ellipse(cx, cy, w / 2, h / 2, fill=GREEN_L)
        lines = text_.split("\n")
        s.lines(cx, cy - (len(lines) - 1) * 9 + 5, lines, size=13, lh=17)
        return (cx - w / 2, cy)

    panels = [
        ("Клиент", 20, [("Просмотреть свои активы", 1),
                        ("Купить бумаги по\nпредложению", 2),
                        ("Выставить предложение\nо продаже", 2),
                        ("Отозвать предложение", 1),
                        ("Просмотреть историю\nопераций", 2),
                        ("Зарегистрироваться\nв системе", 2),
                        ("Сменить язык\nинтерфейса", 2)]),
        ("Сотрудник", 507, [("Просмотреть реестр\nклиентов", 2),
                            ("Добавить клиента", 1),
                            ("Работать с портфелем\nлюбого клиента", 2),
                            ("Задать целевые доли", 1),
                            ("Просмотреть журнал\nсделок", 2),
                            ("Сформировать отчёт", 1)]),
        ("Администратор", 994, [("Добавить сотрудника", 1),
                                ("Заблокировать\nучётную запись", 2),
                                ("Просмотреть журнал\nдействий", 2),
                                ("Удалить клиента\nсо счетами", 2),
                                ("Все функции\nсотрудника", 2)]),
    ]
    for name, x, items in panels:
        bottom = 132 + (len(items) - 1) * 78 + 28 + 58
        s.rect(x, 62, 466, bottom - 62, fill="#fcfcfc", dash="7,5")
        s.text(x + 233, 90, name, size=15, bold=True)
        # актёр по центру высоты его вариантов
        top, step = 132, 78
        mid = top + (len(items) - 1) * step / 2 + 28
        actor(x + 54, mid)
        for i, (it, nlines) in enumerate(items):
            y = top + i * step
            lx, ly = uc(x + 300, y + 28, it, w=300, h=56)
            s.line(x + 80, mid + 22, lx - 4, ly, sw=1)
    open(path, "w", encoding="utf-8").write(s.svg())


# ---------------------------------------------------------------- схемы алгоритмов
class Flow:
    """Блок-схема: начало, действия, решения, отказы и связи между ними."""

    def __init__(self, w, h, title=""):
        self.s = Svg(w, h)
        self.s.rect(0, 0, w, h, fill=WHITE)
        if title:
            self.s.text(w / 2, 44, title, size=16, bold=True)

    def start(self, cx, cy, text_="Начало"):
        self.s.ellipse(cx, cy, self.s.text_w(text_, 13, True) / 2 + 26, 26, fill=GREY2)
        self.s.text(cx, cy + 5, text_, size=13, bold=True)
        return cy + 26

    def end(self, cx, cy, text_="Конец"):
        lines = text_.split("\n")
        rx = max(self.s.text_w(t, 13, True) for t in lines) / 2 + 22
        ry = 24 if len(lines) == 1 else 32
        self.s.ellipse(cx, cy, rx, ry, fill=GREY2)
        self.s.lines(cx, cy - (len(lines) - 1) * 8 + 4, lines, size=13, bold=True, lh=16)
        return cy - ry

    def action(self, cx, cy, text_, w=330, h=64):
        self.s.rect(cx - w / 2, cy - h / 2, w, h, fill=WHITE, rx=4)
        lines = text_.split("\n")
        self.s.lines(cx, cy - (len(lines) - 1) * 8 + 5, lines, size=12.5, lh=17)
        return {"top": cy - h / 2, "bottom": cy + h / 2, "cy": cy,
                "left": cx - w / 2, "right": cx + w / 2}

    def decision(self, cx, cy, text_, w=300, h=104):
        self.s.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
                    fill="#fffdf5")
        lines = text_.split("\n")
        self.s.lines(cx, cy - (len(lines) - 1) * 8 + 4, lines, size=12, lh=16)
        return {"top": cy - h / 2, "bottom": cy + h / 2, "cy": cy,
                "left": cx - w / 2, "right": cx + w / 2}

    def down(self, x, y1, y2, label="", lx=None, ly=None):
        self.s.line(x, y1, x, y2, arrow=True)
        if label:
            self.s.label(lx if lx is not None else x + 24,
                         ly if ly is not None else (y1 + y2) / 2, label, size=11.5)

    def side(self, x1, y1, x2, y2, label="", lx=None, ly=None):
        self.s.line(x1, y1, x2, y2, arrow=True)
        if label:
            self.s.label(lx if lx is not None else (x1 + x2) / 2,
                         ly if ly is not None else (y1 + y2) / 2, label, size=11.5)

    def save(self, path):
        open(path, "w", encoding="utf-8").write(self.s.svg())


def algorithm_buy(path):
    """Покупка бумаги по предложению: три проверки, транзакция, две записи истории."""
    f = Flow(1180, 1400, "Схема алгоритма покупки ценной бумаги по предложению")
    X = 430
    f.down(X, f.start(X, 96), 148)
    a1 = f.action(X, 180, "Выбрать предложение продавца\nи указать количество")
    f.down(X, a1["bottom"], 240)
    d1 = f.decision(X, 300, "Предложение активно\nи найдено?")
    f.down(X, d1["bottom"], 388, "да", X + 26, 352)
    d2 = f.decision(X, 452, "Покупатель не является\nпродавцом?")
    f.down(X, d2["bottom"], 540, "да", X + 26, 504)
    d3 = f.decision(X, 604, "1 ≤ количество ≤\nдоступного остатка?")
    f.down(X, d3["bottom"], 692, "да", X + 26, 656)
    a2 = f.action(X, 724, "Начать транзакцию:\nBEGIN TRAN, SET XACT_ABORT ON", w=400, h=64)
    f.down(X, a2["bottom"], 786)
    a3 = f.action(X, 820, "Заблокировать строку предложения\nUPDLOCK, HOLDLOCK", w=420, h=64)
    f.down(X, a3["bottom"], 882)
    a4 = f.action(X, 916, "Списать бумаги у продавца\nи зачислить покупателю", w=420, h=64)
    f.down(X, a4["bottom"], 978)
    a5 = f.action(X, 1012, "Уменьшить остаток предложения\nи записать две сделки (комиссия 0,5 %)",
                  w=470, h=66)
    f.down(X, a5["bottom"], 1076)
    a6 = f.action(X, 1110, "COMMIT — зафиксировать изменения", w=380, h=56)
    f.down(X, a6["bottom"], 1170)
    a7 = f.action(X, 1202, "Записать действие в журнал AuditLog", w=400, h=56)
    f.down(X, a7["bottom"], 1258)
    f.end(X, 1292, "Сделка исполнена")

    EX = 940
    err = f.action(EX, 700, "ROLLBACK\nи сообщение об ошибке", w=240, h=80)
    f.side(d1["right"], d1["cy"], EX - 120, err["top"] + 14, "нет", d1["right"] + 44, d1["cy"] - 12)
    f.side(d2["right"], d2["cy"], EX - 120, err["cy"], "нет", d2["right"] + 44, d2["cy"] - 12)
    f.side(d3["right"], d3["cy"], EX - 120, err["bottom"] - 14, "нет", d3["right"] + 44,
           d3["cy"] - 12)
    f.down(EX, err["bottom"], 1236)
    f.end(EX, 1272, "Отказ,\nданные не изменены")
    f.save(path)


def algorithm_sell(path):
    """Выставление предложения о продаже."""
    f = Flow(1120, 900, "Схема алгоритма выставления предложения о продаже")
    X = 400
    f.down(X, f.start(X, 96), 148)
    a1 = f.action(X, 180, "Выбрать бумагу, количество\nи цену за единицу")
    f.down(X, a1["bottom"], 240)
    d1 = f.decision(X, 296, "Свободный остаток\nне меньше количества?")
    f.down(X, d1["bottom"], 388, "да", X + 26, 352)
    d2 = f.decision(X, 448, "Цена в пределах\n30–300 % рыночной?")
    f.down(X, d2["bottom"], 536, "да", X + 26, 500)
    a2 = f.action(X, 572, "Создать запись в Listings\nсо статусом «Активно»", w=400, h=64)
    f.down(X, a2["bottom"], 634)
    a3 = f.action(X, 670, "Записать действие в журнал", w=360, h=56)
    f.down(X, a3["bottom"], 730)
    f.end(X, 764, "Предложение\nопубликовано")

    EX = 880
    err = f.action(EX, 372, "Сообщение: проверьте\nколичество или цену", w=270, h=76)
    f.side(d1["right"], d1["cy"], EX - 135, err["top"] + 14, "нет", d1["right"] + 44, d1["cy"] - 12)
    f.side(d2["right"], d2["cy"], EX - 135, err["bottom"] - 14, "нет", d2["right"] + 44,
           d2["cy"] - 12)
    f.down(EX, err["bottom"], 470)
    f.end(EX, 504, "Предложение\nне создано")
    f.s.text(400, 836, "Выставленные бумаги остаются на счёте депо, но резервируются: "
                       "повторно предложить их нельзя", size=12, italic=True)
    f.save(path)


def algorithm_auth(path):
    """Авторизация: режим входа, поиск пользователя, сверка хеша, сеанс."""
    f = Flow(1180, 1000, "Схема алгоритма авторизации пользователя")
    X = 440
    f.down(X, f.start(X, 88), 136)
    a1 = f.action(X, 168, "Ввести идентификатор\nи пароль", w=290, h=58)
    f.down(X, a1["bottom"], 224)
    d1 = f.decision(X, 288, "Тип входа:\nпредприятие или\nпользователь?", w=300, h=124)
    left, right = X - 250, X + 250
    a2 = f.action(left, 430, "Искать по CompanyId\nи Login клиента", w=250, h=62)
    a3 = f.action(right, 430, "Искать по Login\nсреди ASB и PERSONAL", w=260, h=62)
    f.side(d1["left"], d1["cy"], left, a2["top"], "предприятие", d1["left"] - 58, d1["cy"] - 12)
    f.side(d1["right"], d1["cy"], right, a3["top"], "пользователь",
           d1["right"] + 66, d1["cy"] - 12)
    d2 = f.decision(X, 540, "Пользователь найден\nи активен?", w=300, h=96)
    f.side(left, a2["bottom"], d2["left"] + 34, d2["top"] + 10)
    f.side(right, a3["bottom"], d2["right"] - 34, d2["top"] + 10)
    f.down(X, d2["bottom"], 630, "да", X + 26, 596)
    d3 = f.decision(X, 690, "Хеш SHA-256 пароля\nсовпадает с базой?", w=320, h=104)
    f.down(X, d3["bottom"], 780, "да", X + 26, 744)
    a4 = f.action(X, 812, "Создать сеанс: токен из 48 символов,\nзапись в Sessions", w=440, h=64)
    f.down(X, a4["bottom"], 874)
    a5 = f.action(X, 906, "Вернуть клиенту сведения о роли и клиенте", w=440, h=56)
    f.down(X, a5["bottom"], 950)
    f.end(X, 972, "Вход выполнен")

    EX = 960
    err = f.action(EX, 660, "Отказ во входе\nи запись попытки\nв журнал", w=240, h=88)
    f.side(d2["right"], d2["cy"], EX - 120, err["top"] + 16, "нет", d2["right"] + 44,
           d2["cy"] - 12)
    f.side(d3["right"], d3["cy"], EX - 120, err["cy"], "нет", d3["right"] + 44, d3["cy"] - 12)
    f.down(EX, err["bottom"], 830)
    f.end(EX, 862, "Доступа нет")
    f.save(path)


def algorithm_add_user(path):
    """Добавление сотрудника администратором."""
    f = Flow(1120, 900, "Схема алгоритма добавления нового пользователя")
    X = 300
    f.down(X, f.start(X, 88), 136)
    a1 = f.action(X, 168, "Открыть раздел\n«Администрирование»", w=290, h=58)
    f.down(X, a1["bottom"], 226)
    d1 = f.decision(X, 292, "Роль —\nадминистратор?", w=240, h=100)
    f.down(X, d1["bottom"], 380, "да", X + 26, 344)
    a2 = f.action(X, 420, "Показать кнопки добавления\nи удаления записей", w=340, h=60)
    f.down(X, a2["bottom"], 480)
    b = f.action(X, 516, "Ввести логин, пароль\nи роль", w=290, h=58)
    f.down(X, b["bottom"], 572)
    d2 = f.decision(X, 640, "Логин ≥ 3 символов,\nпароль ≥ 6 символов?", w=320, h=108)
    f.down(X, d2["bottom"], 726, "да", X + 26, 690)
    d3 = f.decision(X, 782, "Такой логин\nуже есть?", w=240, h=92)
    f.down(X, d3["bottom"], 862, "нет", X + 26, 828)
    a4 = f.action(700, 862, "Сохранить хеш пароля\nи запись в Users", w=320, h=58)
    a5 = f.action(700, 936, "Записать действие в журнал", w=300, h=54)
    f.side(X, 862, 700 - 160, a4["top"] + 4)
    f.down(700, a4["bottom"], 908)
    f.down(700, a5["bottom"], 986)
    f.end(700, 1018, "Пользователь создан")

    # отказы
    lx = 560
    err = f.action(lx, 292, "Раздел недоступен,\nответ 403", w=230, h=64)
    f.side(d1["left"], d1["cy"], lx - 115, err["top"] + 30, "нет", d1["left"] - 56, d1["cy"] - 12)
    err2 = f.action(990, 640, "Сообщение\nоб ошибке ввода", w=210, h=64)
    f.side(d2["right"], d2["cy"], 990 - 105, err2["cy"], "нет", d2["right"] + 40, d2["cy"] - 12)
    f.side(d3["right"], d3["cy"], 990 - 105, err2["cy"] + 18, "да", d3["right"] + 40,
           d3["cy"] - 12)
    f.down(990, err2["bottom"], 730)
    f.end(990, 762, "Запись\nне создана")
    f.save(path)


def algorithm_add_security(path):
    """Добавление выпуска ценных бумаг."""
    f = Flow(1100, 860, "Схема алгоритма добавления выпуска ценных бумаг")
    X = 400
    f.down(X, f.start(X, 88), 136)
    a1 = f.action(X, 168, "Открыть реестр выпусков", w=300, h=54)
    f.down(X, a1["bottom"], 224)
    a2 = f.action(X, 258, "Выбрать эмитента из\nсправочника Issuers", w=340, h=58)
    f.down(X, a2["bottom"], 316)
    a3 = f.action(X, 352, "Указать тикер, вид, сегмент,\nноминал, объём и ставку", w=410, h=62)
    f.down(X, a3["bottom"], 414)
    d1 = f.decision(X, 468, "Тикер уникален?", w=280, h=88)
    f.down(X, d1["bottom"], 544, "да", X + 26, 508)
    d2 = f.decision(X, 600, "Номинал и объём\nбольше нуля?", w=300, h=96)
    f.down(X, d2["bottom"], 686, "да", X + 26, 650)
    a4 = f.action(X, 722, "Сохранить выпуск\nсо статусом «Зарегистрирован»", w=420, h=62)
    f.down(X, a4["bottom"], 784)
    f.end(X, 818, "Выпуск создан")

    EX = 900
    err = f.action(EX, 534, "Сообщение о повторном\nтикере или неверных\nданных", w=250, h=88)
    f.side(d1["right"], d1["cy"], EX - 125, err["top"] + 16, "нет", d1["right"] + 44,
           d1["cy"] - 12)
    f.side(d2["right"], d2["cy"], EX - 125, err["bottom"] - 16, "нет", d2["right"] + 44,
           d2["cy"] - 12)
    f.down(EX, err["bottom"], 626)
    f.end(EX, 658, "Выпуск\nне создан")
    f.s.text(400, 700, "Размещение выпуска меняет статус на «Размещён» "
                       "и разрешает сделки с бумагой", size=12, italic=True)
    f.save(path)


def write_scaled(svg_text, path, k):
    """Сохраняет SVG, уменьшив физический размер (viewBox сохраняет геометрию).

    Диаграммы нарисованы в координатах 1500+ px. Если вставлять их в Word
    как есть, шрифт 14 px при ширине 16,5 см превращается в 4 пт и не читается.
    Уменьшая width/height при том же viewBox, мы получаем ту же картинку,
    но с крупным текстом после вставки в документ.
    """
    import re as _re
    m = _re.search(r'width="(\d+)" height="(\d+)" viewBox="0 0 (\d+) (\d+)"', svg_text)
    if not m:
        open(path, "w", encoding="utf-8").write(svg_text)
        return
    w, h = int(m.group(3)), int(m.group(4))
    head = f'width="{w * k:.0f}" height="{h * k:.0f}" viewBox="0 0 {w} {h}"'
    svg_text = svg_text[:m.start()] + head + svg_text[m.end():]
    open(path, "w", encoding="utf-8").write(svg_text)


FIGURES = {
    "fig_er": er_model,
    "fig_datalogic_clients": datalogic_clients,
    "fig_datalogic_market": datalogic_market,
    "fig_logical_clients": logical_clients,
    "fig_logical_market": logical_market,
    "fig_context": context_diagram,
    "fig_classes": class_model,
    "fig_uc_roles": use_case_roles,
    "fig_work": work_scheme,
    "fig_alg_buy": algorithm_buy,
    "fig_alg_sell": algorithm_sell,
    "fig_alg_auth": algorithm_auth,
    "fig_alg_adduser": algorithm_add_user,
    "fig_alg_addsec": algorithm_add_security,
}


def main():
    out = os.path.join(HERE, "shots")
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[1:] or FIGURES):
        p = os.path.join(out, name + ".svg")
        FIGURES[name](p)
        # масштаб: чем меньше k, тем крупнее будет текст после вставки в Word
        k = {"fig_er": 0.42, "fig_datalogic_clients": 0.40,
             "fig_datalogic_market": 0.40, "fig_uc_roles": 0.42}.get(
            name, 0.40 if name.startswith("fig_alg") else 0.46)
        write_scaled(open(p, encoding="utf-8").read(), p, k)
        print("  ✔", name + ".svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
