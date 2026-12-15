"""Núcleo do ARA 523 Estudos — revisão espaçada SM-2, trilhas e prática.

Tudo local e determinístico: nenhum dado sai da máquina, nenhuma IA ou
integração externa é fingida. O agendamento segue o algoritmo SM-2
(SuperMemo 2), o mesmo da literatura clássica de repetição espaçada:

- nota de 0 a 5 dada pelo estudante ao rever um cartão;
- nota < 3: o cartão volta ao início (repetições = 0, intervalo = 1 dia);
- intervalos de acerto: 1 dia, 6 dias, depois intervalo anterior × EF;
- EF (fator de facilidade) começa em 2,5, é ajustado pela nota e nunca
  cai abaixo de 1,3.
"""
import json
import math
from datetime import date, timedelta

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)
EF_MINIMO = 1.3
EF_INICIAL = 2.5


class ErroEstudos(ValueError):
    pass


def _data(valor):
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroEstudos(f"data inválida (esperado AAAA-MM-DD): {valor!r}")


def novo_cartao(frente, verso, tema, hoje=HOJE_DEMO):
    if not str(frente).strip() or not str(verso).strip():
        raise ErroEstudos("cartão precisa de frente e verso")
    return {
        "frente": str(frente).strip(), "verso": str(verso).strip(),
        "tema": str(tema).strip() or "geral",
        "facilidade": EF_INICIAL, "intervalo_dias": 0, "repeticoes": 0,
        "vencimento": hoje.isoformat(), "revisoes": 0,
    }


def revisar(cartao, nota, hoje=HOJE_DEMO):
    """Aplica uma revisão SM-2 e devolve um cartão novo (não muta o original)."""
    if not isinstance(nota, int) or isinstance(nota, bool) or not 0 <= nota <= 5:
        raise ErroEstudos("nota precisa ser um inteiro de 0 a 5")
    hoje = _data(hoje)
    ef = float(cartao.get("facilidade", EF_INICIAL))
    intervalo = int(cartao.get("intervalo_dias", 0))
    repeticoes = int(cartao.get("repeticoes", 0))
    if nota < 3:
        repeticoes, intervalo = 0, 1
    else:
        if repeticoes == 0:
            intervalo = 1
        elif repeticoes == 1:
            intervalo = 6
        else:
            intervalo = max(1, round(intervalo * ef))
        repeticoes += 1
    ef = max(EF_MINIMO, ef + (0.1 - (5 - nota) * (0.08 + (5 - nota) * 0.02)))
    novo = dict(cartao)
    novo.update({
        "facilidade": round(ef, 4), "intervalo_dias": intervalo,
        "repeticoes": repeticoes,
        "vencimento": (hoje + timedelta(days=intervalo)).isoformat(),
        "revisoes": int(cartao.get("revisoes", 0)) + 1,
        "ultima_nota": nota,
    })
    return novo


def fila_do_dia(cartoes, hoje=HOJE_DEMO):
    """Cartões vencidos até hoje, mais atrasados primeiro (desempate: EF menor)."""
    hoje = _data(hoje)
    vencidos = [c for c in cartoes if _data(c["vencimento"]) <= hoje]
    return sorted(vencidos,
                  key=lambda c: (_data(c["vencimento"]), c["facilidade"],
                                 c["frente"]))


def carga_proximos_dias(cartoes, hoje=HOJE_DEMO, dias=14):
    """Quantos cartões vencem em cada um dos próximos dias (atrasados = hoje)."""
    hoje = _data(hoje)
    carga = []
    for i in range(dias):
        dia = hoje + timedelta(days=i)
        if i == 0:
            n = sum(1 for c in cartoes if _data(c["vencimento"]) <= dia)
        else:
            n = sum(1 for c in cartoes if _data(c["vencimento"]) == dia)
        carga.append({"data": dia.isoformat(), "cartoes": n})
    return carga


