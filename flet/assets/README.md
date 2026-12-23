# assets/

Pasta de assets do app. Serve a dois papéis:

1. **Runtime** — `main.py` passa esta pasta como `assets_dir` do Flet; imagens
   referenciadas na UI por `src="..."` saem daqui.
2. **Build mobile/desktop** — o `flet build` lê os **ícones e splash** daqui.
   Coloque (opcionais; sem eles o Flet usa o ícone padrão):

   | Arquivo | Uso |
   | --- | --- |
   | `icon.png` | ícone base (recomendado **1024×1024** PNG) — serve a todas as plataformas |
   | `icon_android.png` | ícone só do Android (sobrepõe o `icon.png`) |
   | `icon_ios.png` | ícone só do iOS |
   | `splash.png` / `splash_dark.png` | tela de abertura (claro/escuro) |

Cor de fundo do splash: flag `--splash-color` / `--splash-dark-color` no `flet build`.
Detalhes do build em [`../.claude/BUILD-MOBILE.md`](../.claude/BUILD-MOBILE.md).
