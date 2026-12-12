#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Эскизные макеты экранов (wireframes) для раздела 2.3 записки.

Это не снимки работающей программы, а проектные макеты: монохромные рамки,
подписи полей, «заглушки» вместо фотографий и графиков, штриховые линии на
месте текста. Так экран выглядит как эскиз, согласуемый с заказчиком до
программирования.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diploma"))

from make_figures import Svg as _Svg, BLACK, WHITE        # noqa: E402

INK = "#333333"           # основной контур
SOFT = "#8c8c8c"          # вспомогательные линии
FILL = "#ededed"          # заливка «заглушек»
FILL2 = "#f7f7f7"         # светлая заливка панелей
DASH = "6 4"

W, H = 1400, 900


class Svg(_Svg):
    """Svg из make_figures плюс параметр fill у текста (серые подписи в макете)."""

    def rect(self, x, y, w, h, fill=WHITE, stroke=BLACK, sw=1.4, rx=0, dash=None,
             op=1):
        res = super().rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx,
                           dash=dash)
        if op != 1:
            self.parts[-1] = self.parts[-1].replace("/>", f' fill-opacity="{op}"/>')
        return res

    def text(self, x, y, s, size=14, anchor="middle", bold=False, italic=False,
             family=None, fill=BLACK):
        if fill == BLACK:
            return super().text(x, y, s, size=size, anchor=anchor, bold=bold,
                                italic=italic, family=family or
                                "Arial, Helvetica, sans-serif")
        esc = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        w = ' font-weight="bold"' if bold else ''
        i = ' font-style="italic"' if italic else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, Helvetica, sans-serif" '
                 f'font-size="{size}" text-anchor="{anchor}" fill="{fill}"{w}{i}>{esc}</text>')


def bars(s, x, y, w, n=1, h=7, gap=6, fill=SOFT):
    """Полоски «текст» — так в макете показывают содержимое."""
    for i in range(n):
        s.rect(x, y + i * (h + gap), w, h, fill=fill, stroke="none", sw=0)


def frame(s, title, w=W, h=H):
    """Окно программы: двойная рамка, строка заголовка, рабочая область."""
    s.rect(6, 6, w - 12, h - 12, fill=WHITE, sw=2.2)
    s.rect(14, 34, w - 28, h - 62, fill=FILL2, sw=1.2)
    s.line(14, 34, w - 14, 34, sw=1.4)
    s.text(30, 26, title, size=15, anchor="start", bold=True)
    for i in range(3):
        s.rect(w - 46 - i * 26, 16, 16, 12, fill=WHITE, sw=1.2)


def nav(s, items, active=0, x=14, y=34, w=210, h=H - 62):
    """Боковое меню: пункты — рамки с подписями, активный выделен заливкой."""
    s.rect(x, y, w, h, fill=WHITE, sw=1.2)
    s.text(x + 16, y + 30, "МЕНЮ", size=12, anchor="start", bold=True)
    s.line(x + 12, y + 42, x + w - 12, y + 42, sw=1)
    for i, it in enumerate(items):
        yy = y + 60 + i * 40
        if i == active:
            s.rect(x + 10, yy, w - 20, 32, fill=FILL, sw=1.2)
        else:
            s.rect(x + 10, yy, w - 20, 32, fill=WHITE, stroke=SOFT, sw=1, dash="3 3")
        s.text(x + 24, yy + 21, it, size=13, anchor="start")


def header(s, title, sub="", x=224, y=34, w=W - 238):
    """Строка заголовка раздела с кнопками справа."""
    s.rect(x, y, w, 62, fill=WHITE, sw=1.2)
    s.text(x + 18, y + 27, title, size=16, anchor="start", bold=True)
    if sub:
        s.text(x + 18, y + 47, sub, size=11.5, anchor="start", fill=INK)
    s.text(x + w - 18, y + 36, "пользователь  ▾", size=12, anchor="end")


def button(s, x, y, label, w=150, h=32, solid=False, size=12.5):
    s.rect(x, y, w, h, fill=FILL if solid else WHITE, sw=1.3, rx=4)
    s.text(x + w / 2, y + h / 2 + 4.6, label, size=size)


