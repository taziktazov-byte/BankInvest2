#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка отдельного файла «2.2.1 - конец.docx».

Запуск из каталога docs/pz:

    /tmp/venv2/bin/python build_221.py

Файл кладётся в корень репозитория. Внутри — только 2.2.1–2.2.3 и 2.3:
диаграммы моделей базы данных и эскизные макеты экранов, без таблиц.
Нумерация сквозная с запиской: рисунки 2.11–2.30, таблиц в файле нет.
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

    part221.all_sections(doc)

    D.save(doc, os.path.abspath(path))
    return os.path.abspath(path)


if __name__ == "__main__":
    out = build(sys.argv[1] if len(sys.argv) > 1 else OUT)
    print("готово:", out)
