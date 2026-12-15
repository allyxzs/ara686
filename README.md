# ARA 686 — Atalhos Globais

![Demonstração do ARA 686](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: keycap K com aro vermelho sobre ctrl e shift">

**Atalhos de teclado que disparam fluxos inteiros — desenhados no mapa
antes de brigar com os seus apps.**

O ARA 686 é o mapa local dos seus atalhos: você cadastra cada combinação
por **app** e por **perfil** (trabalho, jogo, criação…), e ele normaliza a
grafia, aponta os conflitos e sugere combinações livres próximas para
trocar. Ferramenta local e determinística em Python (só biblioteca
padrão): nada é enviado para nuvem nenhuma.

> ⚠️ **Ele não captura teclado de verdade.** É um mapa/planejador: você
> digita as combinações ou clica nas keycaps da interface, e ele confere o
> desenho. Nenhuma tecla real é ouvida, registrada ou disparada — quem
> executa os atalhos continua sendo o seu sistema e os seus apps, depois
> que você configurar neles o mapa que saiu daqui.

## O que ele faz

- **Normalização de combinações** — `Shift+Ctrl+K`, `Control+Option+T` e
  `cmd+shift+s` viram a forma canônica (`ctrl+shift+k`, `ctrl+alt+t`,
  `shift+meta+s`): aliases em português e inglês, ordem fixa de
  modificadores (ctrl → alt → shift → meta), teclas nomeadas (`esc`,
  `enter`, `space`/`espaço`, setas, `f1`–`f12`) e acordes em sequência
  (`ctrl+k ctrl+s`, até 3 passos). Combinação só de modificadores, tecla
  repetida ou desconhecida é erro claro, não chute.
- **Conflitos de verdade, por perfil** — três tipos:
  - **duplicado**: a mesma combinação cadastrada duas vezes no mesmo app;
  - **entre apps**: a mesma combinação em dois apps do perfil — o atalho
    global rouba a tecla do outro;
  - **sombra de prefixo**: `ctrl+k` dispara antes e faz sombra em
    `ctrl+k ctrl+s`, que nunca é alcançada.
  Perfis são mundos separados: `ctrl+shift+k` no trabalho e no jogo não
  conflita.
- **Sugestões de combinações livres próximas** — tecla vizinha na fileira
  física (`k` → `j`/`l`), um modificador a mais, troca de modificador;
  sempre filtradas para não cair em combinação ocupada nem criar sombra
  nova.
- **Exportação** — JSON normalizado e ordenado (para guardar/versionar e
  reimportar) ou folha de cola em texto, agrupada por perfil e app.
- **Interface de teclado mecânico** — caixa retrô parafusada sobre a mesa,
  keycaps grandes coloridas com relevo que afundam ao clique (modificadores
  em mostarda, ESC vermelho, ENTER verde), chave física de perfis, contador
  de uso por tecla e keycaps sobressalentes como sugestões clicáveis.

## Demonstração (valores conferidos)

A demo embutida (dados fictícios fixos, data de referência 2026-12-15,
arquivo em `exemplo/atalhos.json`) cadastra **10 atalhos** em 3 perfis
(trabalho 7, jogo 2, criação 1) e encontra **3 conflitos**, todos no perfil
trabalho:

```console
$ ./bin/ara686 demo
```

- **duplicado** — `ctrl+alt+t` cadastrada duas vezes no Terminal
  (uma como `Control+Alt+T`); sobressalentes: `ctrl+alt+r`, `ctrl+alt+y`…
- **entre apps** — `ctrl+shift+k` é do Editor (paleta do fluxo de revisão)
  e do Terminal (rodar os testes); sobressalentes: `ctrl+shift+j`,
  `ctrl+shift+l`, `ctrl+alt+shift+k`…
- **sombra de prefixo** — `ctrl+k` (menu de acordes) faz sombra em
  `ctrl+k ctrl+s` (salvar tudo); sobressalentes: `ctrl+j`, `ctrl+l`…

O mesmo `ctrl+shift+k` no perfil **jogo** (abrir o inventário) não gera
conflito: perfis não se enxergam. Modificadores mais usados na demo:
ctrl 8×, shift 5×, alt 3×, meta 1×.

![Interface: teclado mecânico com keycaps coloridas e o K em conflito](assets/print.png)

![Gráfico: mapa de calor das teclas da demo](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara686 demo                                   # demonstração offline
./bin/ara686 analisar exemplo/atalhos.json          # mapa + conflitos + sugestões
./bin/ara686 conflitos exemplo/atalhos.json         # só os conflitos
./bin/ara686 sugerir "ctrl+shift+k" exemplo/atalhos.json --perfil trabalho
./bin/ara686 exportar exemplo/atalhos.json                    # folha de cola
./bin/ara686 exportar exemplo/atalhos.json --formato json --saida mapa.json
./bin/ara686 grafico                                # regera assets/grafico.svg
./bin/ara686 serve                                  # http://127.0.0.1:6860
./bin/ara686 --version
```

O arquivo de entrada é um JSON simples:

```json
{"atalhos": [
  {"perfil": "trabalho", "app": "Editor",
   "combinacao": "Ctrl+Shift+K", "acao": "paleta de comandos do fluxo"}
]}
```

## API local

Servidor só em `127.0.0.1:6860`, sem rede externa:

| Rota | O que devolve |
|---|---|
| `GET /` | página do teclado mecânico |
| `GET /api/health` | `{"ok": true, "agente": "ara686", "porta": 6860}` |
| `GET /api/demo` | a demonstração completa em JSON |
| `POST /api/analisar` | corpo `{"atalhos": [...]}` → mapa, conflitos e sugestões |
| `POST /api/sugerir` | corpo `{"combinacao": "...", "perfil": "...", "config": {...}}` |
| `POST /api/exportar` | corpo `{"formato": "json"\|"texto", "config": {...}}` |

## Testes

```bash
make check   # unittest + demo + exemplo + gráfico byte a byte
```

21 testes cobrindo normalização e aliases, os três tipos de conflito,
isolamento entre perfis, sugestões livres sem sombra, exportação
JSON/texto com reimportação, demo e gráfico determinísticos e o servidor
(health, página, demo, analisar, sugerir, exportar) — tudo offline.

## Privacidade

Tudo roda na sua máquina: sem rede, sem CDN, sem telemetria, sem captura
de teclado. O servidor escuta apenas em `127.0.0.1`. Os dados da demo são
fictícios e fixos.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).

---

Família ARA 6xx · Automação & Integrações — agente local e privado.
