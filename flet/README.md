# Pomodoro Foco — Flet (Python)

Versão 1. App Pomodoro desktop/mobile. Mesmo modelo de domínio e direção visual do
app React (ver `../DESIGN.md`). Estrutura padronizada com os outros projetos Flet
(`app/{core,ui}`, `.tests/`, `.claude/`) + `main.py` na raiz (exigência do `flet build`).

## Rodar (desktop / web)

```bash
cd flet
python -m venv .venv
.venv\Scripts\activate             # Windows (PowerShell/CMD)
pip install -r requirements-dev.txt   # runtime + pytest (só runtime: requirements.txt)

.venv\Scripts\python.exe main.py   # janela desktop
flet run --web main.py             # no navegador (http://localhost:8550)
```

> **Rede WEG:** se `pip install` falhar com erro de *CA certificate bundle* (variável
> aponta para um `.pem` apagado), aponte para o certifi da venv — ver `.claude/CLAUDE.md`.

## Build mobile (Android / iOS)

```bash
flet build apk                     # gera build/apk/app-release.apk
```

Requer toolchain do Flutter/Android. **Passo a passo completo, pré-requisitos e
armadilhas em [`.claude/BUILD-MOBILE.md`](.claude/BUILD-MOBILE.md).**

## Testes (rodar sempre após mexer no código)

```bash
.venv\Scripts\python.exe -m pytest .tests/ -q
```

A suíte cobre o modelo de domínio (`app/core/domain.py`). **Regra do projeto:** toda
alteração roda a suíte inteira antes de dar por concluída (ver `.claude/CLAUDE.md`).

## Estrutura

| Caminho | Papel |
| --- | --- |
| `main.py` | entrada (raiz): `sys.path` + `ft.app(...)` — exigido pelo `flet build` |
| `app/core/domain.py` | modelo do Pomodoro (fases, metas, heatmap) — puro, sem Flet |
| `app/core/store.py` | persistência em arquivo `data/pomodoro.json` (desktop) |
| `app/ui/app.py` | UI, timer e escolha do backend de persistência |
| `assets/` | ícones/splash do build + assets de runtime |
| `data/pomodoro.json` | **dados de uso no desktop** (editável): `settings` + `stats` por dia |
| `.tests/` | testes do domínio e da persistência (pytest) |
| `.claude/CLAUDE.md` | memória do projeto — **ler antes de qualquer alteração** |
| `.claude/BUILD-MOBILE.md` | guia do build Android/iOS |

## Onde ficam os dados

Depende da plataforma:

- **Desktop:** um JSON legível em **`data/pomodoro.json`** (criado na 1ª gravação) —
  dá para abrir e editar à mão (app fechado). Gitignored (muda a cada uso).
  ```json
  { "settings": { "focusMin": 25, "dailyGoalMin": 135, ... },
    "stats":    { "2026-12-23": 240 } }
  ```
- **Mobile (Android/iOS):** `client_storage` nativo do dispositivo (o APK instalado é
  só-leitura, não grava `data/`). Mesmos dados, sem arquivo editável.

`stats` guarda **segundos de foco por dia** (`AAAA-MM-DD`).

## Versão do Flet

O código usa a API do **flet 0.24.1** (fixada em `requirements.txt`). Versões bem
mais novas renomearam enums (`ft.icons`→`ft.Icons`, `page.window_*`→`page.window.*`);
se instalar outra versão, use a fixada ou ajuste esses nomes.

## Limitações conhecidas

- Timer conta com o app aberto; fechar o processo zera a fase atual (as estatísticas
  de foco já acumuladas ficam salvas).
