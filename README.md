# Pomodoro Foco — app mobile (duas versões)

App de Pomodoro desenhado no mockup `Excalidraw/Pomodoro APP.md`, implementado em
**duas** stacks com a **mesma direção visual e o mesmo modelo de domínio**
(ver [`DESIGN.md`](DESIGN.md)).

| Versão | Stack | Pasta | Como rodar |
| --- | --- | --- | --- |
| 1 | **Flet** (Python) | [`flet/`](flet/) | `pip install -r requirements-dev.txt` → `flet run main.py` · mobile: `flet build apk` |
| 2 | **React + Vite** (PWA) | [`web/`](web/) | `npm install` → `npm run dev` |

## Funcionalidades (das 3 telas do mockup)

- **Foco:** anel de progresso, fases foco / intervalo / intervalo longo com ciclos,
  meta diária + progresso de hoje, iniciar/pausar · reiniciar · pular.
- **Estatísticas:** resumo (hoje, 7 dias, sequência), e **Semana / Mês / Ano** —
  barras por dia e **heatmap anual estilo GitHub em escala azul** (apagado = 0 h de
  foco, mais azul conforme se aproxima da meta).
- **Configurações:** tempo de concentração, intervalo, intervalo longo, nº de ciclos
  até o intervalo longo e meta diária. Tudo persistido localmente.

## Decisões

- Tema **escuro** único (modo *Operate*): combina com foco noturno e com a referência
  do heatmap. Paleta e tokens em `DESIGN.md`.
- Domínio idêntico nos dois apps: `flet/app/core/domain.py` ↔ `web/src/domain.js`.
- Skills aplicadas (enxuto): **impeccable** (direção de UI), **dataviz** (rampa azul
  do heatmap + specs de gráfico), **prototype**/**domain-modeling** (modelo de estados
  e glossário no `DESIGN.md`). Modo **ponytail**: menor código que resolve, sem
  pipeline multi-agente.

## Fora de escopo (pulado de propósito)

Som/vibração, notificações, contagem em segundo plano com app fechado, login/sync,
tema claro, i18n além de pt-BR. Ver seção 5 do `DESIGN.md`.