def retencao_estimada(cartao, hoje=HOJE_DEMO):
    """Curva de esquecimento simples: 90% de retenção no dia do vencimento.

    R = 0,9 ** (dias desde a última revisão / intervalo). Cartão novo
    (intervalo 0) retorna 1,0 — ainda não houve o que esquecer.
    """
    intervalo = int(cartao.get("intervalo_dias", 0))
    if intervalo <= 0:
        return 1.0
    vencimento = _data(cartao["vencimento"])
    ultima = vencimento - timedelta(days=intervalo)
    dias = max(0, (_data(hoje) - ultima).days)
    return round(0.9 ** (dias / intervalo), 4)


def resumo_cartoes(cartoes, hoje=HOJE_DEMO):
    hoje = _data(hoje)
    por_tema = {}
    for c in cartoes:
        t = por_tema.setdefault(c["tema"], {"tema": c["tema"], "total": 0,
                                            "vencidos": 0})
        t["total"] += 1
        if _data(c["vencimento"]) <= hoje:
            t["vencidos"] += 1
    return {
        "total": len(cartoes),
        "vencidos_hoje": len(fila_do_dia(cartoes, hoje)),
        "novos": sum(1 for c in cartoes if c.get("repeticoes", 0) == 0),
        "facilidade_media": round(
            sum(c["facilidade"] for c in cartoes) / len(cartoes), 3)
        if cartoes else 0.0,
        "por_tema": sorted(por_tema.values(), key=lambda t: t["tema"]),
        "carga_14_dias": carga_proximos_dias(cartoes, hoje),
    }


def analisar_trilha(modulos, ritmo_min_dia, hoje=HOJE_DEMO):
    """Progresso de uma trilha e previsão honesta de conclusão pelo ritmo."""
    if not modulos:
        raise ErroEstudos("trilha precisa de ao menos um módulo")
    if ritmo_min_dia <= 0:
        raise ErroEstudos("ritmo precisa ser positivo (minutos por dia)")
    total = sum(int(m["minutos"]) for m in modulos)
    feito = sum(int(m["minutos"]) for m in modulos if m.get("feito"))
    restantes = total - feito
    dias = math.ceil(restantes / ritmo_min_dia) if restantes else 0
    proximo = next((m["nome"] for m in modulos if not m.get("feito")), None)
    return {
        "modulos": len(modulos),
        "modulos_feitos": sum(1 for m in modulos if m.get("feito")),
        "minutos_total": total, "minutos_feitos": feito,
        "minutos_restantes": restantes,
        "progresso_pct": round(100 * feito / total, 1) if total else 0.0,
        "ritmo_min_dia": ritmo_min_dia,
        "dias_para_concluir": dias,
        "data_prevista": (_data(hoje) + timedelta(days=dias)).isoformat(),
        "proximo_modulo": proximo,
    }


def corrigir_pratica(questoes, respostas):
    """Corrige um simulado: acertos, % por tema e temas fracos (< 70%)."""
    if len(questoes) != len(respostas):
        raise ErroEstudos("respostas precisam ter o mesmo tamanho das questões")
    if not questoes:
        raise ErroEstudos("simulado vazio")
    por_tema, detalhe = {}, []
    for q, r in zip(questoes, respostas):
        certa = int(q["correta"])
        if not 0 <= int(r) < len(q["alternativas"]):
            raise ErroEstudos(f"resposta fora das alternativas: {r}")
        ok = int(r) == certa
        t = por_tema.setdefault(q["tema"], {"tema": q["tema"], "total": 0,
                                            "acertos": 0})
        t["total"] += 1
        t["acertos"] += int(ok)
        detalhe.append({"pergunta": q["pergunta"], "tema": q["tema"],
                        "acertou": ok, "correta": q["alternativas"][certa]})
    temas = []
    for t in sorted(por_tema.values(), key=lambda x: x["tema"]):
        t = dict(t, pct=round(100 * t["acertos"] / t["total"], 1))
        temas.append(t)
    acertos = sum(t["acertos"] for t in temas)
    return {
        "questoes": len(questoes), "acertos": acertos,
        "pct": round(100 * acertos / len(questoes), 1),
        "por_tema": temas,
        "temas_fracos": [t["tema"] for t in temas if t["pct"] < 70],
        "detalhe": detalhe,
    }


