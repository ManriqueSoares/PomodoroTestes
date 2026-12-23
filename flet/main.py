"""Entrada do app Pomodoro Foco (Flet).

Fica na RAIZ do projeto porque `flet build` procura `main.py` aqui (ver
`.claude/BUILD-MOBILE.md`). A lógica/UI mora em `app/{core,ui}`.

Rodar (da pasta `flet/`):
    .venv/Scripts/python.exe main.py     # janela desktop
    flet run main.py                      # idem (CLI do Flet)
    flet run --web main.py                # no navegador
Build mobile:
    flet build apk                        # ver .claude/BUILD-MOBILE.md
"""
import os
import sys

# Quando empacotado (flet build), os arquivos ficam ao lado deste main.py.
_base = os.path.dirname(os.path.abspath(__file__))
_app = os.path.join(_base, "app")
if _app not in sys.path:
    sys.path.insert(0, _app)  # torna 'core' e 'ui' importáveis

import flet as ft  # noqa: E402

from ui.app import main  # noqa: E402

if __name__ == "__main__":
    ft.app(target=main, assets_dir=os.path.join(_base, "assets"))
