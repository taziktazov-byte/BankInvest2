#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка эскизных макетов экранов для «2.2.1 - конец.docx».

Запуск из каталога docs/pz:

    /tmp/venv2/bin/python build_wireframes.py [имя …]

SVG каждого макета превращается в PNG тем же конвейером svg2png.py, что и
остальные рисунки записки: результат кладётся в shots/.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "diploma"))

import svg2png                                             # noqa: E402
import wireframes                                          # noqa: E402

SHOTS = os.path.join(HERE, "shots")


def main(argv):
    os.makedirs(SHOTS, exist_ok=True)
    svg2png.register_fonts()
    names = argv or list(wireframes.SCREENS)
    for name in names:
        svg = os.path.join(SHOTS, name + ".svg")
        png = os.path.join(SHOTS, name + ".png")
        wireframes.SCREENS[name](svg)
        try:
            w, h = svg2png.convert(svg, png, dpi=170)
            print(f"  ✔ {name}.png  {w}×{h}")
        except SystemExit:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
