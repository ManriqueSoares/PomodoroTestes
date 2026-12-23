# Build mobile (Android / iOS) — Pomodoro Foco (Flet 0.24.1)

Guia para gerar o app instalável a partir deste projeto. **Ler junto com o
`CLAUDE.md`.** Os comandos rodam a partir da pasta `flet/`.

---

## 1. Como o `flet build` enxerga este projeto (importante)

O `flet build` **procura `main.py` na raiz do projeto** (`flet/main.py`) — por isso a
entrada mora aqui, e não em `app/`. Ele empacota a pasta inteira, então **excluímos**
o que não deve ir no app (`.venv`, testes, dados locais, etc.) com `--exclude`.

- **Entrada:** `flet/main.py` → importa `app/ui/app.py::main`.
- **Dependências empacotadas:** `requirements.txt` (só runtime: `flet`). O `serious_python`
  instala esses pacotes dentro do app. **Não** inclua `pytest` aqui (está em
  `requirements-dev.txt`).
- **Ícones/splash:** `flet/assets/` (ver `assets/README.md`).
- **Persistência no celular:** o app detecta `page.platform` e usa o **`client_storage`**
  nativo no Android/iOS (o `data/pomodoro.json` só vale no desktop, pois o APK é só-leitura).

---

## 2. Pré-requisitos (instalar uma vez)

O `flet build` orquestra o **Flutter**; não dá para gerar APK só com Python.

| Ferramenta | Versão | Observação |
| --- | --- | --- |
| **Flutter SDK** | 3.24.x | compatível com Flet 0.24.1; `flutter` no PATH |
| **Android SDK** | API 34 | via Android Studio (ou `cmdline-tools`) |
| **JDK** | 17 | o Gradle do Android exige 17 |
| **Git** | — | o `flet build` baixa um template (cookiecutter) do GitHub |

Checagens rápidas:
```powershell
flutter --version
flutter doctor            # resolva os itens com [x] (Android toolchain, licenças)
flutter doctor --android-licenses   # aceitar as licenças do SDK
```

> **Rede WEG:** o `flet build` baixa o template e pacotes do Flutter/pub **da internet**.
> Atrás do proxy/CA corporativo isso costuma falhar (mesmo problema do `pip`). **Recomendado
> buildar fora da rede da WEG**, ou configurar proxy + `NODE_EXTRA_CA_CERTS`/CA do Flutter.
> iOS (`ipa`) exige **macOS + Xcode** — não dá para gerar no Windows.

---

## 3. Gerar o APK (Android)

Da pasta `flet/`:

```powershell
flet build apk `
  --project pomodoro_foco `
  --product "Pomodoro Foco" `
  --org com.manrique `
  --company "Manrique" `
  --description "Timer Pomodoro com estatisticas de foco" `
  --build-version 1.0.0 `
  --build-number 1 `
  --exclude .venv .tests data .claude build requirements-dev.txt `
  --verbose
```

- Saída: **`build/apk/app-release.apk`** (dentro de `flet/`).
- Instalar no celular: copiar o `.apk` e abrir (permitir "fontes desconhecidas"), ou
  com o cabo: `adb install build/apk/app-release.apk`.

### Variantes
- **`flet build aab`** — bundle `.aab` para publicar na **Play Store**.
- **`flet build ipa`** — iOS (só no macOS + Xcode; precisa de conta Apple Developer p/ instalar).
- **`flet build apk --split-per-abi`** — APKs menores por arquitetura (opcional).

> `--org` + `--project` formam o **application id** (ex.: `com.manrique.pomodoro_foco`).
> Mantenha-os fixos entre versões, senão o Android trata como outro app.

---

## 4. Ícone do app (opcional, recomendado)

Sem ícone, o Flet usa o padrão dele. Para o seu: coloque `assets/icon.png` (1024×1024)
e rode o build de novo. Detalhes em `assets/README.md`.

---

## 5. Checklist antes de cada build

1. `.venv/Scripts/python.exe -m pytest .tests/ -q` → **tudo verde** (regra do projeto).
2. `flet run main.py` abre no desktop sem erro (fumaça rápida).
3. Subir `--build-number` a cada APK novo que for instalar por cima (o Android exige número maior).
4. Conferir que `--exclude` cobre tudo que não deve ir no app.

---

## 6. Problemas comuns

| Sintoma | Causa provável | Saída |
| --- | --- | --- |
| `main.py not found in the root` | entrada fora da raiz | usar `flet/main.py` (já é o caso) |
| build trava baixando template/pub | proxy/CA da WEG | buildar fora da rede corporativa |
| `flutter` não encontrado | PATH | instalar Flutter e abrir novo terminal |
| licença do Android | SDK | `flutter doctor --android-licenses` |
| app abre e fecha no celular | erro de runtime | `adb logcat | findstr python` para ver o traceback |
| estatísticas não salvam no celular | — | esperado só se o `client_storage` falhar; no mobile **não** é o `data/pomodoro.json` |

---

## 7. O que NÃO muda no celular
- O timer conta só com o app em primeiro plano (igual ao desktop); não há serviço em
  segundo plano. Fechar o app zera a fase atual (as estatísticas já salvas ficam).
