# Pomodoro Foco — Flet (Python)

Versão 1. Mesmo modelo de domínio e direção visual do app React (ver `../DESIGN.md`).

## Rodar

```bash
cd flet
python -m venv .venv
.venv\Scripts\activate        # Windows (PowerShell/CMD)
pip install -r requirements.txt

flet run main.py              # janela desktop
flet run --web main.py        # no navegador (http://localhost:8550)
```

Android/iOS (opcional, requer toolchain do Flet):

```bash
flet build apk                # gera APK
```

## Arquivos

| Arquivo | Papel |
| --- | --- |
| `domain.py` | modelo do Pomodoro (fases, metas, heatmap) — puro, sem Flet |
| `main.py` | UI e timer (3 telas via `NavigationBar`) |
| `test_domain.py` | auto-checagem do domínio (`python test_domain.py`) |

Persistência via `client_storage` (chaves `pomo.settings`, `pomo.stats`).

## Versão do Flet

O código usa a API do **flet 0.24.1** (fixada em `requirements.txt`). Versões bem
mais novas renomearam enums (`ft.icons`→`ft.Icons`, `page.window_*`→`page.window.*`);
se instalar outra versão, use a fixada ou ajuste esses nomes.

## Limitações conhecidas

- Timer conta com o app aberto; fechar o processo zera a fase atual (as estatísticas
  de foco já acumuladas ficam salvas).
- Heatmap sem rótulos de mês (o React tem); cada célula mostra data+tempo no tooltip.
