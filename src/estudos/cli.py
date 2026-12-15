"""CLI do ARA 523 Estudos."""
import argparse
import json
import sys
from datetime import date

from . import core, server


def _imprimir(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara523",
        description="ARA 523 Estudos — fichário de revisão espaçada (SM-2), "
                    "trilhas e simulados, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ara523 {core.VERSAO}")
    sub = p.add_subparsers(dest="comando")

    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG da carga de revisões")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="sobe a interface web local")
    s.add_argument("--porta", type=int, default=server.PORTA)

    f = sub.add_parser("fila", help="fila de revisão de um arquivo de cartões")
    f.add_argument("arquivo", help="JSON com lista de cartões")
    f.add_argument("--hoje", default=None, help="AAAA-MM-DD (padrão: hoje)")

    r = sub.add_parser("revisar", help="aplica notas SM-2 aos cartões vencidos")
    r.add_argument("arquivo")
    r.add_argument("--notas", required=True,
                   help="notas 0-5 separadas por vírgula, na ordem da fila")
    r.add_argument("--hoje", default=None)

    t = sub.add_parser("trilha", help="progresso e previsão de uma trilha")
    t.add_argument("arquivo", help="JSON com lista de módulos")
    t.add_argument("--ritmo", type=int, default=45, help="minutos por dia")
    t.add_argument("--hoje", default=None)

    pr = sub.add_parser("pratica", help="corrige um simulado em JSON")
    pr.add_argument("arquivo", help="JSON {questoes, respostas}")

    args = p.parse_args(argv)
    hoje = args.hoje if getattr(args, "hoje", None) else date.today().isoformat()
    try:
        if args.comando in (None, "demo"):
            _imprimir(core.demo())
        elif args.comando == "grafico":
            with open(args.arquivo, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gravado em {args.arquivo}")
        elif args.comando == "serve":
            server.servir(args.porta)
        elif args.comando == "fila":
            cartoes = core.carregar_json(args.arquivo)
            _imprimir({"hoje": hoje, "resumo": core.resumo_cartoes(cartoes, hoje),
                       "fila": core.fila_do_dia(cartoes, hoje)})
        elif args.comando == "revisar":
            cartoes = core.carregar_json(args.arquivo)
            notas = [int(n) for n in args.notas.split(",") if n.strip() != ""]
            fila = core.fila_do_dia(cartoes, hoje)
            if len(notas) > len(fila):
                raise core.ErroEstudos(
                    f"{len(notas)} notas para só {len(fila)} cartões vencidos")
            _imprimir([core.revisar(c, n, hoje) for c, n in zip(fila, notas)])
        elif args.comando == "trilha":
            _imprimir(core.analisar_trilha(
                core.carregar_json(args.arquivo), args.ritmo, hoje))
        elif args.comando == "pratica":
            dados = core.carregar_json(args.arquivo)
            _imprimir(core.corrigir_pratica(dados["questoes"],
                                            dados["respostas"]))
    except (core.ErroEstudos, OSError, KeyError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