def field(s, x, y, label, w=300, value="", h=32):
    s.text(x, y, label, size=11.5, anchor="start")
    s.rect(x, y + 6, w, h, fill=WHITE, sw=1.1, rx=3)
    if value:
        s.text(x + 10, y + 6 + h / 2 + 4, value, size=12, anchor="start", fill=SOFT)
    else:
        bars(s, x + 10, y + 6 + h / 2 - 3, min(90, w - 20), fill="#c4c4c4")


def table(s, x, y, w, cols, rows=6, row_h=32, widths=None, head_h=34):
    """Таблица-макет: подписи графов и полоски-заглушки вместо данных."""
    n = len(cols)
    widths = widths or [w / n] * n
    h = head_h + row_h * rows
    s.rect(x, y, w, h, fill=WHITE, sw=1.3)
    s.rect(x, y, w, head_h, fill=FILL, sw=1.3)
    cx = x
    for i, c in enumerate(cols):
        s.text(cx + 10, y + 21, c, size=11.5, anchor="start", bold=True)
        if i:
            s.line(cx, y, cx, y + h, sw=0.9)
        cx += widths[i]
    for r in range(rows):
        yy = y + head_h + r * row_h
        if r:
            s.line(x, yy, x + w, yy, sw=0.7)
        cx = x
        for i in range(n):
            bars(s, cx + 12, yy + row_h / 2 - 3.5, min(widths[i] - 26, 90), fill="#c9c9c9")
            cx += widths[i]
    return y + h


def image(s, x, y, w, h, label="изображение"):
    """Заглушка вместо изображения: рамка и две диагонали."""
    s.rect(x, y, w, h, fill=WHITE, sw=1.2)
    s.line(x, y, x + w, y + h, sw=1)
    s.line(x + w, y, x, y + h, sw=1)
    s.text(x + w / 2, y + h / 2 + 14, label, size=12)


def chart(s, x, y, w, h):
    """Заглушка графика: оси и ломаная."""
    s.rect(x, y, w, h, fill=WHITE, sw=1.2)
    s.line(x + 30, y + h - 24, x + w - 14, y + h - 24, sw=1.1)
    s.line(x + 30, y + 14, x + 30, y + h - 24, sw=1.1)
    pts = []
    n = 9
    for i in range(n):
        px = x + 40 + i * (w - 70) / (n - 1)
        py = y + h - 50 - (i % 4) * 22 - i * 4
        pts.append(f"{px:.0f},{py:.0f}")
    s.add(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{INK}" '
          f'stroke-width="1.6" stroke-dasharray="{DASH}"/>')


def cards(s, x, y, w, n=4, h=78, gap=14):
    """Ряд карточек с показателями."""
    cw = (w - gap * (n - 1)) / n
    for i in range(n):
        cx = x + i * (cw + gap)
        s.rect(cx, y, cw, h, fill=WHITE, sw=1.2)
        s.text(cx + 12, y + 22, f"показатель {i + 1}", size=10.5, anchor="start", fill=SOFT)
        bars(s, cx + 12, y + 34, 46, h=13, fill=INK)
        bars(s, cx + 12, y + 58, 70, fill="#c9c9c9")


def dialog(s, x, y, w, h, title, buttons=("Отмена", "Применить")):
    """Модальное окно внутри экрана: заголовок, поля, кнопки внизу."""
    s.rect(x, y, w, h, fill=WHITE, sw=2)
    s.rect(x, y, w, 38, fill=FILL, sw=2)
    s.text(x + 14, y + 24, title, size=13.5, anchor="start", bold=True)
    s.text(x + w - 14, y + 24, "✕", size=13, anchor="end")
    bx = x + w - 18
    for i, b in enumerate(reversed(buttons)):
        bw = 120
        bx -= bw
        button(s, bx, y + h - 48, b, w=bw, solid=(i == 0))
        bx -= 10


