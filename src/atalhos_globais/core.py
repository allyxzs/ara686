"""ARA 686 — Atalhos Globais: mapa local de atalhos de teclado.

Cadastra combinações por app/perfil, normaliza a grafia (ctrl+shift+k),
detecta conflitos (duplicado, entre apps e sombra de prefixo em acordes
em sequência), sugere combinações livres próximas e exporta a
configuração em JSON ou texto.

Importante: este agente NÃO captura o teclado de verdade. Ele é um
mapa/planejador: você digita ou clica as combinações e ele confere o
desenho. Nenhuma tecla real é ouvida, registrada ou disparada.
"""
import json
import unicodedata
from collections import Counter
from xml.sax.saxutils import escape

VERSAO = "1.0.0"
DATA_REFERENCIA = "2026-12-15"

MODIFICADORES = ("ctrl", "alt", "shift", "meta")
_ALIASES_MOD = {
    "ctrl": "ctrl", "control": "ctrl", "ctl": "ctrl", "controle": "ctrl",
    "alt": "alt", "opt": "alt", "option": "alt", "opcao": "alt",
    "shift": "shift", "maiusc": "shift",
    "meta": "meta", "cmd": "meta", "command": "meta", "comando": "meta",
    "super": "meta", "win": "meta", "windows": "meta",
}
_ALIASES_TECLA = {
    "esc": "esc", "escape": "esc", "enter": "enter", "return": "enter",
    "space": "space", "espaco": "space", "barra": "space",
    "tab": "tab", "backspace": "backspace", "delete": "delete",
    "del": "delete", "insert": "insert", "home": "home", "end": "end",
    "pageup": "pageup", "pgup": "pageup", "pagedown": "pagedown",
    "pgdn": "pagedown", "up": "up", "cima": "up", "down": "down",
    "baixo": "down", "left": "left", "esquerda": "left",
    "right": "right", "direita": "right", "printscreen": "printscreen",
    "minus": "-", "plus": "+", "comma": ",", "period": ".",
    "slash": "/", "backslash": "\\", "semicolon": ";", "quote": "'",
    "bracketleft": "[", "bracketright": "]", "grave": "`",
}
_TECLAS_NOMEADAS = set(_ALIASES_TECLA.values()) | {f"f{i}" for i in range(1, 13)}
# Fileiras físicas do teclado (para sugestões "vizinhas" e para o gráfico).
FILEIRAS = ("1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm")
_VIZINHAS = {}
for _linha in FILEIRAS:
    for _i, _c in enumerate(_linha):
        _VIZINHAS[_c] = [v for v in (_linha[_i - 1] if _i else "",
                                     _linha[_i + 1] if _i + 1 < len(_linha) else "")
                         if v]


class ErroAtalho(ValueError):
    pass


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))


def normalizar_passo(passo):
    """Um passo do acorde: 'Shift+Ctrl+K' -> 'ctrl+shift+k'."""
    partes = [p.strip() for p in _sem_acento(str(passo)).lower().split("+")]
    partes = [p for p in partes if p]
    if not partes:
        raise ErroAtalho("combinação vazia")
    mods, teclas = [], []
    for parte in partes:
        if parte in _ALIASES_MOD:
            mod = _ALIASES_MOD[parte]
            if mod in mods:
                raise ErroAtalho(f"modificador repetido: {mod}")
            mods.append(mod)
        elif parte in _ALIASES_TECLA:
            teclas.append(_ALIASES_TECLA[parte])
        elif len(parte) == 1 and (parte.isalnum() or parte in "-=,./;'[]`\\"):
            teclas.append(parte)
        elif parte in _TECLAS_NOMEADAS:
            teclas.append(parte)
        else:
            raise ErroAtalho(f"tecla desconhecida: {parte!r}")
    if not teclas:
        raise ErroAtalho("combinação só com modificadores não dispara nada: "
                         + "+".join(partes))
    if len(teclas) > 1:
        raise ErroAtalho("um passo tem uma tecla principal só: "
                         + "+".join(partes))
    ordenados = [m for m in MODIFICADORES if m in mods]
    return "+".join(ordenados + teclas)


