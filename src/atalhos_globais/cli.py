import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 686 Atalhos Globais — atalhos de teclado que disparam fluxos inteiros.

Uso: ara686 <comando> [opções]

Comandos:
  demo                                   demonstração offline (dados fictícios)
  analisar ARQUIVO.json                  mapa completo: conflitos e sugestões
  conflitos ARQUIVO.json                 só os conflitos encontrados
  sugerir "ctrl+shift+k" ARQUIVO.json [--perfil trabalho]
                                         combinações livres próximas
  exportar ARQUIVO.json [--formato json|texto] [--saida F]
                                         configuração normalizada / folha de cola
  grafico [ARQUIVO]                      gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]                      interface web em 127.0.0.1:6860
  --version / --help

Este agente NÃO captura o teclado de verdade: é um mapa/planejador local.
Você cadastra as combinações e ele confere conflitos antes de você
configurar qualquer app. Nada sai da máquina.
"""


def _ler_config(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara686 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara686 {comando}")
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando in ("analisar", "conflitos"):
            p.add_argument("arquivo")
            a = p.parse_args(resto)
            resultado = core.analisar(_ler_config(a.arquivo))
            if comando == "conflitos":
                resultado = {"conflitos": resultado["conflitos"],
                             "total_conflitos": resultado["total_conflitos"]}
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        elif comando == "sugerir":
            p.add_argument("combinacao")
            p.add_argument("arquivo")
            p.add_argument("--perfil", default="trabalho")
            a = p.parse_args(resto)
            atalhos = core.validar_config(_ler_config(a.arquivo))
            ocupadas = {x["combinacao"] for x in atalhos
                        if x["perfil"] == a.perfil.lower()}
            print(json.dumps({
                "combinacao": core.normalizar_combinacao(a.combinacao),
                "perfil": a.perfil.lower(),
                "sugestoes": core.sugerir(a.combinacao, ocupadas),
            }, ensure_ascii=False, indent=2))
        elif comando == "exportar":
            p.add_argument("arquivo")
            p.add_argument("--formato", choices=("json", "texto"),
                           default="texto")
            p.add_argument("--saida")
            a = p.parse_args(resto)
            config = _ler_config(a.arquivo)
            texto = (core.exportar_json(config) if a.formato == "json"
                     else core.exportar_texto(config))
            if a.saida:
                Path(a.saida).write_text(texto, encoding="utf-8")
                print(f"exportado em {a.saida}")
            else:
                sys.stdout.write(texto)
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=6860)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroAtalho, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