# ------------------------------------------------------------------ экраны
def wf_login(path):
    s = Svg(W, 700)
    frame(s, "Вход в систему", h=700)
    s.rect(430, 120, 540, 470, fill=WHITE, sw=1.6)
    s.text(700, 172, "Вход в систему", size=19, bold=True)
    s.text(700, 196, "сетевая система управления инвестициями", size=12)

    button(s, 470, 224, "ID организации", w=230, solid=True)
    button(s, 700, 224, "ID пользователя", w=230)
    field(s, 470, 276, "Идентификатор (УНП организации)", w=460, value="123456789")
    field(s, 470, 350, "Пароль", w=460, value="••••••••••")
    button(s, 470, 430, "Войти", w=460, h=40, solid=True, size=14)
    s.text(700, 500, "Забыли пароль?  ·  Регистрация клиента", size=11.5)
    s.text(700, 560, "макет экрана, версия 1.0", size=10.5, fill=SOFT)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_register(path):
    s = Svg(W, 800)
    frame(s, "Регистрация клиента банка", h=800)
    s.rect(300, 70, 800, 660, fill=WHITE, sw=1.6)
    s.text(330, 112, "Регистрация клиента", size=17, anchor="start", bold=True)
    s.line(330, 128, 1070, 128, sw=1)
    field(s, 330, 150, "Тип клиента", w=340, value="предприятие")
    field(s, 700, 150, "Наименование", w=370)
    field(s, 330, 224, "УНП", w=340, value="123456789")
    field(s, 700, 224, "Телефон, электронная почта", w=370)
    field(s, 330, 298, "Адрес", w=740)
    s.line(330, 372, 1070, 372, sw=1, dash="3 3")
    field(s, 330, 390, "Логин", w=340)
    field(s, 700, 390, "Пароль", w=370)
    field(s, 330, 464, "Повтор пароля", w=340)
    s.rect(700, 464, 370, 62, fill=FILL2, sw=1, dash="4 3")
    s.text(714, 486, "Согласие на обработку данных", size=11, anchor="start")
    s.rect(714, 496, 14, 14, fill=WHITE, sw=1.1)
    s.text(736, 508, "ознакомлен и согласен", size=11, anchor="start")
    button(s, 900, 560, "Зарегистрироваться", w=200, h=38, solid=True)
    button(s, 690, 560, "Отмена", w=190, h=38)
    open(path, "w", encoding="utf-8").write(s.svg())


NAV_STAFF = ["Главная", "Клиенты", "Портфели", "Транзакции", "Отчёты",
             "Инвест. проекты", "Администрирование", "Помощь"]