def normalizar_combinacao(combinacao):
    """Normaliza combinação ou sequência de acordes.

    'Ctrl+Shift+K' -> 'ctrl+shift+k'; sequência 'ctrl+k ctrl+s' (passos
    separados por espaço ou '>') -> 'ctrl+k ctrl+s'.
    """
    texto = str(combinacao).strip().replace(">", " ")
    if not texto:
        raise ErroAtalho("combinação vazia")
    passos = [normalizar_passo(p) for p in texto.split() if p.strip()]
    if len(passos) > 3:
        raise ErroAtalho("sequência longa demais (máximo 3 passos)")
    return " ".join(passos)


def _passos(combinacao):
    return combinacao.split(" ")


def _eh_prefixo(a, b):
    pa, pb = _passos(a), _passos(b)
    return len(pa) < len(pb) and pb[:len(pa)] == pa


def validar_config(config):
    """Aceita {'atalhos': [...]} ou lista direta; devolve lista normalizada."""
    if isinstance(config, dict):
        itens = config.get("atalhos")
        if itens is None:
            raise ErroAtalho("configuração precisa da chave 'atalhos' (lista)")
    elif isinstance(config, list):
        itens = config
    else:
        raise ErroAtalho("configuração deve ser objeto com 'atalhos' ou lista")
    if not isinstance(itens, list) or not itens:
        raise ErroAtalho("nenhum atalho cadastrado")
    saida = []
    for i, item in enumerate(itens):
        if not isinstance(item, dict):
            raise ErroAtalho(f"atalho #{i + 1} não é um objeto")
        combinacao = item.get("combinacao") or item.get("atalho") or ""
        try:
            normalizada = normalizar_combinacao(combinacao)
        except ErroAtalho as e:
            raise ErroAtalho(f"atalho #{i + 1} ({combinacao!r}): {e}") from e
        saida.append({
            "perfil": str(item.get("perfil") or "geral").strip().lower(),
            "app": str(item.get("app") or "global").strip(),
            "combinacao": normalizada,
            "acao": str(item.get("acao") or "").strip(),
        })
    return saida


def detectar_conflitos(atalhos):
    """Conflitos dentro de cada perfil (perfis são mundos separados)."""
    conflitos = []
    for i, a in enumerate(atalhos):
        for b in atalhos[i + 1:]:
            if a["perfil"] != b["perfil"]:
                continue
            if a["combinacao"] == b["combinacao"]:
                tipo = ("duplicado" if a["app"] == b["app"]
                        else "entre_apps")
                detalhe = (
                    f"{a['combinacao']} cadastrada duas vezes em {a['app']}"
                    if tipo == "duplicado" else
                    f"{a['combinacao']} é de {a['app']} e de {b['app']} — "
                    "o atalho global rouba a tecla do outro app")
                conflitos.append({"tipo": tipo, "perfil": a["perfil"],
                                  "combinacao": a["combinacao"],
                                  "envolvidos": [a, b], "detalhe": detalhe})
            elif _eh_prefixo(a["combinacao"], b["combinacao"]) or \
                    _eh_prefixo(b["combinacao"], a["combinacao"]):
                curta, longa = sorted((a, b),
                                      key=lambda x: len(_passos(x["combinacao"])))
                conflitos.append({
                    "tipo": "sombra_prefixo", "perfil": a["perfil"],
                    "combinacao": curta["combinacao"],
                    "envolvidos": [curta, longa],
                    "detalhe": f"{curta['combinacao']} ({curta['app']}) dispara "
                               f"antes e faz sombra em {longa['combinacao']} "
                               f"({longa['app']}), que nunca é alcançada"})
    ordem = {"duplicado": 0, "entre_apps": 1, "sombra_prefixo": 2}
    conflitos.sort(key=lambda c: (c["perfil"], ordem[c["tipo"]],
                                  c["combinacao"]))
    return conflitos


