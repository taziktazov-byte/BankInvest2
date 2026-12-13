#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Презентация к защите курсовой работы BankInvest.

Запуск из каталога docs/pz:

    /tmp/venv2/bin/python build_pptx.py

Результат — «Презентация - Антипов.pptx» в корне репозитория.
16:9, 20 слайдов по структуре: титульник, объект/предмет/цель, термины,
область применения и роли, сравнительный анализ, блок-схемы, тестирование
со скриншотами.
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "Презентация - Антипов.pptx")
SHOTS = os.path.join(HERE, "shots")
FRAMED = os.path.join(SHOTS, "framed")

# ------------------------------------------------------------------ палитра
DARK = RGBColor(0x28, 0x37, 0x47)
DARK2 = RGBColor(0x33, 0x47, 0x5C)
GREEN = RGBColor(0x38, 0xBD, 0x96)
GREEN_D = RGBColor(0x2A, 0xA2, 0x81)
GREY = RGBColor(0x6B, 0x7A, 0x89)
LIGHT = RGBColor(0xF0, 0xF4, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD8, 0xE1, 0xE9)
RED = RGBColor(0xCD, 0x3C, 0x37)
TEXT = RGBColor(0x1F, 0x2A, 0x37)

FONT = "Arial"

W, H = Inches(13.333), Inches(7.5)          # 16:9
MARGIN = Inches(0.62)


# ------------------------------------------------------------------ помощники
def _tf(shape, text, size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
        space_after=0, line=1.15, italic=False):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line
    run = p.add_run()
    run.text = text
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    return shape


def text(slide, x, y, w, h, s, **kw):
    box = slide.shapes.add_textbox(x, y, w, h)
    _tf(box, s, **kw)
    return box


def bullets(slide, x, y, w, h, items, size=17, color=TEXT, gap=9, bullet="—",
            line=1.2):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.line_spacing = line
        if isinstance(it, tuple):                 # (жирный заголовок, текст)
            head, body = it
            r = p.add_run()
            r.text = f"{head} "
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = DARK
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"{bullet} {it}" if bullet else it
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return box


def rect(slide, x, y, w, h, fill=None, line_color=None, lw=1.0,
         shape=MSO_SHAPE.RECTANGLE, radius=None):
    sh = slide.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line_color is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.12)
    tf.margin_top = tf.margin_bottom = Inches(0.06)
    return sh


def shape_text(sh, s, size=16, bold=False, color=TEXT, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.12)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = s
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return sh


def picture(slide, path, x, y, w=None, h=None):
    """Вставляет картинку, вписывая её в рамку с сохранением пропорций."""
    iw, ih = Image.open(path).size
    if w and h:
        k = min(w / iw, h / ih)
        pw, ph = int(iw * k), int(ih * k)
    elif w:
        pw, ph = w, int(ih * w / iw)
    else:
        ph, pw = h, int(iw * h / ih)
    return slide.shapes.add_picture(path, int(x + (w - pw) / 2) if w else x,
                                    int(y + (h - ph) / 2) if h else y, pw, ph)


# ------------------------------------------------------------------ каркас
def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def section_slide(prs, kicker, title, number=None):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=WHITE)
    rect(s, 0, 0, Inches(0.34), H, fill=GREEN)
    text(s, MARGIN, Inches(0.55), Inches(10.5), Inches(0.4), kicker, size=14,
         bold=True, color=GREEN_D)
    text(s, MARGIN, Inches(0.92), Inches(11.6), Inches(1.0), title, size=34,
         bold=True, color=DARK)
    rect(s, MARGIN, Inches(1.92), Inches(1.5), Inches(0.05), fill=GREEN)
    if number is not None:
        text(s, W - Inches(1.1), H - Inches(0.68), Inches(0.6), Inches(0.35),
             str(number), size=12, color=GREY, align=PP_ALIGN.RIGHT)
    return s


def content_slide(prs, kicker, title, number):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=WHITE)
    rect(s, 0, 0, W, Inches(0.16), fill=DARK)
    rect(s, 0, 0, Inches(2.6), Inches(0.16), fill=GREEN)
    text(s, MARGIN, Inches(0.46), Inches(11.0), Inches(0.3), kicker, size=12,
         bold=True, color=GREEN_D)
    size = 27 if len(title or "") <= 50 else 24
    text(s, MARGIN, Inches(0.74), Inches(11.9), Inches(0.8), title or "", size=size,
         bold=True, color=DARK)
    text(s, W - Inches(1.1), H - Inches(0.55), Inches(0.6), Inches(0.3), str(number),
         size=11, color=GREY, align=PP_ALIGN.RIGHT)
    text(s, MARGIN, H - Inches(0.55), Inches(7.0), Inches(0.3),
         "Сетевая программная система управления инвестициями и ценными бумагами банка",
         size=10, color=GREY)
    return s


