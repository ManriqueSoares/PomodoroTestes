# Pomodoro Foco (Flet) — Notas de projeto (LER ANTES DE QUALQUER ALTERAÇÃO)

> Memória viva do app Flet. **Claude deve ler este arquivo antes de qualquer mudança**
> e **atualizá-lo** ao fim de cada alteração relevante. Idioma do projeto: **português**.

## O que é
App Pomodoro mobile/desktop em Flet (Python). Mesmo modelo de domínio e direção
visual do app React na pasta irmã `../web`. Spec visual completa em `../DESIGN.md`.
Três telas via `NavigationBar`: **Foco** (timer), **Estatísticas** (barras + heatmap),
**Config** (steppers). Persistência por plataforma (ver abaixo).

## Regras de trabalho (obrigatórias)
1. **Ler este arquivo antes de alterar qualquer coisa.**
2. **Toda função nova de lógica tem teste** em `.tests/` (pytest).
3. **Após qualquer alteração, rodar a suíte inteira e corrigir o que quebrar:**
   `.venv/Scripts/python.exe -m pytest .tests/ -q`
4. Não fazer mudanças grandes sem confirmar. Não inventar dados/fórmulas.
5. Manter a lógica em `core/` **pura, sem importar Flet** (é o que os testes cobrem).

## Estrutura
- `main.py` (RAIZ) — entrada: injeta `app/` no `sys.path`, chama `ui.app.main`, `ft.app(...)`.
  **Fica na raiz porque `flet build` exige `main.py` aqui** (ver `.claude/BUILD-MOBILE.md`).
- `app/core/domain.py` — modelo puro: fases, durações, níveis do heatmap, formatação.
- `app/core/store.py` — persistência em arquivo `data/pomodoro.json` (`load`/`save`, escrita atômica).
- `app/ui/app.py` — `PomodoroApp` (3 telas + timer em thread) e `main(page)`.
- `assets/` (RAIZ) — ícones/splash do build + `assets_dir` de runtime.
- `data/pomodoro.json` — dados de uso **no desktop**: `{"settings": {...}, "stats": {"AAAA-MM-DD": segundos}}`
  (gitignored; editável à mão).
- `.tests/` — testes (injetam `app/` no path, `from core import ...`).
- `.claude/` — `CLAUDE.md`, `BUILD-MOBILE.md` + imagens de referência.

## Persistência (por plataforma — `app/ui/app.py`)
- **Desktop/dev** (`page.platform` = windows/macos/linux): arquivo `data/pomodoro.json`
  via `core/store.py` — legível e editável à mão.
- **Mobile** (android/ios): **`client_storage`** nativo (chaves `pomo.settings`/`pomo.stats`),
  porque o APK instalado é só-leitura — não dá para gravar `data/`. A escolha é feita em
  `main(page)` por `page.platform`; `self.cs` define o backend. **Mexeu em persistência?
  teste os dois caminhos** (`store` tem testes; o `client_storage` só roda no device).

## Ambiente
- Python do projeto: `.venv/Scripts/python.exe`.
- API fixada: **flet 0.24.1** (`requirements.txt`). Versões novas renomearam enums
  (`ft.icons`→`ft.Icons`, `page.window_*`→`page.window.*`) — não atualizar sem ajustar o código.
- **CA corporativa WEG (crítico p/ `pip`):** as variáveis `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`
  do perfil apontam para um `.pem` **apagado** → `pip install` falha. Contorno: apontar para
  o certifi da venv na hora de instalar:
  `CERT=$(.venv/Scripts/python.exe -c "import certifi;print(certifi.where())")`
  `SSL_CERT_FILE="$CERT" REQUESTS_CA_BUNDLE="$CERT" PIP_CERT="$CERT" .venv/Scripts/python.exe -m pip install ...`

## Comandos úteis
- Rodar (desktop): `.venv/Scripts/python.exe main.py`
- Rodar (web): `flet run --web main.py`
- Testar: `.venv/Scripts/python.exe -m pytest .tests/ -q`
- Build Android: `flet build apk` (passos completos em `.claude/BUILD-MOBILE.md`)
- Deps de dev: `pip install -r requirements-dev.txt` (o `requirements.txt` é só runtime)

## Limitações conhecidas
- Timer conta só com o app aberto; fechar o processo zera a fase atual (estatísticas
  de foco já acumuladas ficam salvas no `client_storage`).

## Ligações no cérebro
- Nota-hub: `02-Projetos\Pomodoro Foco (App).md` (registrar decisões no Decision Log de lá).
