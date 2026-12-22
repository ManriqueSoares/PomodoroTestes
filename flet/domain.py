"""Modelo de domínio do Pomodoro — puro, sem Flet. Espelha web/src/domain.js.

Ver DESIGN.md para a especificação completa.
"""
from __future__ import annotations
from datetime import date, datetime

DEFAULT_SETTINGS = {
    "focusMin": 25,
    "shortBreakMin": 5,
    "longBreakMin": 15,
    "cyclesUntilLong": 4,
    "dailyGoalMin": 180,
}

FOCUS, SHORT, LONG = "focus", "short", "long"

PHASE_META = {
    FOCUS: ("Foco", "#4C8DFF"),
    SHORT: ("Intervalo", "#2BD4A8"),
    LONG: ("Intervalo longo", "#8B7CF6"),
}

# Rampa azul sequencial do heatmap (nível 0..4).
HEAT = ["#19212E", "#173A5A", "#1E5E96", "#2E84CE", "#57A6F0"]


def phase_duration_sec(phase: str, s: dict) -> int:
    if phase == FOCUS:
        return s["focusMin"] * 60
    if phase == SHORT:
        return s["shortBreakMin"] * 60
    return s["longBreakMin"] * 60


def next_phase(phase: str, completed_focus: int, s: dict) -> str:
    """Próxima fase ao terminar `phase`. `completed_focus` = total de focos concluídos."""
    if phase != FOCUS:
        return FOCUS
    return LONG if completed_focus % s["cyclesUntilLong"] == 0 else SHORT


def level_for(sec: int, goal_sec: int) -> int:
    if not sec:
        return 0
    r = sec / goal_sec
    if r >= 1:
        return 4
    if r >= 0.66:
        return 3
    if r >= 0.33:
        return 2
    return 1


def date_key(d: date | None = None) -> str:
    d = d or date.today()
    return d.isoformat()  # AAAA-MM-DD


def fmt_clock(sec: int) -> str:
    return f"{sec // 60:02d}:{sec % 60:02d}"


def fmt_duration(sec: int) -> str:
    m = round(sec / 60)
    if m < 60:
        return f"{m}min"
    h, r = divmod(m, 60)
    return f"{h}h{r:02d}" if r else f"{h}h"
