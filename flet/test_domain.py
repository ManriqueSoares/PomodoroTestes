"""Auto-checagem do domínio (sem dependências). Rode: python test_domain.py"""
import domain as d

S = dict(d.DEFAULT_SETTINGS)  # cyclesUntilLong=4

# Ciclo: 3 focos -> intervalo curto; o 4º -> intervalo longo; depois volta a foco.
assert d.next_phase(d.FOCUS, 1, S) == d.SHORT
assert d.next_phase(d.FOCUS, 3, S) == d.SHORT
assert d.next_phase(d.FOCUS, 4, S) == d.LONG
assert d.next_phase(d.FOCUS, 8, S) == d.LONG
assert d.next_phase(d.SHORT, 3, S) == d.FOCUS
assert d.next_phase(d.LONG, 4, S) == d.FOCUS

# Durações.
assert d.phase_duration_sec(d.FOCUS, S) == 25 * 60
assert d.phase_duration_sec(d.LONG, S) == 15 * 60

# Níveis do heatmap (meta = 180min = 10800s).
g = S["dailyGoalMin"] * 60
assert d.level_for(0, g) == 0
assert d.level_for(60, g) == 1          # ~0.5%
assert d.level_for(int(g * 0.4), g) == 2
assert d.level_for(int(g * 0.7), g) == 3
assert d.level_for(g, g) == 4
assert d.level_for(g * 2, g) == 4

# Formatação.
assert d.fmt_clock(23 * 60) == "23:00"
assert d.fmt_clock(90) == "01:30"
assert d.fmt_duration(10800) == "3h"
assert d.fmt_duration(140 * 60) == "2h20"
assert d.fmt_duration(45 * 60) == "45min"

print("OK — domínio validado")