def wf_home(path):
    s = Svg(W, H)
    frame(s, "Главная страница сотрудника")
    nav(s, NAV_STAFF, active=0)
    header(s, "Главная", "сводка по портфелям клиентов на текущую дату")
    cards(s, 244, 116, W - 268, n=4)
    chart(s, 244, 214, 700, 250)
    s.text(258, 236, "Индекс портфеля клиентов", size=11.5, anchor="start")
    table(s, 970, 214, 400, ["бумага", "цена", "изм."], rows=5,
          widths=[170, 130, 100])
    s.text(258, 490, "Растущие бумаги", size=13, anchor="start", bold=True)
    table(s, 244, 506, 560, ["тикер", "наименование", "цена", "изм."], rows=5,
          widths=[90, 230, 130, 110])
    s.text(830, 490, "Падающие бумаги", size=13, anchor="start", bold=True)
    table(s, 816, 506, 560, ["тикер", "наименование", "цена", "изм."], rows=5,
          widths=[90, 230, 130, 110])
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_portfolio(path):
    s = Svg(W, H)
    frame(s, "Инвестиционный портфель клиента")
    nav(s, NAV_STAFF, active=2)
    header(s, "Портфель клиента: ОАО «БелТехСервис»",
           "УНП 190456789  ·  счёт депо BY01 2345 6789 0123  ·  открыт 12.03.2024")
    button(s, 244, 110, "Купить", w=120, solid=True)
    button(s, 374, 110, "Продать", w=120)
    button(s, 504, 110, "Мои предложения", w=170)
    button(s, 684, 110, "Экспорт в Excel", w=170)
    table(s, 244, 160, W - 268,
          ["тикер", "наименование", "на счёте", "на продаже", "цена",
           "стоимость", "доля", "целевая доля", "к действию"],
          rows=6, widths=[80, 250, 90, 100, 90, 120, 80, 110, 130])
    s.text(244, 400, "Итого по портфелю:", size=13, anchor="start", bold=True)
    bars(s, 470, 392, 120, h=11, fill=INK)
    chart(s, 244, 440, 620, 240)
    s.text(258, 462, "Структура портфеля по видам бумаг", size=11.5, anchor="start")
    s.rect(900, 440, 470, 240, fill=WHITE, sw=1.2)
    s.text(916, 464, "Отклонения от целевой структуры", size=12, anchor="start", bold=True)
    for i in range(4):
        bars(s, 916, 486 + i * 34, 300 - i * 40, h=14, fill="#c9c9c9")
        s.text(1230, 498 + i * 34, "± 0,0 %", size=11, anchor="end")
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_clients(path):
    s = Svg(W, H)
    frame(s, "Реестр клиентов банка")
    nav(s, NAV_STAFF, active=1)
    header(s, "Клиенты", "предприятия и физические лица, обслуживаемые банком")
    field(s, 244, 110, "Поиск по наименованию или УНП", w=420)
    button(s, 680, 116, "Найти", w=100)
    button(s, 900, 116, "Добавить клиента", w=180, solid=True)
    table(s, 244, 176, W - 268,
          ["наименование", "УНП", "тип", "адрес", "счетов депо", "статус"],
          rows=8, widths=[300, 130, 130, 260, 130, 120])
    s.text(244, 500, "Всего клиентов: 1 248  ·  активных 1 210", size=12, anchor="start")
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_buy(path):
    s = Svg(W, H)
    frame(s, "Покупка ценных бумаг")
    nav(s, NAV_STAFF, active=2)
    header(s, "Портфель клиента: ОАО «БелТехСервис»", "покупка по предложению продавца")
    table(s, 244, 176, W - 268,
          ["тикер", "наименование", "на счёте", "цена", "стоимость", "доля"],
          rows=5, widths=[80, 260, 100, 100, 130, 90])
    # затемнение фона под модальным окном
    s.rect(224, 96, W - 238, H - 124, fill="#ffffff", stroke="none", sw=0, op=0.55)
    dialog(s, 300, 150, 800, 590, "Покупка ценных бумаг", ("Отмена", "Купить"))
    s.text(320, 214, "Ценная бумага", size=11.5, anchor="start")
    s.rect(320, 220, 760, 34, fill=WHITE, sw=1.1, rx=3)
    s.text(332, 242, "BYN-GB1  ·  Государственная облигация  ·  100,00 BYN", size=12,
           anchor="start")
    s.text(320, 280, "Предложения продавцов", size=11.5, anchor="start", bold=True)
    table(s, 320, 290, 760, ["продавец", "тикер", "доступно", "цена", "отклонение"],
          rows=3, row_h=30, widths=[280, 120, 120, 120, 120])
    field(s, 320, 430, "Количество, шт.", w=240, value="100")
    s.rect(590, 430, 490, 168, fill=FILL2, sw=1.2)
    for i, t in enumerate(["цена за штуку", "сумма сделки", "комиссия 0,5 %"]):
        s.text(606, 456 + i * 28, t, size=11.5, anchor="start")
        bars(s, 940, 448 + i * 28, 120, h=9, fill="#bdbdbd")
    s.line(606, 540, 1064, 540, sw=1.2)
    s.text(606, 566, "итого к оплате", size=12.5, anchor="start", bold=True)
    bars(s, 940, 556, 120, h=12, fill=INK)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_sell(path):
    s = Svg(W, H)
    frame(s, "Выставление предложения о продаже")
    nav(s, NAV_STAFF, active=2)
    header(s, "Портфель клиента: ОАО «БелТехСервис»", "выставление предложения на продажу")
    table(s, 244, 176, W - 268,
          ["тикер", "наименование", "на счёте", "цена", "стоимость"],
          rows=4, widths=[80, 300, 110, 110, 130])
    s.rect(224, 96, W - 238, H - 124, fill="#ffffff", op=0.55)
    dialog(s, 380, 180, 660, 520, "Предложение на продажу", ("Отмена", "Выставить"))
    field(s, 400, 244, "Ценная бумага", w=620, value="BNH-B1  ·  Корпоративная облигация")
    field(s, 400, 318, "Свободный остаток на счёте", w=290, value="300 шт.")
    field(s, 730, 318, "Количество к продаже", w=290, value="50")
    field(s, 400, 392, "Цена за штуку, BYN", w=290, value="101,20")
    s.rect(400, 470, 620, 96, fill=FILL2, sw=1.2)
    s.text(416, 496, "Сумма сделки", size=11.5, anchor="start")
    bars(s, 900, 488, 100, h=9, fill="#bdbdbd")
    s.text(416, 522, "Комиссия 0,5 %", size=11.5, anchor="start")
    bars(s, 900, 514, 100, h=9, fill="#bdbdbd")
    s.text(416, 548, "К получению", size=12, anchor="start", bold=True)
    bars(s, 900, 540, 100, h=11, fill=INK)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_transactions(path):
    s = Svg(W, H)
    frame(s, "Журнал операций")
    nav(s, NAV_STAFF, active=3)
    header(s, "Транзакции", "исполненные сделки купли-продажи")
    field(s, 244, 110, "Клиент", w=280)
    field(s, 540, 110, "Ценная бумага", w=280)
    field(s, 836, 110, "Период", w=200, value="01.01.2025 — 31.03.2025")
    button(s, 1056, 116, "Показать", w=140, solid=True)
    table(s, 244, 176, W - 268,
          ["дата", "клиент", "тикер", "операция", "количество", "цена",
           "сумма", "комиссия"],
          rows=9, widths=[130, 260, 90, 120, 120, 100, 130, 110])
    s.text(244, 540, "Итого за период:", size=12, anchor="start", bold=True)
    bars(s, 388, 532, 130, h=11, fill=INK)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_stock(path):
    s = Svg(W, H)
    frame(s, "Выпуск ценной бумаги")
    nav(s, NAV_STAFF, active=2)
    header(s, "BYN-GB1  ·  Государственная облигация",
           "эмитент: Министерство финансов  ·  номинал 100,00 BYN  ·  ставка 6,5 %")
    chart(s, 244, 116, 700, 300)
    s.text(258, 138, "Динамика цены за 30 дней", size=11.5, anchor="start")
    s.rect(970, 116, 400, 300, fill=WHITE, sw=1.2)
    s.text(986, 140, "Параметры выпуска", size=12, anchor="start", bold=True)
    for i, t in enumerate(["тикер", "вид бумаги", "сегмент", "номинал", "объём",
                           "дата размещения", "статус"]):
        s.text(986, 168 + i * 30, t, size=11.5, anchor="start")
        bars(s, 1200, 160 + i * 30, 150, h=8, fill="#c9c9c9")
    s.text(244, 440, "Предложения на покупку", size=13, anchor="start", bold=True)
    table(s, 244, 456, 560, ["продавец", "количество", "цена"], rows=4,
          widths=[260, 150, 150])
    s.text(830, 440, "Предложения на продажу", size=13, anchor="start", bold=True)
    table(s, 816, 456, 560, ["покупатель", "количество", "цена"], rows=4,
          widths=[260, 150, 150])
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_reports(path):
    s = Svg(W, H)
    frame(s, "Отчёты и аналитика")
    nav(s, NAV_STAFF, active=4)
    header(s, "Отчёты", "сводка по операциям банка за выбранный период")
    field(s, 244, 110, "Период отчёта", w=260, value="I квартал 2025")
    button(s, 530, 116, "Сформировать", w=170, solid=True)
    button(s, 710, 116, "Печать", w=120)
    cards(s, 244, 176, W - 268, n=3, h=84)
    table(s, 244, 282, 700, ["тикер", "наименование", "сделок", "оборот"],
          rows=6, widths=[100, 300, 120, 160])
    s.text(258, 304, "Наиболее востребованные выпуски", size=11.5, anchor="start")
    chart(s, 970, 282, 400, 250)
    s.text(984, 304, "Доход банка по месяцам", size=11.5, anchor="start")
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_projects(path):
    s = Svg(W, H)
    frame(s, "Инвестиционные проекты")
    nav(s, NAV_STAFF, active=5)
    header(s, "Инвестиционные проекты", "оценка методом дисконтирования денежных потоков")
    button(s, 244, 110, "Добавить проект", w=180, solid=True)
    table(s, 244, 160, W - 268,
          ["наименование", "ставка", "NPV", "IRR", "PI", "срок окупаемости"],
          rows=6, widths=[340, 110, 150, 130, 110, 200])
    s.text(244, 400, "Показатели рассчитаны по ставке дисконтирования, указанной "
                     "для проекта", size=11.5, anchor="start", fill=SOFT)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_project_dialog(path):
    s = Svg(W, H)
    frame(s, "Инвестиционные проекты")
    nav(s, NAV_STAFF, active=5)
    header(s, "Инвестиционные проекты", "добавление нового проекта")
    table(s, 244, 160, W - 268, ["наименование", "ставка", "NPV", "IRR", "PI"], rows=4,
          widths=[340, 110, 150, 130, 110])
    s.rect(224, 96, W - 238, H - 124, fill="#ffffff", op=0.55)
    dialog(s, 360, 170, 700, 470, "Новый инвестиционный проект",
           ("Отмена", "Рассчитать и сохранить"))
    field(s, 380, 232, "Наименование проекта", w=660)
    field(s, 380, 306, "Ставка дисконтирования, %", w=300, value="12,0")
    s.text(380, 386, "Денежные потоки по годам (через точку с запятой)", size=11.5,
           anchor="start")
    s.rect(380, 392, 660, 34, fill=WHITE, sw=1.1, rx=3)
    s.text(392, 414, "−100000; 35000; 40000; 45000", size=12, anchor="start", fill=SOFT)
    s.rect(380, 446, 660, 90, fill=FILL2, sw=1.2)
    s.text(396, 470, "Результат расчёта: NPV, IRR, PI, срок окупаемости",
           size=11.5, anchor="start")
    for i in range(4):
        bars(s, 396 + i * 160, 486, 120, h=10, fill="#c1c1c1")
    s.text(396, 516, "проверка выполняется на сервере после сохранения", size=10.5,
           anchor="start", fill=SOFT)
    open(path, "w", encoding="utf-8").write(s.svg())