def sugerir(combinacao, ocupadas, quantidade=5):
    """Combinações livres próximas: tecla vizinha, +shift/alt, troca de mod.

    `ocupadas` é o conjunto já usado no perfil; sugestão não pode ser
    ocupada nem prefixo/sombra de uma ocupada (e vice-versa).
    """
    base = normalizar_combinacao(combinacao)
    ocupadas = {normalizar_combinacao(o) for o in ocupadas}
    primeiro, *resto = _passos(base)
    partes = primeiro.split("+")
    mods, tecla = partes[:-1], partes[-1]
    candidatas = []

    def propor(novos_mods, nova_tecla):
        passo = "+".join([m for m in MODIFICADORES if m in novos_mods]
                         + [nova_tecla])
        candidatas.append(" ".join([passo] + resto))

    for vizinha in _VIZINHAS.get(tecla, []):
        propor(mods, vizinha)
    for extra in ("shift", "alt", "meta"):
        if extra not in mods:
            propor(mods + [extra], tecla)
    for vizinha in _VIZINHAS.get(tecla, []):
        if "shift" not in mods:
            propor(mods + ["shift"], vizinha)
    if "ctrl" in mods and "alt" not in mods:
        propor([m for m in mods if m != "ctrl"] + ["alt"], tecla)
    if tecla.isalpha():
        for letra in "abcdefghijklmnopqrstuvwxyz":
            if letra != tecla:
                propor(mods, letra)

    livres = []
    for cand in candidatas:
        if cand == base or cand in livres or cand in ocupadas:
            continue
        if any(_eh_prefixo(cand, o) or _eh_prefixo(o, cand)
               for o in ocupadas):
            continue
        livres.append(cand)
        if len(livres) >= quantidade:
            break
    return livres


def analisar(config):
    atalhos = validar_config(config)
    conflitos = detectar_conflitos(atalhos)
    ocupadas_por_perfil = {}
    for a in atalhos:
        ocupadas_por_perfil.setdefault(a["perfil"], set()).add(a["combinacao"])
    for conflito in conflitos:
        conflito["sugestoes"] = sugerir(
            conflito["combinacao"],
            ocupadas_por_perfil[conflito["perfil"]])
    por_perfil = Counter(a["perfil"] for a in atalhos)
    por_app = Counter(a["app"] for a in atalhos)
    modificadores = Counter()
    for a in atalhos:
        for passo in _passos(a["combinacao"]):
            for parte in passo.split("+")[:-1]:
                modificadores[parte] += 1
    return {
        "data_referencia": DATA_REFERENCIA,
        "total_atalhos": len(atalhos),
        "perfis": sorted(por_perfil),
        "por_perfil": dict(sorted(por_perfil.items())),
        "por_app": dict(sorted(por_app.items())),
        "modificadores": {m: modificadores.get(m, 0) for m in MODIFICADORES},
        "atalhos": sorted(atalhos, key=lambda a: (a["perfil"], a["app"],
                                                  a["combinacao"])),
        "conflitos": conflitos,
        "total_conflitos": len(conflitos),
        "aviso": "mapa local: nenhum teclado real é capturado ou disparado",
    }


def exportar_json(config):
    """Configuração normalizada e ordenada, pronta para guardar/versionar."""
    atalhos = validar_config(config)
    atalhos.sort(key=lambda a: (a["perfil"], a["app"], a["combinacao"]))
    return json.dumps({"agente": "ara686", "versao": VERSAO,
                       "atalhos": atalhos},
                      ensure_ascii=False, indent=2) + "\n"


def exportar_texto(config):
    """Folha de cola (cheat sheet) em texto, agrupada por perfil e app."""
    atalhos = validar_config(config)
    linhas = ["ARA 686 · Atalhos Globais — folha de cola",
              "(mapa local; nenhum teclado real é capturado)", ""]
    for perfil in sorted({a["perfil"] for a in atalhos}):
        linhas.append(f"== Perfil: {perfil} ==")
        do_perfil = [a for a in atalhos if a["perfil"] == perfil]
        for app in sorted({a["app"] for a in do_perfil}):
            linhas.append(f"[{app}]")
            for a in sorted((x for x in do_perfil if x["app"] == app),
                            key=lambda x: x["combinacao"]):
                linhas.append(f"  {a['combinacao']:<22} {a['acao']}")
        linhas.append("")
    return "\n".join(linhas).rstrip() + "\n"


