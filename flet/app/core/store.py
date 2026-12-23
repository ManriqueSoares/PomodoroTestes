"""Persistência em arquivo JSON legível, dentro do projeto.

Fonte única de verdade dos dados do app: `flet/data/pomodoro.json`
(`{"settings": {...}, "stats": {"AAAA-MM-DD": segundos_de_foco}}`).
Você pode abrir e editar esse arquivo à mão.
"""
from __future__ import annotations
import json
from pathlib import Path

# flet/app/core/store.py -> core -> app -> flet -> flet/data/pomodoro.json
DATA_FILE = Path(__file__).resolve().parent.parent.parent / "data" / "pomodoro.json"


def load(path: Path = DATA_FILE) -> dict:
    """Lê o documento. Arquivo ausente/corrompido -> `{}` (app usa os padrões)."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def save(data: dict, path: Path = DATA_FILE) -> None:
    """Grava de forma atômica (tmp + replace) para não corromper em caso de crash."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
