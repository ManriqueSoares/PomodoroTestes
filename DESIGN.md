# Pomodoro App — Design System & Domínio

Direção única compartilhada pelas duas implementações (Flet + React/PWA).
Modo **Operate** (ferramenta): precisão e consistência > decoração. Tema **escuro**
(combina com o foco noturno e com a referência do heatmap estilo GitHub).

## 1. Modelo de domínio (estado do Pomodoro)

Fases: `focus` (concentração), `short` (intervalo), `long` (intervalo longo).

| Campo (settings)   | Significado                                                        | Padrão |
| ------------------ | ----------------------------------------------------------------- | ------ |
| `focusMin`         | Duração da concentração (min)                                      | 25     |
| `shortBreakMin`    | Duração do intervalo curto (min)                                  | 5      |
| `longBreakMin`     | Duração do intervalo longo (min)                                  | 15     |
| `cyclesUntilLong`  | Nº de focos concluídos para liberar o intervalo longo             | 4      |
| `dailyGoalMin`     | Meta diária de tempo em foco (min)                                | 180    |

Transições:
- `focus` termina → `completedFocus += 1`; se `completedFocus % cyclesUntilLong == 0` → `long`, senão `short`.
- `short`/`long` termina → `focus`.
- Cada segundo em `focus` (rodando) soma 1s ao total do dia.

Persistência: `settings` + `stats` (mapa `AAAA-MM-DD → segundos de foco`).
Web: `localStorage`. Flet: `client_storage`.

## 2. Telas (do mockup Excalidraw)

1. **Foco** — anel de progresso com o tempo central, rótulo da fase, pontos do ciclo,
   meta diária + progresso de hoje, botões Iniciar/Pausar · Reiniciar · Pular.
2. **Estatísticas** — resumo hoje × meta; segmentado **Semana | Mês | Ano**
   (barras 7 dias / barras do mês / heatmap anual azul).
3. **Configurações** — os 5 campos acima.

## 3. Tokens visuais

| Token            | Hex        | Uso                         |
| ---------------- | ---------- | --------------------------- |
| `bg`             | `#0B1017`  | fundo do app                |
| `surface`        | `#141B26`  | cartões                     |
| `surface-2`      | `#1C2432`  | campos, trilhos             |
| `border`         | `#263141`  | linhas finas                |
| `text`           | `#E6EDF3`  | texto primário              |
| `text-dim`       | `#9BA8B9`  | secundário                  |
| `text-muted`     | `#5E6B7E`  | rótulos, eixos              |
| `focus` (azul)   | `#4C8DFF`  | fase foco / acento primário |
| `short` (verde)  | `#2BD4A8`  | intervalo curto             |
| `long` (violeta) | `#8B7CF6`  | intervalo longo             |

Raio: 20 (cartões), 14 (botões), pill (tabs). Escala de espaço: 4/8/12/16/20/24/32.
Fonte: `system-ui`; números com `tabular-nums`; timer ~72px peso 300.

## 4. Heatmap — rampa azul sequencial (dataviz)

Hue único; escuro = 0, mais azul/claro = perto da meta.
Nível pela razão `segundos / metaDiária`: 0 (=0), 1 (<33%), 2 (<66%), 3 (<100%), 4 (≥meta).

| Nível | Hex        |
| ----- | ---------- |
| 0     | `#19212E`  |
| 1     | `#173A5A`  |
| 2     | `#1E5E96`  |
| 3     | `#2E84CE`  |
| 4     | `#57A6F0`  |

Rampa de 1 hue (sequencial) — não exige o validador categórico do dataviz; contraste
dos níveis sobre `bg` conferido visualmente. Identidade nunca por cor sozinha:
legenda "Menos → Mais" e tooltip com data + minutos.

## 5. Fora de escopo (ponytail — pulado de propósito)

Som/vibração, notificações push, contagem em segundo plano com app fechado,
login/sincronização, tema claro, i18n além de pt-BR, ícones PNG de loja (uso SVG).