# ------------------------------------------------------------------ слайды
def s01_title(prs):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=DARK)
    rect(s, 0, 0, Inches(0.42), H, fill=GREEN)
    # декоративные полосы
    rect(s, W - Inches(3.2), 0, Inches(0.06), H, fill=DARK2)
    rect(s, W - Inches(2.4), 0, Inches(0.03), H, fill=DARK2)

    text(s, MARGIN, Inches(0.72), Inches(9.6), Inches(0.9),
         "МИНИСТЕРСТВО ОБРАЗОВАНИЯ РЕСПУБЛИКИ БЕЛАРУСЬ", size=11.5, color=RGBColor(0xB9, 0xC6, 0xD3))
    text(s, MARGIN, Inches(1.02), Inches(9.6), Inches(0.9),
         "Учреждение образования «Полесский государственный университет»",
         size=13, bold=True, color=WHITE)

    text(s, MARGIN, Inches(1.85), Inches(8.8), Inches(0.4),
         "КУРСОВАЯ РАБОТА", size=13, bold=True, color=GREEN)
    text(s, MARGIN, Inches(2.32), Inches(9.6), Inches(1.6),
         "Сетевая программная система управления\nинвестициями и ценными бумагами банка",
         size=27, bold=True, color=WHITE, line=1.14)
    rect(s, MARGIN, Inches(4.28), Inches(1.6), Inches(0.05), fill=GREEN)

    text(s, MARGIN, Inches(4.66), Inches(7.2), Inches(0.5),
         "по дисциплине «Средства и технологии анализа и разработки "
         "информационных систем»", size=12, color=RGBColor(0xB9, 0xC6, 0xD3),
         line=1.2)

    # исполнитель / руководитель
    text(s, MARGIN, Inches(5.42), Inches(5.6), Inches(0.3), "СТУДЕНТ", size=10.5,
         bold=True, color=GREEN)
    text(s, MARGIN, Inches(5.7), Inches(6.2), Inches(0.4),
         "Антипов Станислав Витальевич", size=17, bold=True, color=WHITE)
    text(s, MARGIN, Inches(6.06), Inches(6.2), Inches(0.4),
         "группа 24ИТ-3", size=13, color=RGBColor(0xB9, 0xC6, 0xD3))

    text(s, Inches(7.4), Inches(5.42), Inches(5.2), Inches(0.3), "РУКОВОДИТЕЛЬ",
         size=10.5, bold=True, color=GREEN)
    text(s, Inches(7.4), Inches(5.7), Inches(5.2), Inches(0.4),
         "Кисель Татьяна Васильевна", size=17, bold=True, color=WHITE)

    text(s, MARGIN, H - Inches(0.75), Inches(6.0), Inches(0.3), "Пинск, 2026",
         size=12, color=RGBColor(0xB9, 0xC6, 0xD3))


def s02_goal(prs, n):
    s = content_slide(prs, "ВВЕДЕНИЕ В РАБОТУ", "Объект, предмет и цель исследования", n)
    cards = [
        ("ОБЪЕКТ", "Деятельность банка по обслуживанию инвесторов на внебиржевом "
                   "рынке ценных бумаг"),
        ("ПРЕДМЕТ", "Программные средства автоматизации учёта выпусков ценных бумаг, "
                    "счетов депо, сделок и инвестиционных проектов банка"),
        ("ЦЕЛЬ", "Разработка сетевой системы управления инвестициями, доступной "
                 "одновременно с рабочей станции сотрудника и из веб-браузера"),
    ]
    y = Inches(2.25)
    hh = Inches(1.32)
    gap = Inches(0.22)
    for i, (head, body) in enumerate(cards):
        yy = y + i * (hh + gap)
        rect(s, MARGIN, yy, Inches(0.09), hh, fill=GREEN)
        rect(s, MARGIN + Inches(0.09), yy, W - 2 * MARGIN - Inches(0.09), hh,
             fill=LIGHT)
        text(s, MARGIN + Inches(0.35), yy + Inches(0.2), Inches(1.7), Inches(0.35),
             head, size=12.5, bold=True, color=GREEN_D)
        text(s, MARGIN + Inches(2.05), yy + Inches(0.16), W - 2 * MARGIN - Inches(2.4),
             hh - Inches(0.3), body, size=16, color=TEXT, line=1.2)


def s03_terms(prs, n):
    s = content_slide(prs, "ГЛАВА 1 · АНАЛИЗ ПРЕДМЕТНОЙ ОБЛАСТИ",
                      "Основные термины предметной области", n)
    terms = [
        ("Ценная бумага", "документ, удостоверяющий имущественные права: облигация, "
                          "акция, депозитный сертификат"),
        ("Выпуск", "партия бумаг одного эмитента с одинаковыми условиями "
                   "(тикер, номинал, ставка, объём)"),
        ("Эмитент", "организация, выпустившая бумаги: министерство, банк, "
                    "предприятие"),
        ("Счёт депо", "счёт учёта прав клиента на ценные бумаги — аналог "
                      "расчётного счёта"),
        ("Портфель", "набор позиций клиента: сколько бумаг каждого выпуска "
                     "числится на счёте"),
        ("Предложение", "заявка клиента продать бумаги по указанной цене; "
                        "исполняется частично или полностью"),
        ("Сделка", "исполненная операция купли-продажи с комиссией банка"),
        ("Номинал и купон", "номинальная стоимость бумаги и процент дохода "
                            "по облигации"),
        ("Дисконтирование", "приведение будущих денежных потоков проекта "
                            "к текущей стоимости (NPV, IRR, PI)"),
    ]
    col_w = (W - 2 * MARGIN - Inches(0.55)) / 2
    rows = (len(terms) + 1) // 2
    for i, (head, body) in enumerate(terms):
        col, row = i // rows, i % rows
        x = MARGIN + col * (col_w + Inches(0.55))
        yy = Inches(2.28) + row * Inches(0.86)
        rect(s, x, yy + Inches(0.06), Inches(0.06), Inches(0.62), fill=GREEN)
        text(s, x + Inches(0.2), yy, col_w, Inches(0.26), head, size=13,
             bold=True, color=DARK)
        text(s, x + Inches(0.2), yy + Inches(0.28), col_w, Inches(0.52), body,
             size=11, color=GREY, line=1.15)


