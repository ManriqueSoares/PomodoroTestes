"""Testes da persistência em arquivo (core/store).

Rodar:  .venv/Scripts/python.exe -m pytest .tests/ -q
"""
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from core import store  # noqa: E402


def test_roundtrip(tmp_path):
    p = tmp_path / "pomodoro.json"
    doc = {"settings": {"focusMin": 25}, "stats": {"2026-12-23": 240}}
    store.save(doc, p)
    assert store.load(p) == doc
    assert p.exists() and not p.with_suffix(".tmp").exists()  # tmp some após replace


def test_ausente_ou_corrompido(tmp_path):
    assert store.load(tmp_path / "nao-existe.json") == {}  # ausente -> {}
    ruim = tmp_path / "ruim.json"
    ruim.write_text("{ isso não é json", encoding="utf-8")
    assert store.load(ruim) == {}                            # corrompido -> {}


def test_cria_pasta(tmp_path):
    p = tmp_path / "sub" / "dir" / "pomodoro.json"           # pasta ainda não existe
    store.save({"stats": {}}, p)
    assert p.exists()