def dados_demo():
    """Dados fixos da demo (espelhados em exemplo/*.json)."""
    cartoes = [
        {"frente": "Capital da Austrália?", "verso": "Camberra",
         "tema": "Geografia", "facilidade": 2.6, "intervalo_dias": 16,
         "repeticoes": 3, "vencimento": "2026-12-13", "revisoes": 3},
        {"frente": "Derivada de x³?", "verso": "3x²", "tema": "Matemática",
         "facilidade": 2.5, "intervalo_dias": 6, "repeticoes": 2,
         "vencimento": "2026-12-15", "revisoes": 2},
        {"frente": "Fórmula da fotossíntese (resumo)?",
         "verso": "6CO₂ + 6H₂O → C₆H₁₂O₆ + 6O₂", "tema": "Biologia",
         "facilidade": 2.36, "intervalo_dias": 6, "repeticoes": 2,
         "vencimento": "2026-12-14", "revisoes": 4},
        {"frente": "Past tense de 'to teach'?", "verso": "taught",
         "tema": "Inglês", "facilidade": 2.7, "intervalo_dias": 24,
         "repeticoes": 4, "vencimento": "2026-12-20", "revisoes": 4},
        {"frente": "Ano da Proclamação da República no Brasil?",
         "verso": "1889", "tema": "História", "facilidade": 2.5,
         "intervalo_dias": 1, "repeticoes": 1,
         "vencimento": "2026-12-15", "revisoes": 1},
        {"frente": "Raiz quadrada de 144?", "verso": "12",
         "tema": "Matemática", "facilidade": 2.8, "intervalo_dias": 38,
         "repeticoes": 5, "vencimento": "2027-01-05", "revisoes": 5},
        {"frente": "Organela que produz ATP?", "verso": "Mitocôndria",
         "tema": "Biologia", "facilidade": 2.5, "intervalo_dias": 0,
         "repeticoes": 0, "vencimento": "2026-12-15", "revisoes": 0},
        {"frente": "Rio mais extenso do Brasil?", "verso": "Amazonas",
         "tema": "Geografia", "facilidade": 2.6, "intervalo_dias": 6,
         "repeticoes": 2, "vencimento": "2026-12-18", "revisoes": 2},
        {"frente": "Quem escreveu Dom Casmurro?", "verso": "Machado de Assis",
         "tema": "Literatura", "facilidade": 2.5, "intervalo_dias": 0,
         "repeticoes": 0, "vencimento": "2026-12-16", "revisoes": 0},
        {"frente": "Símbolo químico do ouro?", "verso": "Au",
         "tema": "Química", "facilidade": 2.36, "intervalo_dias": 15,
         "repeticoes": 3, "vencimento": "2026-12-15", "revisoes": 5},
        {"frente": "Tradução de 'however'?", "verso": "no entanto / porém",
         "tema": "Inglês", "facilidade": 2.5, "intervalo_dias": 6,
         "repeticoes": 2, "vencimento": "2026-12-22", "revisoes": 2},
        {"frente": "Teorema de Pitágoras?", "verso": "a² = b² + c²",
         "tema": "Matemática", "facilidade": 2.6, "intervalo_dias": 16,
         "repeticoes": 3, "vencimento": "2026-12-27", "revisoes": 3},
    ]
    trilha = [
        {"nome": "Citologia: organelas e membrana", "minutos": 90, "feito": True},
        {"nome": "Metabolismo energético", "minutos": 120, "feito": True},
        {"nome": "Genética mendeliana", "minutos": 150, "feito": True},
        {"nome": "Ecologia e ciclos biogeoquímicos", "minutos": 110, "feito": False},
        {"nome": "Evolução e especiação", "minutos": 100, "feito": False},
        {"nome": "Fisiologia humana: sistemas", "minutos": 180, "feito": False},
        {"nome": "Revisão geral + simulado", "minutos": 90, "feito": False},
    ]
    questoes = [
        {"pergunta": "Qual organela produz ATP?", "tema": "Biologia",
         "alternativas": ["Ribossomo", "Mitocôndria", "Lisossomo", "Vacúolo"],
         "correta": 1},
        {"pergunta": "Derivada de x²?", "tema": "Matemática",
         "alternativas": ["x", "2x", "x²/2", "2"], "correta": 1},
        {"pergunta": "Capital da Austrália?", "tema": "Geografia",
         "alternativas": ["Sydney", "Perth", "Camberra", "Melbourne"],
         "correta": 2},
        {"pergunta": "pH de uma solução neutra?", "tema": "Química",
         "alternativas": ["0", "1", "7", "14"], "correta": 2},
        {"pergunta": "Cruzamento Aa × Aa: proporção fenotípica?",
         "tema": "Biologia", "alternativas": ["1:1", "3:1", "9:3:3:1", "1:2:1"],
         "correta": 1},
        {"pergunta": "Log₂ 32 = ?", "tema": "Matemática",
         "alternativas": ["4", "5", "6", "16"], "correta": 1},
        {"pergunta": "Maior bioma brasileiro?", "tema": "Geografia",
         "alternativas": ["Cerrado", "Caatinga", "Amazônia", "Pampa"],
         "correta": 2},
        {"pergunta": "Ligação entre H e O na água?", "tema": "Química",
         "alternativas": ["Iônica", "Covalente", "Metálica", "Van der Waals"],
         "correta": 1},
    ]
    respostas = [1, 1, 0, 2, 1, 0, 2, 3]
    return {"cartoes": cartoes, "trilha": trilha,
            "questoes": questoes, "respostas": respostas}


