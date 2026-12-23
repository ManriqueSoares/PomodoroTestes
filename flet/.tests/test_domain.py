"""Testes do modelo de domínio (puro, sem Flet).

Rodar:  .venv/Scripts/python.exe -m pytest .tests/ -q
        .venv/Scripts/python.exe .tests/test_domain.py   # modo script
"""
import sys
from datetime import timedelta
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from core import domain as d  # noqa: E402

S = dict(d.DEFAULT_SETTINGS)  # cyclesUntilLong=4


def test_ciclo():
    # 3 focos -> intervalo curto; o 4º -> intervalo longo; depois volta a foco.
    assert d.next_phase(d.FOCUS, 1, S) == d.SHORT
    assert d.next_phase(d.FOCUS, 3, S) == d.SHORT
    assert d.next_phase(d.FOCUS, 4, S) == d.LONG
    assert d.next_phase(d.FOCUS, 8, S) == d.LONG
    assert d.next_phase(d.SHORT, 3, S) == d.FOCUS
    assert d.next_phase(d.LONG, 4, S) == d.FOCUS


def test_duracoes():
    assert d.phase_duration_sec(d.FOCUS, S) == 25 * 60
    assert d.phase_duration_sec(d.LONG, S) == 15 * 60


def test_niveis_heatmap():
    g = S["dailyGoalMin"] * 60  # meta = 180min = 10800s
    assert d.level_for(0, g) == 0
    assert d.level_for(60, g) == 1          # ~0.5%
    assert d.level_for(int(g * 0.4), g) == 2
    assert d.level_for(int(g * 0.7), g) == 3
    assert d.level_for(g, g) == 4
    assert d.level_for(g * 2, g) == 4


def test_heatmap_weeks():
    start, n, labels = d.heatmap_weeks(2026)
    assert start.weekday() == 6              # 1ª coluna começa num domingo
    assert 52 <= n <= 54                     # ~1 ano + semana parcial inicial
    assert list(labels.values()) == list(d.MONTHS_PT)  # 12 meses, em ordem
    # Cada rótulo cai numa coluna cujo 1º dia é 1..7 do mês (início do mês).
    for i, mes in labels.items():
        primeiro = start + timedelta(days=7 * i)
        assert primeiro.year == 2026 and primeiro.day <= 7
        assert d.MONTHS_PT[primeiro.month - 1] == mes


def test_formatacao():
    assert d.fmt_clock(23 * 60) == "23:00"
    assert d.fmt_clock(90) == "01:30"
    assert d.fmt_duration(10800) == "3h"
    assert d.fmt_duration(140 * 60) == "2h20"
    assert d.fmt_duration(45 * 60) == "45min"


if __name__ == "__main__":
    test_ciclo()
    test_duracoes()
    test_niveis_heatmap()
    test_heatmap_weeks()
    test_formatacao()
    print("OK — domínio validado")
