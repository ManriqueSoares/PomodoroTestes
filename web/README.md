# Pomodoro Foco — Web (React + Vite, PWA)

Versão 2 (escolha livre). App mobile-first instalável. Mesmo modelo de domínio do Flet
(`../DESIGN.md`).

## Rodar

```bash
cd web
npm install
npm run dev        # abre em http://localhost:5173
```

Build de produção (PWA com service worker, pronto para GitHub Pages):

```bash
npm run build      # gera dist/
npm run preview    # serve dist/ localmente
```

No celular: abra a URL no Chrome/Safari → menu → **Adicionar à tela inicial**.
`vite.config.js` usa `base: './'`, então `dist/` funciona em subpasta (ex. GitHub Pages).

## Estrutura

| Arquivo | Papel |
| --- | --- |
| `src/domain.js` | modelo do Pomodoro (fases, metas, heatmap) + persistência `localStorage` |
| `src/usePomodoro.js` | motor do timer (1s), acumula foco em `stats[hoje]` |
| `src/screens/` | Foco, Estatísticas, Configurações |
| `src/components/` | `Ring`, `Bars`, `Heatmap` (SVG/HTML puro) |
| `src/theme.css` | tokens + estilos (tema escuro) |

## Limitações conhecidas

- O timer usa `setInterval(1s)`: se a aba ficar em segundo plano, o navegador
  pode estrangular/pausar a contagem (deriva). Para um pomodoro em primeiro plano é
  adequado; contagem exata em background exigiria timestamps de relógio.
- Ícone PWA é SVG único (sem PNGs de loja).