def demo():
    d = dados_demo()
    fila = fila_do_dia(d["cartoes"])
    notas = [5, 4, 2, 5, 4, 3]  # notas fixas para os cartões da fila
    revisados = [revisar(c, n) for c, n in zip(fila, notas)]
    return {
        "hoje": HOJE_DEMO.isoformat(),
        "resumo": resumo_cartoes(d["cartoes"]),
        "fila": [{"frente": c["frente"], "tema": c["tema"],
                  "vencimento": c["vencimento"],
                  "retencao_estimada": retencao_estimada(c)} for c in fila],
        "revisao_simulada": [
            {"frente": c["frente"], "nota": n,
             "novo_intervalo_dias": r["intervalo_dias"],
             "nova_facilidade": r["facilidade"],
             "proximo_vencimento": r["vencimento"]}
            for c, n, r in zip(fila, notas, revisados)],
        "trilha": analisar_trilha(d["trilha"], ritmo_min_dia=45),
        "pratica": corrigir_pratica(d["questoes"], d["respostas"]),
    }


def grafico_svg():
    """Barras da carga de revisões dos próximos 14 dias (demo). Determinístico."""
    carga = carga_proximos_dias(dados_demo()["cartoes"])
    maior = max(c["cartoes"] for c in carga) or 1
    largura, altura, base, topo = 820, 360, 300, 70
    passo = (largura - 120) / len(carga)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#f3e9d2"/>',
        '<text x="410" y="34" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="22" fill="#4a3520">ARA 523 Estudos — revisões por dia</text>',
        '<text x="410" y="56" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="13" fill="#7a5c33">carga dos próximos 14 dias a partir de '
        '2026-12-15 (demo, algoritmo SM-2)</text>',
        f'<line x1="60" y1="{base}" x2="{largura - 40}" y2="{base}" '
        'stroke="#4a3520" stroke-width="2"/>',
    ]
    for i, c in enumerate(carga):
        x = 70 + i * passo
        h = (base - topo) * c["cartoes"] / maior
        cor = "#b3402e" if i == 0 else "#2e6f5e"
        partes.append(
            f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{passo - 10:.1f}" '
            f'height="{h:.1f}" fill="{cor}"/>')
        partes.append(
            f'<text x="{x + (passo - 10) / 2:.1f}" y="{base - h - 6:.1f}" '
            f'text-anchor="middle" font-family="Georgia,serif" font-size="14" '
            f'fill="#4a3520">{c["cartoes"]}</text>')
        partes.append(
            f'<text x="{x + (passo - 10) / 2:.1f}" y="{base + 18}" '
            f'text-anchor="middle" font-family="Georgia,serif" font-size="11" '
            f'fill="#7a5c33">{c["data"][8:]}/{c["data"][5:7]}</text>')
    partes.append(
        '<text x="410" y="342" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="12" fill="#7a5c33">vermelho = hoje (inclui atrasados) · '
        'gerado pelo próprio código do agente</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)