def s04_scope(prs, n):
    s = content_slide(prs, "ОБЛАСТЬ ПРИМЕНЕНИЯ", "Область применения, роли и функции", n)

    text(s, MARGIN, Inches(2.0), Inches(4.0), Inches(0.3), "ОБЛАСТЬ ПРИМЕНЕНИЯ",
         size=12, bold=True, color=GREEN_D)
    bullets(s, MARGIN, Inches(2.38), Inches(3.9), Inches(2.4), [
        "отдел ценных бумаг банка",
        "обслуживание юридических и физических лиц",
        "внебиржевой рынок: облигации, акции, депозитные сертификаты",
        "оценка инвестиционных проектов банка",
    ], size=13)

    text(s, Inches(5.0), Inches(2.0), Inches(3.4), Inches(0.3), "РОЛИ",
         size=12, bold=True, color=GREEN_D)
    roles = [("Клиент", "свой портфель и заявки"), ("Сотрудник", "клиенты и сделки"),
             ("Администратор", "учётные записи"), ("Руководитель", "отчёты")]
    for i, (r, sub) in enumerate(roles):
        yy = Inches(2.4) + i * Inches(0.66)
        rect(s, Inches(5.0), yy, Inches(3.3), Inches(0.55), fill=LIGHT)
        text(s, Inches(5.16), yy + Inches(0.08), Inches(3.0), Inches(0.24), r,
             size=12, bold=True, color=DARK)
        text(s, Inches(5.16), yy + Inches(0.3), Inches(3.0), Inches(0.22), sub,
             size=10.5, color=GREY)

    text(s, Inches(8.9), Inches(2.0), Inches(3.8), Inches(0.3), "ФУНКЦИИ",
         size=12, bold=True, color=GREEN_D)
    bullets(s, Inches(8.9), Inches(2.38), Inches(3.8), Inches(4.0), [
        "вход по УНП или логину, роли и права",
        "реестр клиентов и счетов депо",
        "портфель: стоимость, доли, отклонения",
        "покупка и продажа по предложениям",
        "журнал сделок и отчёты",
        "NPV, IRR, PI инвестиционных проектов",
        "администрирование и журнал действий",
    ], size=12.5, gap=7)

    rect(s, MARGIN, Inches(5.35), W - 2 * MARGIN, Inches(1.15), fill=DARK)
    text(s, MARGIN + Inches(0.3), Inches(5.55), W - 2 * MARGIN - Inches(0.6),
         Inches(0.8), "Два клиента — настольное приложение на C# (Windows Forms) и "
         "веб-приложение в браузере — работают с одним сервером Node.js и одной "
         "базой данных SQL Server, поэтому данные у всех пользователей совпадают.",
         size=13, color=WHITE, line=1.2)


