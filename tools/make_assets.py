#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) da saída real da demo."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from estudos import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 820, 460
FUNDO, MADEIRA, MADEIRA_ESC, PAPEL, TINTA, VERMELHO, VERDE = (
    (93, 68, 41), (166, 124, 78), (110, 81, 51), (255, 248, 230),
    (61, 44, 24), (179, 64, 46), (46, 111, 94))


def fonte(tamanho, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
                    if negrito else
                    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def cena(demo, virada=0.0, carimbo=False):
    """virada: 0 = frente do cartão, 1 = verso (animação do GIF)."""
    im = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 34), "ARA 523 — Estudos", font=fonte(30, True),
           fill=PAPEL, anchor="mm")
    d.text((W // 2, 64), "o fichário que sabe o dia de rever cada cartão",
           font=fonte(16), fill=(226, 210, 174), anchor="mm")
    # caixa do fichário
    d.rounded_rectangle([70, 108, W - 70, 392], 10, fill=MADEIRA,
                        outline=(62, 44, 26), width=3)
    d.rectangle([70, 108, W - 70, 140], fill=(217, 185, 106))
    d.text((W // 2, 124), "F I C H Á R I O   D E   R E V I S Ã O",
           font=fonte(15, True), fill=(74, 53, 8), anchor="mm")
    # divisórias por tema com contagem de vencidos (dados reais)
    temas = [t for t in demo["resumo"]["por_tema"]]
    x = 92
    for t in temas:
        largura = 16 + len(t["tema"]) * 8
        cor = PAPEL if t["vencidos"] else (232, 217, 184)
        d.rounded_rectangle([x, 146, x + largura, 178], 7, fill=cor,
                            outline=(179, 155, 107), width=2)
        d.text((x + largura // 2, 162), t["tema"], font=fonte(13),
               fill=TINTA, anchor="mm")
        if t["vencidos"]:
            d.ellipse([x + largura - 12, 140, x + largura + 8, 160],
                      fill=VERMELHO)
            d.text((x + largura - 2, 150), str(t["vencidos"]),
                   font=fonte(12, True), fill=(255, 255, 255), anchor="mm")
        x += largura + 8
    # interior escuro + cartão pautado (estreita no meio da virada)
    d.rectangle([90, 184, W - 90, 378], fill=MADEIRA_ESC)
    cx = W // 2
    meia = int(250 * abs(1 - 2 * virada)) + 6
    d.rectangle([cx - meia + 5, 200, cx + meia + 5, 360],
                fill=(40, 28, 16))
    d.rectangle([cx - meia, 194, cx + meia, 354], fill=PAPEL,
                outline=(203, 185, 141), width=2)
    if meia > 90:
        for y in range(224, 354, 26):
            d.line([cx - meia + 8, y, cx + meia - 8, y],
                   fill=(216, 226, 238), width=2)
        primeiro = demo["fila"][0]
        d.text((cx + meia - 14, 208), primeiro["tema"].upper(),
               font=fonte(13, True), fill=VERMELHO, anchor="rm")
        if virada < 0.5:
            d.text((cx, 262), primeiro["frente"], font=fonte(27, True),
                   fill=TINTA, anchor="mm")
            d.text((cx, 312), "clique para virar o cartão",
                   font=fonte(15), fill=(122, 92, 51), anchor="mm")
        else:
            d.text((cx, 262), "Camberra", font=fonte(30, True),
                   fill=VERDE, anchor="mm")
            d.text((cx, 312), "nota 5 → volta em 42 dias (2027-01-26)",
                   font=fonte(15), fill=(122, 92, 51), anchor="mm")
    if carimbo:
        d.rectangle([cx + 96, 292, cx + 238, 332], outline=VERMELHO, width=4)
        d.text((cx + 167, 312), "REVISADO ✓", font=fonte(19, True),
               fill=VERMELHO, anchor="mm")
    # rodapé com números reais da demo
    r, t, p = demo["resumo"], demo["trilha"], demo["pratica"]
    d.text((W // 2, 416),
           f"{r['vencidos_hoje']} cartões vencidos hoje · trilha "
           f"{str(t['progresso_pct']).replace('.', ',')}% · simulado "
           f"{p['acertos']}/{p['questoes']}",
           font=fonte(17, True), fill=PAPEL, anchor="mm")
    d.text((W // 2, 440), "SM-2 de verdade · 100% local · sem conta, sem nuvem",
           font=fonte(14), fill=(216, 198, 156), anchor="mm")
    return im


def main():
    demo = core.demo()
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    cena(demo, virada=0.0).save(os.path.join(raiz, "assets/print.png"))
    quadros = ([cena(demo, 0.0)] * 3
               + [cena(demo, v / 5) for v in range(1, 6)]
               + [cena(demo, 1.0)] * 2
               + [cena(demo, 1.0, carimbo=True)] * 3)
    quadros[0].save(os.path.join(raiz, "assets/demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print(f"print.png e demo.gif gerados ({len(quadros)} quadros)")


if __name__ == "__main__":
    main()