NAV_CLIENT = ["Главная", "Мои активы", "Мои предложения", "Рынок", "Помощь"]


def wf_client_portfolio(path):
    s = Svg(W, H)
    frame(s, "Личный кабинет клиента")
    nav(s, NAV_CLIENT, active=1)
    header(s, "Мои активы", "ОАО «БелТехСервис»  ·  счёт депо BY01 2345 6789 0123")
    cards(s, 244, 110, W - 268, n=3, h=78)
    table(s, 244, 208, W - 268,
          ["тикер", "наименование", "количество", "цена", "стоимость", "доля"],
          rows=6, widths=[100, 340, 130, 120, 160, 110])
    s.text(244, 430, "Купить и продать бумаги клиент может только через "
                     "сотрудника банка", size=11.5, anchor="start", fill=SOFT)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_offers(path):
    s = Svg(W, H)
    frame(s, "Личный кабинет клиента")
    nav(s, NAV_CLIENT, active=2)
    header(s, "Мои предложения", "выставленные предложения на продажу")
    table(s, 244, 130, W - 268,
          ["дата", "тикер", "количество", "цена", "сумма", "статус", "действие"],
          rows=6, widths=[130, 120, 130, 120, 150, 130, 160])
    button(s, 900, 720, "Отозвать предложение", w=220)
    open(path, "w", encoding="utf-8").write(s.svg())