def s05_compare(prs, n):
    s = content_slide(prs, "ГЛАВА 1 · СРАВНИТЕЛЬНЫЙ АНАЛИЗ",
                      "Сравнение вариантов реализации", n)
    rows = [
        ("Критерий", "Готовые АБС\n(ЦФТ-Банк, 1С)", "Онлайн-брокер\n(А-Клиент)",
         "Электронные\nтаблицы", "Наша система"),
        ("Учёт счетов депо", "есть", "нет", "вручную", "есть"),
        ("Сделки по предложениям\nклиентов", "частично", "нет", "нет", "есть"),
        ("Целевые доли портфеля", "нет", "нет", "формулы", "есть"),
        ("Оценка проектов\n(NPV, IRR, PI)", "нет", "нет", "формулы", "есть"),
        ("Два клиента\n(окно + браузер)", "частично", "только браузер", "нет", "есть"),
        ("Транзакции и блокировки", "есть", "—", "нет", "есть"),
        ("Стоимость внедрения", "высокая", "подписка", "низкая", "низкая"),
        ("Данные внутри банка", "да", "нет", "да", "да"),
    ]
    cols = [3.1, 2.35, 2.2, 1.95, 2.4]
    x0, y0 = MARGIN, Inches(2.15)
    rh = Inches(0.44)
    x = x0
    total_w = sum(cols)
    # шапка
    for j, (c, cw) in enumerate(zip(cols, cols)):
        sh = rect(s, int(x), y0, Inches(cw), rh, fill=DARK if j < 4 else GREEN)
        shape_text(sh, rows[0][j], size=10.5 if j else 11, bold=True,
                   color=WHITE, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
        x += Inches(cw)
    # тело
    for i, row in enumerate(rows[1:], 1):
        yy = y0 + rh * i
        x = x0
        for j, (val, cw) in enumerate(zip(row, cols)):
            fill = LIGHT if i % 2 else WHITE
            if j == 4:
                fill = RGBColor(0xE6, 0xF7, 0xF1)
            sh = rect(s, int(x), yy, Inches(cw), rh, fill=fill, line_color=LINE, lw=0.5)
            shape_text(sh, val, size=9.5 if j else 10,
                       bold=(j == 0 or j == 4), color=TEXT,
                       align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
            x += Inches(cw)

    text(s, MARGIN, y0 + rh * len(rows) + Inches(0.2),
         Inches(total_w), Inches(0.62),
         "Вывод: ни одно готовое средство не закрывает задачу целиком — "
         "либо нет внебиржевых предложений клиентов, либо данные уходят за пределы банка.",
         size=11.5, color=GREY, line=1.15)


def _arrow_down(slide, x, y1, y2, color=DARK):
    from pptx.enum.shapes import MSO_CONNECTOR
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, y1, x, y2)
    cn.line.color.rgb = color
    cn.line.width = Pt(1.1)
    cn.line.fill.solid()
    ln = cn.line._get_or_add_ln()
    from pptx.oxml.ns import qn
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return cn


def _arrow_to(slide, x1, y1, x2, y2, color=DARK):
    from pptx.enum.shapes import MSO_CONNECTOR
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    cn.line.color.rgb = color
    cn.line.width = Pt(1.1)
    ln = cn.line._get_or_add_ln()
    from pptx.oxml.ns import qn
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return cn


def flow_chain(slide, cx, top, width, items, fs=11.5, gap=Inches(0.17)):
    """Вертикальная цепочка блок-схемы. items: (вид, текст, высота).

    Возвращает словарь с координатами узлов (для стрелок «нет»).
    """
    from pptx.enum.shapes import MSO_SHAPE
    pos = {}
    y = top
    prev_bottom = None
    for i, (kind, label, h) in enumerate(items):
        w = width
        shape = {"start": MSO_SHAPE.ROUNDED_RECTANGLE, "end": MSO_SHAPE.ROUNDED_RECTANGLE,
                 "action": MSO_SHAPE.RECTANGLE, "diamond": MSO_SHAPE.DIAMOND}[kind]
        if kind in ("start", "end"):
            w = min(width, Inches(2.85))
        sh = rect(slide, int(cx - w / 2), int(y), int(w), int(h), fill=WHITE,
                  line_color=DARK, lw=1.0, shape=shape,
                  radius=0.5 if kind in ("start", "end") else None)
        if kind in ("start", "end"):
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor(0xEC, 0xF1, 0xF5)
        shape_text(sh, label, size=fs if kind != "diamond" else fs - 0.5,
                   bold=kind in ("start", "end"), color=TEXT)
        if prev_bottom is not None:
            _arrow_down(slide, int(cx), int(prev_bottom + Inches(0.01)),
                        int(y - Inches(0.01)))
        pos[i] = (int(y), int(y + h), int(cx))
        prev_bottom = y + h
        y = y + h + gap
    return pos


def note_cards(slide, x, y, w, items, fs=10.5, gap=Inches(0.16)):
    for head, body in items:
        rect(slide, x, y, w, Inches(0.86), fill=LIGHT)
        rect(slide, x, y, Inches(0.05), Inches(0.86), fill=GREEN)
        text(slide, x + Inches(0.2), y + Inches(0.11), w - Inches(0.35), Inches(0.26),
             head, size=10.5, bold=True, color=GREEN_D)
        text(slide, x + Inches(0.2), y + Inches(0.38), w - Inches(0.35), Inches(0.44),
             body, size=fs, color=TEXT, line=1.12)
        y += Inches(0.86) + gap


def s06_scheme_buy(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · БЛОК-СХЕМЫ АЛГОРИТМОВ",
                      "Блок-схема алгоритма покупки ценной бумаги", n)
    cx = Inches(3.05)
    pos = flow_chain(s, cx, Inches(1.95), Inches(3.5), [
        ("start", "Начало", Inches(0.4)),
        ("action", "Выбрать предложение продавца\nи указать количество", Inches(0.6)),
        ("diamond", "Проверки пройдены: активно,\nне своё, хватает остатка?", Inches(0.86)),
        ("action", "BEGIN TRAN · UPDLOCK, HOLDLOCK", Inches(0.46)),
        ("action", "Списать у продавца, зачислить\nпокупателю, две сделки (0,5 %)", Inches(0.66)),
        ("action", "COMMIT · запись в AuditLog", Inches(0.46)),
        ("end", "Сделка исполнена", Inches(0.4)),
    ])
    d_top, d_bot, _ = pos[2]
    ey = Inches(3.3)
    box = rect(s, Inches(5.28), ey, Inches(2.15), Inches(0.95), fill=RGBColor(0xFC, 0xEB, 0xEB),
               line_color=RED, lw=1.0)
    shape_text(box, "Отказ: ROLLBACK,\nданные не изменены", size=10, color=RGBColor(0x8E, 0x24, 0x20))
    _arrow_to(s, Inches(4.83), int((d_top + d_bot) / 2), Inches(5.26), ey + Inches(0.45),
              color=RED)
    text(s, Inches(4.52), int((d_top + d_bot) / 2) - Inches(0.24), Inches(0.42),
         Inches(0.2), "нет", size=9.5, color=RED, align=PP_ALIGN.RIGHT)
    note_cards(s, Inches(7.72), Inches(1.9), Inches(5.0), [
        ("Что проверяется", "предложение активно, покупатель не продавец, "
                            "количество в пределах остатка"),
        ("Почему транзакция", "BEGIN TRAN и SET XACT_ABORT ON: сделка исполняется "
                              "целиком или не исполняется вовсе"),
        ("Зачем блокировка", "UPDLOCK, HOLDLOCK не дают двум покупателям купить "
                             "одно и то же предложение"),
        ("Что пишется в базу", "две сделки с комиссией 0,5 %, новый остаток "
                               "предложения, запись в журнал"),
    ])


def s07_scheme_sell(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · БЛОК-СХЕМЫ АЛГОРИТМОВ",
                      "Блок-схема выставления предложения о продаже", n)
    cx = Inches(3.05)
    pos = flow_chain(s, cx, Inches(1.86), Inches(3.5), [
        ("start", "Начало", Inches(0.36)),
        ("action", "Выбрать бумагу, количество\nи цену за единицу", Inches(0.56)),
        ("diamond", "Свободный остаток\nне меньше количества?", Inches(0.72)),
        ("diamond", "Цена в пределах\n30–300 % рыночной?", Inches(0.72)),
        ("action", "Создать Listings\nсо статусом «Активно»", Inches(0.56)),
        ("action", "Записать действие в журнал", Inches(0.42)),
        ("end", "Предложение\nопубликовано", Inches(0.46)),
    ], gap=Inches(0.14))
    ey, eh = Inches(2.95), Inches(1.62)
    box = rect(s, Inches(5.28), ey, Inches(2.15), eh, fill=RGBColor(0xFC, 0xEB, 0xEB),
               line_color=RED, lw=1.0)
    shape_text(box, "Сообщение: проверьте\nколичество или цену\n\nПредложение\nне создано",
               size=10, color=RGBColor(0x8E, 0x24, 0x20))
    for idx, off in ((2, Inches(0.3)), (3, Inches(0.95))):
        t, b, _ = pos[idx]
        cy = int((t + b) / 2)
        ty = min(max(cy, int(ey + Inches(0.2))), int(ey + eh - Inches(0.2)))
        _arrow_to(s, Inches(4.83), cy, Inches(5.26), ty, color=RED)
        text(s, Inches(4.5), cy - Inches(0.22), Inches(0.4),
             Inches(0.2), "нет", size=9.5, color=RED, align=PP_ALIGN.RIGHT)
    note_cards(s, Inches(7.72), Inches(1.9), Inches(5.0), [
        ("Свободный остаток", "из количества на счёте вычитается то, что уже "
                              "выставлено в других предложениях"),
        ("Контроль", "нельзя выставить больше свободного остатка — поле "
                     "подсвечивается, данные не меняются"),
        ("Резервирование", "бумаги остаются на счёте депо, но повторно "
                           "предложить их нельзя"),
        ("Частичный выкуп", "уменьшается количество; при остатке 0 статус "
                            "становится «Продано»"),
    ])


def s08_scheme_auth(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · БЛОК-СХЕМЫ АЛГОРИТМОВ",
                      "Блок-схема алгоритма авторизации пользователя", n)
    cx = Inches(3.05)
    pos = flow_chain(s, cx, Inches(1.86), Inches(3.5), [
        ("start", "Начало", Inches(0.36)),
        ("action", "Ввести УНП организации\nили логин и пароль", Inches(0.56)),
        ("diamond", "Пользователь найден\nи активен?", Inches(0.72)),
        ("diamond", "Хеш SHA-256 пароля\nсовпадает с базой?", Inches(0.72)),
        ("action", "Создать сеанс: токен\nв таблице Sessions", Inches(0.56)),
        ("action", "Вернуть роль и данные клиента", Inches(0.42)),
        ("end", "Вход выполнен", Inches(0.4)),
    ], gap=Inches(0.14))

    ey, eh = Inches(2.95), Inches(1.62)
    box = rect(s, Inches(5.28), ey, Inches(2.15), eh, fill=RGBColor(0xFC, 0xEB, 0xEB),
               line_color=RED, lw=1.0)
    shape_text(box, "Отказ во входе\nи запись попытки\nв журнал AuditLog",
               size=10, color=RGBColor(0x8E, 0x24, 0x20))
    for idx in (2, 3):
        t_, b_, _ = pos[idx]
        cy = int((t_ + b_) / 2)
        ty = min(max(cy, int(ey + Inches(0.2))), int(ey + eh - Inches(0.2)))
        _arrow_to(s, Inches(4.83), cy, Inches(5.26), ty, color=RED)
        text(s, Inches(4.5), cy - Inches(0.22), Inches(0.4), Inches(0.2), "нет",
             size=9.5, color=RED, align=PP_ALIGN.RIGHT)

    note_cards(s, Inches(7.72), Inches(1.9), Inches(5.0), [
        ("Два способа входа", "по УНП организации и по логину сотрудника — "
                              "система определяет тип входа сама"),
        ("Пароль", "в базе хранится только хеш SHA-256, сам пароль — нет"),
        ("Сеанс и права", "токен из 48 символов в таблице Sessions; роль из сеанса "
                          "ограничивает доступ"),
        ("Журнал", "каждая попытка входа, в том числе неудачная, — в AuditLog"),
    ])


def s10_test_plan(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · ТЕСТИРОВАНИЕ",
                      "Методика тестирования программного средства", n)
    cards = [
        ("Метод «чёрного ящика»", "проверка с точки зрения пользователя: "
         "тестировщик работает с интерфейсом и не опирается на внутреннее устройство"),
        ("Дымовое тестирование", "проверка ключевой функциональности: вход, "
         "портфель, одна сделка"),
        ("Критический путь", "ежедневные действия сотрудника и клиента: "
         "от реестра клиентов до исполненной сделки"),
        ("Модульные тесты", "20 автоматических проверок расчётов: комиссия, "
         "структура портфеля, NPV, IRR, округление"),
    ]
    for i, (head, body) in enumerate(cards):
        col, row = i % 2, i // 2
        x = MARGIN + col * (Inches(6.1))
        yy = Inches(2.25) + row * Inches(1.75)
        rect(s, x, yy, Inches(5.7), Inches(1.45), fill=LIGHT)
        rect(s, x, yy, Inches(0.08), Inches(1.45), fill=GREEN)
        text(s, x + Inches(0.3), yy + Inches(0.2), Inches(5.1), Inches(0.3), head,
             size=14, bold=True, color=DARK)
        text(s, x + Inches(0.3), yy + Inches(0.56), Inches(5.1), Inches(0.8), body,
             size=11.5, color=GREY, line=1.2)

    rect(s, MARGIN, Inches(5.85), W - 2 * MARGIN, Inches(0.85), fill=DARK)
    text(s, MARGIN + Inches(0.3), Inches(6.02), W - 2 * MARGIN - Inches(0.6),
         Inches(0.6), "Проверка на двух рабочих местах одновременно: настольное "
         "приложение и веб-версия в браузере — данные должны совпадать.",
         size=12.5, color=WHITE)


def _test_table(prs, n, kicker, title, rows):
    s = content_slide(prs, kicker, title, n)
    cols = [0.5, 3.6, 3.3, 3.75, 0.9]
    y0 = Inches(2.02)
    rh = Inches(0.5)
    x = MARGIN
    head = ("№", "Проверяемая функция", "Входные данные", "Ожидаемый результат", "Итог")
    for j, cw in enumerate(cols):
        sh = rect(s, int(x), y0, Inches(cw), rh, fill=DARK)
        shape_text(sh, head[j], size=10.5, bold=True, color=WHITE,
                   align=PP_ALIGN.LEFT if j in (1, 2, 3) else PP_ALIGN.CENTER)
        x += Inches(cw)
    for i, row in enumerate(rows, 1):
        yy = y0 + rh * i
        x = MARGIN
        row = tuple(row) + ("пройден",) * (5 - len(row))
        for j, (val, cw) in enumerate(zip(row, cols)):
            fill = LIGHT if i % 2 else WHITE
            sh = rect(s, int(x), yy, Inches(cw), rh, fill=fill, line_color=LINE, lw=0.5)
            shape_text(sh, val, size=9,
                       bold=(j == 4), color=GREEN_D if j == 4 else TEXT,
                       align=PP_ALIGN.LEFT if j in (1, 2, 3) else PP_ALIGN.CENTER)
            x += Inches(cw)
    return s


TESTS = [
    ("1", "Вход с верными данными", "employee / emp123",
     "главная страница, роль «Сотрудник»"),
    ("2", "Вход с неверным паролем", "employee / 111",
     "сообщение об ошибке, запись в AuditLog"),
    ("3", "Вход клиента по УНП", "190456789 / client123",
     "раздел «Мои активы» только этого клиента"),
    ("4", "Расчёт стоимости портфеля", "портфель 190456789",
     "119 540,00 BYN, доли 40/30/20/10 %"),
    ("5", "Покупка по предложению", "PAG-S, 400 шт., 15,15 BYN",
     "6 060,00 + комиссия 30,30 = 6 090,30"),
    ("6", "Количество больше остатка", "PAG-S, 500 шт. при остатке 400",
     "отказ «Недостаточно бумаг в предложении»"),
    ("7", "Покупка своего предложения", "предложение клиента 190456789",
     "отказ «Нельзя купить собственное предложение»"),
    ("8", "Частичный выкуп", "150 шт. из 400",
     "остаток 250, статус остаётся «Активно»"),
]


def s11_tests(prs, n):
    _test_table(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ",
                "Тест-кейсы функционального тестирования (1–8)", TESTS)


def s12_tests(prs, n):
    rows = [
        ("9", "Полный выкуп предложения", "400 шт. из 400",
         "статус «Продано», остаток 0"),
        ("10", "Выставление предложения", "BNH-B1, 250 шт., 103,50 BYN",
         "предложение видно другим клиентам"),
        ("11", "Продажа больше остатка", "400 шт. при свободных 300",
         "отказ, данные не изменены"),
        ("12", "Задание целевых долей", "40/30/20/10 %",
         "сумма 100 %, отклонения пересчитаны"),
        ("13", "Сумма целевых долей", "60/50 %",
         "отказ «Сумма целевых долей превышает 100 %»"),
        ("14", "Второй клиент видит изменение", "покупка в браузере",
         "изменение видно в окне без перезапуска"),
        ("15", "Ограничение прав клиента", "запрос /api/clients от клиента",
         "ответ 403, данные не выданы"),
        ("16", "Регистрация нового клиента", "УНП 123456789, пароль 6 символов",
         "клиент и счёт депо созданы, вход выполнен"),
    ]
    _test_table(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ",
                "Тест-кейсы функционального тестирования (9–16)", rows)


def s13_test_all(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · ТЕСТИРОВАНИЕ", "Результаты тестирования", n)
    stats = [("22", "функциональных\nтест-кейса"), ("22", "пройдено\nуспешно"),
             ("20", "модульных\nпроверок"), ("2", "рабочих места\nодновременно")]
    cw = (W - 2 * MARGIN - Inches(0.75)) / 4
    for i, (num, label) in enumerate(stats):
        x = MARGIN + i * (cw + Inches(0.25))
        rect(s, x, Inches(2.15), cw, Inches(1.55), fill=LIGHT)
        text(s, x, Inches(2.3), cw, Inches(0.82), num, size=35, bold=True,
             color=GREEN_D, align=PP_ALIGN.CENTER)
        text(s, x, Inches(3.12), cw, Inches(0.5), label, size=11, color=GREY,
             align=PP_ALIGN.CENTER, line=1.1)

    text(s, MARGIN, Inches(4.05), Inches(6.0), Inches(0.3),
         "Проверенные сообщения и граничные случаи", size=13, bold=True, color=DARK)
    bullets(s, MARGIN, Inches(4.45), Inches(6.0), Inches(2.3), [
        "неверный логин или пароль — сообщение об ошибке входа и запись в журнал;",
        "продажа больше свободного остатка — подсветка поля, данные не изменены;",
        "сумма целевых долей больше 100 % — отказ с пояснением;",
        "попытка клиента запросить данные другого клиента — ответ 403.",
    ], size=11.5, gap=8)

    rect(s, Inches(7.0), Inches(4.05), Inches(5.7), Inches(2.25), fill=DARK)
    text(s, Inches(7.3), Inches(4.25), Inches(5.1), Inches(0.3),
         "ТЕСТ ОДНОВРЕМЕННОЙ РАБОТЫ", size=11, bold=True, color=GREEN)
    text(s, Inches(7.3), Inches(4.6), Inches(5.1), Inches(1.6),
         "Два клиента одновременно покупают одно предложение на 400 бумаг: "
         "одна транзакция завершается успешно, вторая получает отказ. Остаток "
         "на счёте продавца не становится отрицательным — блокировка строки "
         "UPDLOCK, HOLDLOCK защищает данные от гонки транзакций.",
         size=11.5, color=WHITE, line=1.2)


def screen_slide(prs, n, kicker, title, img, caption):
    s = content_slide(prs, kicker, title, n)
    sh = picture(s, os.path.join(FRAMED, img), MARGIN, Inches(1.66),
                 w=W - 2 * MARGIN, h=Inches(4.6))
    # тонкая рамка вокруг скриншота
    rect(s, sh.left - Inches(0.03), sh.top - Inches(0.03),
         sh.width + Inches(0.06), sh.height + Inches(0.06),
         line_color=LINE, lw=1.0)
    text(s, MARGIN, Inches(6.4), W - 2 * MARGIN, Inches(0.45), caption, size=11,
         color=GREY, line=1.1)
    return s


def s14_scr_portfolio(prs, n):
    screen_slide(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                 "Экран портфеля клиента — тест-кейсы 4 и 12", "screen_portfolio.png",
                 "Тест-кейс 4: стоимость портфеля 119 540,00 BYN, доли 40/30/20/10 %. "
                 "Тест-кейс 12: целевые доли задаются в таблице, отклонения "
                 "пересчитываются.")


def s15_scr_home(prs, n):
    screen_slide(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                 "Главный экран сотрудника после входа", "screen_home.png",
                 "Тест-кейс 1: вход employee / emp123 — открывается главная страница "
                 "с ролью «Сотрудник», видны показатели и доступные разделы.")


def s16_scr_buy(prs, n):
    screen_slide(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                 "Покупка по предложению — тест-кейсы 5–8",
                 "screen_buy.png",
                 "Проверены сумма, комиссия и итог к оплате, а также отказы: "
                 "количество больше остатка и покупка собственного предложения.")


def s17_scr_transactions(prs, n):
    screen_slide(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                 "Журнал операций после исполнения сделок", "screen_transactions.png",
                 "Тест-кейсы 5–10: исполненные сделки появляются в журнале, "
                 "остаток предложения уменьшается, суммы и комиссии совпадают "
                 "с расчётными.")


def s18_scr_login(prs, n):
    screen_slide(prs, n, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                 "Проверка авторизации — тест-кейсы 1–3", "screen_login.png",
                 "Вход по УНП организации и по логину пользователя; при неверном "
                 "пароле выводится сообщение, попытка входа попадает в журнал действий.")


def s19_scr_more(prs, n):
    s = content_slide(prs, "ГЛАВА 3 · ТЕСТИРОВАНИЕ: СКРИНШОТЫ",
                      "Остальные проверенные экраны", n)
    items = [
        ("screen_clients.png", "Реестр клиентов: поиск по наименованию и УНП"),
        ("screen_projects.png", "Инвестиционные проекты: NPV, IRR, PI, срок окупаемости"),
        ("screen_reports.png", "Отчёты: сводка за период и доход банка"),
        ("screen_admin.png", "Администрирование: учётные записи и журнал действий"),
    ]
    cw = (W - 2 * MARGIN - Inches(0.45)) / 2
    ch = Inches(2.25)
    for i, (img, cap) in enumerate(items):
        col, row = i % 2, i // 2
        x = MARGIN + col * (cw + Inches(0.45))
        yy = Inches(1.85) + row * (ch + Inches(0.46))
        picture(s, os.path.join(FRAMED, img), x, yy, w=cw, h=ch - Inches(0.3))
        text(s, x, yy + ch - Inches(0.26), cw, Inches(0.3), cap, size=9.5, color=GREY)


def s20_final(prs, n=20):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=DARK)
    rect(s, 0, 0, Inches(0.42), H, fill=GREEN)
    text(s, MARGIN, Inches(1.05), Inches(10.0), Inches(0.4), "ИТОГИ РАБОТЫ",
         size=13, bold=True, color=GREEN)
    text(s, MARGIN, Inches(1.5), Inches(11.4), Inches(0.9),
         "Задачи курсовой работы выполнены", size=32, bold=True, color=WHITE)
    text(s, MARGIN, Inches(2.6), Inches(7.8), Inches(3.4),
         "Описана предметная область и выполнен анализ аналогов. Построены "
         "контекстная диаграмма, варианты использования, диаграммы деятельности "
         "и архитектура. База данных спроектирована в три этапа: 13 таблиц, "
         "84 реквизита, нормализация до 3НФ. Реализованы два клиента — настольное "
         "приложение и веб-приложение, — алгоритмы покупки и продажи, расчёт "
         "портфеля и оценка проектов. Проведено тестирование: 22 тест-кейса и "
         "20 модульных проверок пройдены.",
         size=14, color=RGBColor(0xD5, 0xDF, 0xE8), line=1.35)

    rect(s, Inches(8.6), Inches(2.5), Inches(4.1), Inches(3.6), fill=DARK2)
    text(s, Inches(8.9), Inches(2.75), Inches(3.6), Inches(0.3), "РЕЗУЛЬТАТ",
         size=11, bold=True, color=GREEN)
    for i, (num, label) in enumerate([("13", "таблиц базы данных"),
                                      ("84", "реквизита"),
                                      ("2", "клиента: окно и браузер"),
                                      ("22", "тест-кейса пройдено")]):
        yy = Inches(3.2) + i * Inches(0.7)
        text(s, Inches(8.9), yy - Inches(0.06), Inches(1.0), Inches(0.5), num,
             size=21, bold=True, color=WHITE)
        text(s, Inches(9.85), yy + Inches(0.08), Inches(2.6), Inches(0.4), label,
             size=11, color=RGBColor(0xB9, 0xC6, 0xD3))

    text(s, MARGIN, H - Inches(1.15), Inches(7.0), Inches(0.5),
         "Спасибо за внимание!", size=20, bold=True, color=WHITE)
    text(s, MARGIN, H - Inches(0.72), Inches(9.0), Inches(0.3),
         "Антипов Станислав Витальевич · группа 24ИТ-3 · руководитель Кисель Т. В.",
         size=11, color=RGBColor(0x9F, 0xAF, 0xBF))


# ------------------------------------------------------------------ сборка
def build(path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    builders = [
        s01_title, s02_goal, s03_terms, s04_scope, s05_compare,
        s06_scheme_buy, s07_scheme_sell, s08_scheme_auth,
        s10_test_plan, s11_tests, s12_tests, s13_test_all,
        s14_scr_portfolio, s15_scr_home, s16_scr_buy, s17_scr_transactions,
        s18_scr_login, s19_scr_more, s20_final,
    ]
    for i, fn in enumerate(builders, 1):
        if fn in (s01_title, s20_final):
            fn(prs)
        else:
            fn(prs, i)

    prs.save(path)
    return path


if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else OUT)
    print("готово:", build(out))
