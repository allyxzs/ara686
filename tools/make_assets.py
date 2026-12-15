#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) com PIL.

Cena: teclado mecânico retrô sobre mesa de madeira — keycaps grandes
coloridas com relevo, K com aro vermelho de conflito e a keycap
sobressalente sugerida (ctrl+shift+j). No GIF, ctrl → shift → k são
pressionadas em sequência e o selo de conflito aparece.
Dados reais da demo do agente.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from atalhos_globais import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 820, 460

CREME = (243, 234, 216)
MOSTARDA = (217, 164, 65)
SALVIA = (205, 214, 184)
VERMELHO = (192, 57, 43)
VERDE = (46, 125, 107)
TINTA = (43, 38, 32)
CAIXA = (216, 205, 180)


def fonte(tamanho, negrito=True):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf",
             "DejaVuSansMono-Bold.ttf" if negrito else "DejaVuSansMono.ttf"]
    for nome in nomes:
        caminho = "/usr/share/fonts/truetype/dejavu/" + nome
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def keycap(dr, x, y, w, h, rotulo, cor, sombra, pressionada=False,
           aro=None, cor_texto=TINTA, tamanho=17):
    dy = 4 if pressionada else 0
    dr.rounded_rectangle([x, y + 6, x + w, y + h + 6], 9, fill=sombra)
    dr.rounded_rectangle([x, y + dy, x + w, y + h + dy], 9, fill=cor,
                         outline=aro or TINTA, width=4 if aro else 2)
    dr.line([x + 5, y + dy + 4, x + w - 5, y + dy + 4],
            fill=(255, 255, 255), width=2)
    f = fonte(tamanho)
    caixa = dr.textbbox((0, 0), rotulo, font=f)
    dr.text((x + (w - caixa[2]) / 2, y + dy + (h - caixa[3]) / 2 - 2),
            rotulo, font=f, fill=cor_texto)


FILEIRAS = [
    [("ESC", 52, VERMELHO, (124, 33, 21), CREME)]
    + [(c, 52, SALVIA, (139, 151, 116), TINTA) for c in "1234567890"]
    + [("⌫", 66, MOSTARDA, (150, 105, 15), TINTA)],
    [(c, 56, CREME, (169, 154, 120), TINTA) for c in "QWERTYUIOP"]
    + [("TAB", 76, MOSTARDA, (150, 105, 15), TINTA)],
    [(c, 56, CREME, (169, 154, 120), TINTA) for c in "ASDFGHJKL"]
    + [("ENTER", 108, VERDE, (23, 80, 63), CREME)],
    [("SHIFT", 104, MOSTARDA, (150, 105, 15), TINTA)]
    + [(c, 56, CREME, (169, 154, 120), TINTA) for c in "ZXCVBNM"]
    + [("SHIFT", 104, MOSTARDA, (150, 105, 15), TINTA)],
    [("CTRL", 92, MOSTARDA, (150, 105, 15), TINTA),
     ("ALT", 76, MOSTARDA, (150, 105, 15), TINTA),
     ("espaço", 300, (231, 220, 192), (169, 154, 120), (122, 106, 74)),
     ("META", 92, MOSTARDA, (150, 105, 15), TINTA),
     ("ALT", 76, MOSTARDA, (150, 105, 15), TINTA)],
]


def cena(pressionadas=(), selo=False):
    demo = core.demo()
    img = Image.new("RGB", (L, A), (74, 56, 38))
    dr = ImageDraw.Draw(img)
    for x in range(0, L, 122):  # tábuas da mesa
        dr.line([x, 0, x, A], fill=(60, 44, 28), width=4)
    dr.text((34, 20), "ARA 686 · Atalhos Globais", font=fonte(27), fill=CREME)
    dr.text((34, 54), "o mapa dos atalhos que disparam fluxos inteiros",
            font=fonte(14, False), fill=(216, 196, 154))
    # caixa do teclado
    dr.rounded_rectangle([26, 88, L - 26, 392], 22, fill=CAIXA,
                         outline=(23, 19, 16), width=3)
    dr.rounded_rectangle([26, 384, L - 26, 404], 10, fill=(36, 26, 16))
    for px, py in ((40, 102), (L - 56, 102), (40, 362), (L - 56, 362)):
        dr.ellipse([px, py, px + 16, py + 16], fill=(143, 133, 112),
                   outline=(23, 19, 16), width=2)
        dr.line([px + 3, py + 13, px + 13, py + 3], fill=(23, 19, 16), width=2)
    y = 108
    for i, linha in enumerate(FILEIRAS):
        largura = sum(w for _, w, *_ in linha) + 8 * (len(linha) - 1)
        x = (L - largura) / 2 + (14 if i in (2, 3) else 0)
        for rotulo, w, cor, sombra, cor_texto in linha:
            aro = VERMELHO if rotulo == "K" else None
            keycap(dr, x, y, w, 44, rotulo, cor, sombra,
                   pressionada=rotulo in pressionadas, aro=aro,
                   cor_texto=cor_texto,
                   tamanho=17 if len(rotulo) == 1 else 13)
            x += w + 8
        y += 56
    if selo:
        dr.rounded_rectangle([470, 96, 782, 142], 10, fill=(251, 233, 228),
                             outline=VERMELHO, width=3)
        dr.text((486, 104), "ctrl+shift+k: Editor × Terminal!",
                font=fonte(15), fill=(176, 58, 46))
        dr.text((486, 124), "sobressalente livre: ctrl+shift+j",
                font=fonte(13, False), fill=TINTA)
    dr.rounded_rectangle([26, 412, L - 26, 446], 8, fill=CREME,
                         outline=(23, 19, 16), width=2)
    dr.text((40, 421),
            f"demo: {demo['total_atalhos']} atalhos · "
            f"{demo['total_conflitos']} conflitos · trabalho/jogo/criação"
            "  —  não captura teclado real",
            font=fonte(14), fill=TINTA)
    return img


def main():
    assets = os.path.join(RAIZ, "assets")
    os.makedirs(assets, exist_ok=True)
    cena(pressionadas=("CTRL", "SHIFT", "K"), selo=True).save(
        os.path.join(assets, "print.png"))
    quadros = [cena(), cena(("CTRL",)), cena(("CTRL", "SHIFT")),
               cena(("CTRL", "SHIFT", "K")),
               cena(("CTRL", "SHIFT", "K"), selo=True),
               cena(("CTRL", "SHIFT", "K"), selo=True)]
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=650, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