def wf_admin(path):
    s = Svg(W, H)
    frame(s, "Управление учётными записями")
    nav(s, NAV_STAFF, active=6)
    header(s, "Администрирование", "учётные записи и журнал действий пользователей")
    button(s, 244, 110, "Добавить учётную запись", w=230, solid=True)
    button(s, 484, 110, "Журнал действий", w=180)
    table(s, 244, 160, W - 268,
          ["организация", "логин", "роль", "активна", "последний вход"],
          rows=7, widths=[300, 200, 190, 130, 220])
    s.rect(244, 460, W - 268, 180, fill=WHITE, sw=1.2)
    s.text(260, 484, "Журнал действий (фрагмент)", size=12, anchor="start", bold=True)
    for i in range(4):
        s.text(260, 508 + i * 28, "дата и время", size=11, anchor="start", fill=SOFT)
        bars(s, 420, 502 + i * 28, 240, h=8, fill="#c9c9c9")
        bars(s, 700, 502 + i * 28, 420, h=8, fill="#d6d6d6")
    open(path, "w", encoding="utf-8").write(s.svg())


SCREENS = {
    "wf_login": wf_login,
    "wf_register": wf_register,
    "wf_home": wf_home,
    "wf_portfolio": wf_portfolio,
    "wf_clients": wf_clients,
    "wf_buy": wf_buy,
    "wf_sell": wf_sell,
    "wf_transactions": wf_transactions,
    "wf_stock": wf_stock,
    "wf_reports": wf_reports,
    "wf_projects": wf_projects,
    "wf_project_dialog": wf_project_dialog,
    "wf_client_portfolio": wf_client_portfolio,
    "wf_offers": wf_offers,
    "wf_admin": wf_admin,
}
