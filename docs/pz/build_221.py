#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка отдельного файла «2.2.1 - конец.docx».

Запуск из каталога docs/pz:

    python3 build_221.py

Файл кладётся в корень репозитория. Нумерация разделов, рисунков и таблиц
сквозная с запиской: 2.2.1, таблицы 2.4–2.17, рисунки 2.12, 2.18–2.32,
3.5.1–3.5.4 с рисунками 3.6–3.18.
"""
import os
import sys

import docbuild as D
import part221

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "2.2.1 - конец.docx")


def build(path):
    doc = D.new_document()
    s = doc.sections[0]
    D.enable_page_numbers(s)

    part221.chapter_221(doc)
    part221.db_logical_physical(doc)
    part221.tech_preview(doc)
    part221.tech_preview_tail(doc)
    part221.guide_preview(doc)

    D.save(doc, os.path.abspath(path))
    return os.path.abspath(path)


if __name__ == "__main__":
    out = build(sys.argv[1] if len(sys.argv) > 1 else OUT)
    print("готово:", out)
