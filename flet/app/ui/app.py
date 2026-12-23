"""Pomodoro Foco — UI em Flet (telas Foco/Estatísticas/Config + timer).

Modelo de domínio em `core/domain.py`; entrada do app em `app/main.py`.
Mesma direção visual do app React (ver ../../DESIGN.md).
"""
from __future__ import annotations
import json
import threading
import time
from datetime import date, timedelta

import flet as ft
from core import domain as D
from core import store

# Chaves usadas só no mobile (client_storage; ver load/_persist).
K_SETTINGS = "pomo.settings"
K_STATS = "pomo.stats"


def _loads(s):
    try:
        return json.loads(s) if s else None
    except ValueError:
        return None

# Tokens (DESIGN.md)
BG = "#0B1017"
SURFACE = "#141B26"
SURFACE2 = "#1C2432"
BORDER = "#263141"
TEXT = "#E6EDF3"
DIM = "#9BA8B9"
MUTED = "#5E6B7E"


class PomodoroApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.settings = dict(D.DEFAULT_SETTINGS)
        self.stats: dict[str, int] = {}
        self.phase = D.FOCUS
        self.remaining = D.phase_duration_sec(D.FOCUS, self.settings)
        self.running = False
        self.completed_focus = 0
        self.view = 0  # 0 foco, 1 stats, 2 config
        self.stats_view = "semana"
        self._dirty = 0
        self.body = ft.Container(expand=True)
        # Backend de persistência:
        #  - desktop/dev: arquivo editável data/pomodoro.json (self.cs=None);
        #  - mobile: client_storage (definido em main(), pois o APK é só-leitura).
        self.cs = None
        self.data_file = store.DATA_FILE

    # ---------- persistência ----------
    def load(self):
        if self.cs is not None:
            data = {"settings": _loads(self.cs.get(K_SETTINGS)),
                    "stats": _loads(self.cs.get(K_STATS))}
        else:
            data = store.load(self.data_file)
        if isinstance(data.get("settings"), dict):
            self.settings.update(data["settings"])
        if isinstance(data.get("stats"), dict):
            self.stats = data["stats"]
        self.remaining = D.phase_duration_sec(self.phase, self.settings)

    def _persist(self):
        if self.cs is not None:
            try:
                self.cs.set(K_SETTINGS, json.dumps(self.settings))
                self.cs.set(K_STATS, json.dumps(self.stats))
            except Exception:
                pass
        else:
            try:
                store.save({"settings": self.settings, "stats": self.stats}, self.data_file)
            except OSError:
                pass  # disco cheio / permissão: não derruba o app

    # Nomes mantidos pelos pontos de chamada; ambos gravam o documento inteiro.
    def save_settings(self):
        self._persist()

    def save_stats(self):
        self._persist()

    # ---------- ciclo ----------
    def duration(self) -> int:
        return D.phase_duration_sec(self.phase, self.settings)

    def _advance(self):
        if self.phase == D.FOCUS:
            self.completed_focus += 1
        self.phase = D.next_phase(self.phase, self.completed_focus, self.settings)
        self.remaining = self.duration()

    def ticker(self):
        reported = False
        while True:
            time.sleep(1)
            if not self.running:
                continue
            try:
                if self.phase == D.FOCUS:
                    k = D.date_key()
                    self.stats[k] = self.stats.get(k, 0) + 1
                    self._dirty += 1
                self.remaining -= 1
                if self.remaining <= 0:
                    self._advance()
                    self.save_stats()
                    self._dirty = 0
                elif self._dirty >= 15:
                    self.save_stats()
                    self._dirty = 0
                if self.view == 0:
                    self.refresh_timer()
            except Exception:
                if not reported:
                    import traceback
                    print("ERRO NO TICK DO RELOGIO:")
                    traceback.print_exc()
                    reported = True

    # ---------- ações ----------
    def toggle(self, e=None):
        self.running = not self.running
        if not self.running:
            self.save_stats()
        self.refresh_timer()

    def reset(self, e=None):
        self.running = False
        self.remaining = self.duration()
        self.refresh_timer()

    def skip(self, e=None):
        self._advance()
        self.refresh_timer()

    def _apply_setting(self, key, delta, lo, hi):
        self.settings[key] = max(lo, min(hi, self.settings[key] + delta))
        if not self.running:
            self.remaining = self.duration()
        self.render()
        self.save_settings()

    def _mk(self, key, delta, lo, hi):
        def handler(e):
            self._apply_setting(key, delta, lo, hi)
        return handler

    # ---------- navegação / render ----------
    def on_nav(self, e):
        self.view = e.control.selected_index
        self.render()

    def render(self):
        self.body.content = [self.build_timer, self.build_stats, self.build_settings][self.view]()
        self.page.update()

    # ---------- TIMER ----------
    def build_timer(self):
        meta = D.PHASE_META[self.phase]
        self.ring = ft.ProgressRing(
            value=1 - self.remaining / self.duration(),
            width=240, height=240, stroke_width=14, color=meta[1], bgcolor=SURFACE2,
        )
        self.time_text = ft.Text(D.fmt_clock(self.remaining), size=58, weight=ft.FontWeight.W_300, color=TEXT)
        ring = ft.Stack(
            [self.ring, ft.Container(content=self.time_text, alignment=ft.alignment.center, width=240, height=240)],
            width=240, height=240,
        )

        self.phase_dot = ft.Container(width=8, height=8, border_radius=4, bgcolor=meta[1])
        self.phase_label = ft.Text(meta[0], size=13, weight=ft.FontWeight.BOLD, color=TEXT)
        pill = ft.Container(
            content=ft.Row([self.phase_dot, self.phase_label], spacing=8, tight=True),
            padding=ft.padding.symmetric(6, 14), border_radius=999,
            bgcolor=SURFACE, border=ft.border.all(1, BORDER),
        )

        self.cycle_row = ft.Row(self._cycle_dots(), spacing=8, alignment=ft.MainAxisAlignment.CENTER)

        self.toggle_btn = ft.FilledButton(
            content=self._toggle_content(),
            on_click=self.toggle,
            style=ft.ButtonStyle(bgcolor=meta[1], color="#06101f",
                                 shape=ft.RoundedRectangleBorder(radius=14),
                                 padding=ft.padding.symmetric(14, 26)),
        )
        controls = ft.Row(
            [
                ft.IconButton("refresh", on_click=self.reset, icon_color=TEXT, tooltip="Reiniciar",
                              style=ft.ButtonStyle(bgcolor=SURFACE, shape=ft.RoundedRectangleBorder(radius=14))),
                self.toggle_btn,
                ft.IconButton("skip_next", on_click=self.skip, icon_color=TEXT, tooltip="Pular",
                              style=ft.ButtonStyle(bgcolor=SURFACE, shape=ft.RoundedRectangleBorder(radius=14))),
            ],
            spacing=12, alignment=ft.MainAxisAlignment.CENTER,
        )

        goal_sec = self.settings["dailyGoalMin"] * 60
        today = self.stats.get(D.date_key(), 0)
        self.goal_val = ft.Text(D.fmt_duration(today), size=18, weight=ft.FontWeight.BOLD, color=TEXT)
        self.goal_bar = ft.ProgressBar(value=min(1, today / goal_sec), color=meta[1], bgcolor=SURFACE2,
                                       bar_height=10)
        goal_card = card(ft.Column([
            ft.Row([self.goal_val, ft.Text(f"meta {D.fmt_duration(goal_sec)}", size=13, color=DIM)],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            self.goal_bar,
        ], spacing=10))

        return ft.Column(
            [
                ft.Container(expand=True, content=ft.Column(
                    [pill, ring, self.cycle_row, ft.Container(height=8), controls],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER, spacing=22,
                )),
                goal_card,
            ],
            expand=True, spacing=16,
        )

    def _toggle_content(self):
        # Ícone + texto dentro de content (não usar icon= junto com content no FilledButton).
        name = "pause" if self.running else "play_arrow"
        label = "Pausar" if self.running else "Iniciar"
        return ft.Row(
            [ft.Icon(name, size=18, color="#06101f"),
             ft.Text(label, weight=ft.FontWeight.BOLD, color="#06101f")],
            spacing=8, tight=True, alignment=ft.MainAxisAlignment.CENTER,
        )

    def _cycle_dots(self):
        n = self.settings["cyclesUntilLong"]
        in_round = self.completed_focus % n
        done = in_round if self.phase == D.FOCUS else (in_round or (n if self.completed_focus else 0))
        dots = []
        for i in range(n):
            on = i < done
            dots.append(ft.Container(width=9, height=9, border_radius=5,
                                     bgcolor=D.PHASE_META[D.FOCUS][1] if on else SURFACE2,
                                     border=ft.border.all(1, BORDER if not on else D.PHASE_META[D.FOCUS][1])))
        return dots

    def refresh_timer(self):
        meta = D.PHASE_META[self.phase]
        self.ring.value = 1 - self.remaining / self.duration()
        self.ring.color = meta[1]
        self.time_text.value = D.fmt_clock(self.remaining)
        self.phase_dot.bgcolor = meta[1]
        self.phase_label.value = meta[0]
        self.cycle_row.controls = self._cycle_dots()
        self.toggle_btn.content = self._toggle_content()
        self.toggle_btn.style.bgcolor = meta[1]
        goal_sec = self.settings["dailyGoalMin"] * 60
        today = self.stats.get(D.date_key(), 0)
        self.goal_val.value = D.fmt_duration(today)
        self.goal_bar.value = min(1, today / goal_sec)
        self.goal_bar.color = meta[1]
        self.page.update()

    # ---------- STATS ----------
    def build_stats(self):
        goal_sec = self.settings["dailyGoalMin"] * 60
        today = self.stats.get(D.date_key(), 0)
        week7 = sum(self.stats.get(D.date_key(date.today() - timedelta(days=i)), 0) for i in range(7))

        summary = card(ft.Row([
            stat_tile(D.fmt_duration(today), f"Hoje · meta {D.fmt_duration(goal_sec)}"),
            stat_tile(D.fmt_duration(week7), "Últimos 7 dias"),
            stat_tile(f"{self._streak(goal_sec)} d", "Sequência na meta"),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

        seg = ft.Container(
            content=ft.Row([self._seg_btn(v) for v in ("semana", "mês", "ano")], spacing=4),
            bgcolor=SURFACE2, border_radius=12, padding=4,
        )
        chart = self._chart(goal_sec)
        return ft.Column([
            ft.Text("Estatísticas", size=22, weight=ft.FontWeight.BOLD, color=TEXT),
            ft.Text("Seu tempo de foco ao longo do tempo.", size=14, color=DIM),
            ft.Container(height=8),
            summary,
            card(ft.Column([seg, chart], spacing=16)),
        ], scroll=ft.ScrollMode.AUTO, spacing=12, expand=True)

    def _seg_btn(self, v):
        active = self.stats_view == v

        def pick(e):
            self.stats_view = v
            self.render()

        return ft.Container(
            content=ft.Text(v.capitalize(), size=14, weight=ft.FontWeight.BOLD,
                            color="#06101f" if active else DIM, text_align=ft.TextAlign.CENTER),
            on_click=pick, expand=True, padding=ft.padding.symmetric(9, 0),
            border_radius=9, bgcolor=D.PHASE_META[D.FOCUS][1] if active else None,
        )

    def _chart(self, goal_sec):
        if self.stats_view == "ano":
            return self._heatmap(goal_sec)
        if self.stats_view == "semana":
            days = [date.today() - timedelta(days=i) for i in range(6, -1, -1)]
            # Rótulo = inicial do dia (Dom→Sáb): weekday() Seg=0..Dom=6, desloca p/ domingo-primeiro.
            data = [("DSTQQSS"[(d.weekday() + 1) % 7], self.stats.get(D.date_key(d), 0)) for d in days]
        else:  # mês
            first = date.today().replace(day=1)
            nxt = (first + timedelta(days=32)).replace(day=1)
            ndays = (nxt - first).days
            data = []
            for i in range(ndays):
                d = first + timedelta(days=i)
                lbl = str(d.day) if d.day % 5 == 1 else ""
                data.append((lbl, self.stats.get(D.date_key(d), 0)))
        return self._bars(data, goal_sec)

    def _bars(self, data, goal_sec):
        maxv = max([goal_sec] + [s for _, s in data] + [1])
        cols = []
        for label, sec in data:
            h = max(3, sec / maxv * 120)
            met = sec >= goal_sec and sec > 0
            cols.append(ft.Column([
                ft.Container(expand=True),
                ft.Container(height=h, bgcolor=D.PHASE_META[D.SHORT][1] if met else D.PHASE_META[D.FOCUS][1],
                             border_radius=5, tooltip=f"{label or ''} {D.fmt_duration(sec)}".strip()),
                ft.Text(label, size=9, color=MUTED, text_align=ft.TextAlign.CENTER),
            ], expand=True, spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        return ft.Container(
            height=150,
            content=ft.Row(cols, spacing=4, vertical_alignment=ft.CrossAxisAlignment.END),
        )

    def _heatmap(self, goal_sec):
        year = date.today().year
        start, nweeks, month_labels = D.heatmap_weeks(year)
        weeks = []
        cur = start
        for _ in range(nweeks):
            col = []
            for _ in range(7):
                if cur.year == year:
                    sec = self.stats.get(D.date_key(cur), 0)
                    c = D.HEAT[D.level_for(sec, goal_sec)]
                    col.append(ft.Container(width=12, height=12, border_radius=3, bgcolor=c,
                                            tooltip=f"{D.date_key(cur)}: {D.fmt_duration(sec)}"))
                else:
                    col.append(ft.Container(width=12, height=12, border_radius=3, bgcolor="transparent"))
                cur += timedelta(days=1)
            weeks.append(ft.Column(col, spacing=3))

        PITCH = 15  # 12 (célula) + 3 (spacing do Row) — passo entre colunas/semanas
        total_w = nweeks * PITCH
        # Faixa de meses: rótulos posicionados sobre a coluna da 1ª semana de cada mês.
        labels = ft.Stack(
            [ft.Container(left=i * PITCH, top=0,
                          content=ft.Text(m, size=10, color=MUTED, no_wrap=True))
             for i, m in month_labels.items()],
            width=total_w, height=14,
        )
        grid = ft.Row(weeks, spacing=3)
        board = ft.Row([ft.Column([labels, grid], spacing=4, width=total_w)],
                       scroll=ft.ScrollMode.AUTO)
        legend = ft.Row(
            [ft.Text("Menos", size=11, color=MUTED)]
            + [ft.Container(width=12, height=12, border_radius=3, bgcolor=c) for c in D.HEAT]
            + [ft.Text("Mais", size=11, color=MUTED)],
            spacing=4, alignment=ft.MainAxisAlignment.END,
        )
        return ft.Column([board, legend], spacing=10)

    def _streak(self, goal_sec):
        s = 0
        d = date.today()
        if self.stats.get(D.date_key(d), 0) < goal_sec:
            d -= timedelta(days=1)
        while self.stats.get(D.date_key(d), 0) >= goal_sec:
            s += 1
            d -= timedelta(days=1)
        return s

    # ---------- SETTINGS ----------
    def build_settings(self):
        fields = [
            ("focusMin", "Concentração", "Duração do foco", 5, 90, 5, "min"),
            ("shortBreakMin", "Intervalo", "Pausa curta", 1, 30, 1, "min"),
            ("longBreakMin", "Intervalo longo", "Pausa longa", 5, 45, 5, "min"),
            ("cyclesUntilLong", "Ciclos p/ longo", "Focos até o intervalo longo", 2, 8, 1, ""),
            ("dailyGoalMin", "Meta diária", "Tempo de foco por dia", 30, 600, 15, "goal"),
        ]
        rows = []
        for i, (key, label, hint, lo, hi, step, unit) in enumerate(fields):
            v = self.settings[key]
            show = D.fmt_duration(v * 60) if unit == "goal" else f"{v}{' ' + unit if unit else ''}"
            stepper = ft.Container(
                content=ft.Row([
                    ft.IconButton("remove", icon_size=18, icon_color=TEXT,
                                  on_click=self._mk(key, -step, lo, hi)),
                    ft.Text(show, size=15, weight=ft.FontWeight.BOLD, color=TEXT, width=66, text_align=ft.TextAlign.CENTER),
                    ft.IconButton("add", icon_size=18, icon_color=TEXT,
                                  on_click=self._mk(key, step, lo, hi)),
                ], spacing=0, tight=True),
                bgcolor=SURFACE2, border_radius=12, padding=4,
            )
            rows.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(label, size=15, color=TEXT),
                        ft.Text(hint, size=12, color=MUTED),
                    ], spacing=2),
                    stepper,
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=ft.padding.symmetric(14, 0),
                border=ft.border.only(bottom=ft.border.BorderSide(1, BORDER)) if i < len(fields) - 1 else None,
            ))
        return ft.Column([
            ft.Text("Configurações", size=22, weight=ft.FontWeight.BOLD, color=TEXT),
            ft.Text("Ajuste o seu ciclo de Pomodoro.", size=14, color=DIM),
            ft.Container(height=8),
            card(ft.Column(rows, spacing=0)),
        ], scroll=ft.ScrollMode.AUTO, spacing=12, expand=True)


def card(content):
    return ft.Container(content=content, bgcolor=SURFACE, border=ft.border.all(1, BORDER),
                        border_radius=20, padding=18)


def stat_tile(n, label):
    return ft.Column([
        ft.Text(n, size=24, weight=ft.FontWeight.BOLD, color=TEXT),
        ft.Text(label, size=12, color=MUTED),
    ], spacing=2, expand=True)


def main(page: ft.Page):
    page.title = "Pomodoro Foco"
    page.bgcolor = BG
    page.padding = ft.padding.only(left=20, right=20, top=28, bottom=12)
    page.theme_mode = ft.ThemeMode.DARK
    try:
        page.window_width = 420
        page.window_height = 880
    except Exception:
        pass

    app = PomodoroApp(page)
    if page.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS):
        app.cs = page.client_storage  # mobile: data/ não é gravável no APK
    app.load()

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=app.on_nav,
        bgcolor=SURFACE,
        indicator_color=SURFACE2,
        destinations=[
            ft.NavigationDestination(icon="timer", label="Foco"),
            ft.NavigationDestination(icon="bar_chart", label="Estatísticas"),
            ft.NavigationDestination(icon="settings", label="Config"),
        ],
    )
    page.add(app.body)
    app.render()
    threading.Thread(target=app.ticker, daemon=True).start()