CONFIG_DEMO = {"atalhos": [
    {"perfil": "trabalho", "app": "Editor", "combinacao": "Ctrl+Shift+K",
     "acao": "paleta de comandos do fluxo de revisão"},
    {"perfil": "trabalho", "app": "Terminal", "combinacao": "ctrl+shift+k",
     "acao": "limpar e rodar os testes"},
    {"perfil": "trabalho", "app": "Editor", "combinacao": "ctrl+k",
     "acao": "abrir o menu de acordes"},
    {"perfil": "trabalho", "app": "Editor", "combinacao": "ctrl+k ctrl+s",
     "acao": "salvar todos os arquivos do fluxo"},
    {"perfil": "trabalho", "app": "Navegador", "combinacao": "alt+tab",
     "acao": "alternar para a documentação"},
    {"perfil": "trabalho", "app": "Terminal", "combinacao": "ctrl+alt+t",
     "acao": "novo terminal do projeto"},
    {"perfil": "trabalho", "app": "Terminal", "combinacao": "Control+Alt+T",
     "acao": "novo terminal (cadastro repetido)"},
    {"perfil": "jogo", "app": "Jogo", "combinacao": "ctrl+shift+k",
     "acao": "abrir o inventário (outro perfil: não conflita)"},
    {"perfil": "jogo", "app": "Captura", "combinacao": "shift+f9",
     "acao": "gravar o clipe do momento"},
    {"perfil": "criacao", "app": "Desenho", "combinacao": "meta+shift+s",
     "acao": "exportar a arte do fluxo"},
]}


def demo():
    resultado = analisar(CONFIG_DEMO)
    resultado["simulacao"] = ("demonstração offline com dados fictícios "
                              "fixos; nenhum teclado real é capturado")
    return resultado


def _uso_por_tecla():
    uso, em_conflito = Counter(), set()
    resultado = demo()
    for a in resultado["atalhos"]:
        for passo in _passos(a["combinacao"]):
            uso[passo.split("+")[-1]] += 1
    for c in resultado["conflitos"]:
        for passo in _passos(c["combinacao"]):
            em_conflito.add(passo.split("+")[-1])
    return uso, em_conflito


def grafico_svg():
    """Teclado da demo: tecla mais usada, mais escura; conflito com aro."""
    uso, em_conflito = _uso_por_tecla()
    largura, altura = 820, 400
    cores = ["#f3ead8", "#e8cf9e", "#d9a441", "#b97a1e"]
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#2b2620"/>',
        '<text x="36" y="48" font-family="monospace" font-size="24" '
        'fill="#f3ead8">ARA 686 · mapa de calor das teclas (demo)</text>',
        '<text x="36" y="74" font-family="monospace" font-size="13" '
        'fill="#c9b896">quanto mais escura a keycap, mais atalhos a usam; '
        'aro vermelho = tecla em conflito</text>',
    ]
    x0, y0, passo, tam = 52, 104, 72, 62
    for linha_i, linha in enumerate(FILEIRAS):
        for col_i, tecla in enumerate(linha):
            x = x0 + col_i * passo + linha_i * 18
            y = y0 + linha_i * passo
            n = uso.get(tecla, 0)
            cor = cores[min(n, 3)]
            aro = (' stroke="#c0392b" stroke-width="5"'
                   if tecla in em_conflito else ' stroke="#171310" stroke-width="2"')
            partes.append(f'<rect x="{x}" y="{y + 5}" width="{tam}" '
                          f'height="{tam}" rx="9" fill="#171310"/>')
            partes.append(f'<rect x="{x}" y="{y}" width="{tam}" height="{tam}" '
                          f'rx="9" fill="{cor}"{aro}/>')
            rotulo = tecla.upper()
            partes.append(f'<text x="{x + tam // 2}" y="{y + 30}" '
                          'font-family="monospace" font-size="20" '
                          f'text-anchor="middle" fill="#2b2620">{escape(rotulo)}</text>')
            if n:
                partes.append(f'<text x="{x + tam // 2}" y="{y + 50}" '
                              'font-family="monospace" font-size="12" '
                              f'text-anchor="middle" fill="#5c4a26">{n}×</text>')
    partes.append('<text x="36" y="386" font-family="monospace" font-size="12" '
                  'fill="#c9b896">dados fictícios fixos da demo · '
                  'nenhum teclado real é capturado</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
