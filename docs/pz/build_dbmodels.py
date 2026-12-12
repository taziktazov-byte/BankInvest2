#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка рисунков раздела 2.2 для «2.2.1 - конец.docx».

Запуск из каталога docs/pz:

    /tmp/venv2/bin/python build_dbmodels.py

Каждая модель рисуется в SVG (dbmodels.py), затем SVG превращается в PNG тем
же конвейером svg2png.py, что и остальные рисунки записки. Размер вставки в
Word подбирается масштабом k: чем меньше k, тем крупнее шрифт после вставки.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "diploma"))

import dbmodels                                            # noqa: E402
import svg2png                                             # noqa: E402

SHOTS = os.path.join(HERE, "shots")

# имя файла -> (функция рисования, масштаб)
FIGURES = {
    "fig_infolog": (dbmodels.infological, 0.366),
    "fig_datalog_clients": (dbmodels.datalogical_clients, 0.40),
    "fig_datalog_market": (dbmodels.datalogical_market, 0.38),
    "fig_phys_clients": (dbmodels.physical_clients, 0.40),
    "fig_phys_market": (dbmodels.physical_market, 0.38),
}


def _scale(svg_path, k):
    """Уменьшает физический размер SVG, сохраняя viewBox (крупнее текст)."""
    txt = open(svg_path, encoding="utf-8").read()
    m = re.search(r'width="([\d.]+)" height="([\d.]+)" viewBox="0 0 (\d+) (\d+)"', txt)
    if not m:
        return
    w, h = int(m.group(3)), int(m.group(4))
    head = f'width="{w * k:.0f}" height="{h * k:.0f}" viewBox="0 0 {w} {h}"'
    open(svg_path, "w", encoding="utf-8").write(txt[:m.start()] + head + txt[m.end():])


def main(argv):
    os.makedirs(SHOTS, exist_ok=True)
    svg2png.register_fonts()
    names = argv or list(FIGURES)
    for name in names:
        fn, k = FIGURES[name]
        svg = os.path.join(SHOTS, name + ".svg")
        png = os.path.join(SHOTS, name + ".png")
        fn(svg)
        _scale(svg, k)
        try:
            w, h = svg2png.convert(svg, png, dpi=185)
            print(f"  ✔ {name}.png  {w}×{h}")
        except SystemExit:                                # svg2png сам сообщает
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
