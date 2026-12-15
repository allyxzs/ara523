# ARA 523 — Estudos

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo do ARA 523: fichário com cartões">

**O fichário que sabe o dia de rever cada cartão.**

Agente de domínio de estudos da família ARA: revisão espaçada com o
algoritmo **SM-2** de verdade (o clássico do SuperMemo), trilhas de estudo
com previsão de conclusão e correção de simulados por tema — tudo rodando
na sua máquina, sem conta, sem nuvem e sem IA fingida. Seus cartões são
arquivos JSON seus, editáveis em qualquer editor.

![print da interface](assets/print.png)

## O que ele faz

- **Revisão espaçada SM-2**: cada cartão tem fator de facilidade (EF),
  intervalo e vencimento. Você revê, dá uma nota honesta de 0 a 5 e o
  fichário agenda o próximo encontro: 1 dia, 6 dias, depois
  intervalo × EF. Nota abaixo de 3 manda o cartão de volta ao início.
- **Fila do dia**: cartões vencidos ordenados pelo atraso, com retenção
  estimada pela curva de esquecimento (90% no dia do vencimento).
- **Carga futura**: quantos cartões vencem em cada um dos próximos 14 dias,
  para você não ser pego de surpresa.
- **Trilhas de estudo**: módulos com minutos estimados, progresso em % e
  data prevista de conclusão pelo seu ritmo (min/dia) — conta simples e
  honesta, sem promessa mágica.
- **Prática**: correção de simulados com acertos por tema e lista de temas
  fracos (abaixo de 70%) para reforçar.

## Exemplo real (demo determinística, 2026-12-15)

Com os 12 cartões de `exemplo/cartoes.json`, a demo encontra **6 cartões
vencidos** (2 novos), facilidade média **2,543**. O mais atrasado é
*"Capital da Austrália?"* (venceu em 2026-12-13, retenção estimada
**88,8%**). Revisando a fila com as notas fixas 5, 4, 2, 5, 4, 3:

| cartão | nota | próximo intervalo | volta em |
|---|---|---|---|
| Capital da Austrália? | 5 | 42 dias (16 × EF 2,6) | 2027-01-26 |
| Fórmula da fotossíntese | 4 | 14 dias | 2026-12-29 |
| Símbolo químico do ouro? | 2 | 1 dia (reiniciou) | 2026-12-16 |
| Ano da Proclamação da República? | 5 | 6 dias | 2026-12-21 |
| Derivada de x³? | 4 | 15 dias | 2026-12-30 |
| Organela que produz ATP? | 3 | 1 dia | 2026-12-16 |

A trilha de exemplo (Biologia, 7 módulos, 840 min) está em **42,9%**
(360 min feitos); a 45 min/dia, faltam 480 min → **11 dias**, conclusão
prevista em **2026-12-26**, próximo módulo *"Ecologia e ciclos
biogeoquímicos"*. O simulado de exemplo fecha em **5/8 acertos (62,5%)**,
com Geografia, Matemática e Química abaixo de 70% para reforçar.

![carga de revisões dos próximos 14 dias](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código do agente
(`./bin/ara523 grafico`) e conferido byte a byte no CI.

## Como rodar

Só Python 3.10+ da biblioteca padrão — nada para instalar.

```bash
./bin/ara523 demo                                   # demonstração offline
./bin/ara523 serve                                  # interface web local
./bin/ara523 fila exemplo/cartoes.json --hoje 2026-12-15
./bin/ara523 revisar exemplo/cartoes.json --notas 5,4,2,5,4,3 --hoje 2026-12-15
./bin/ara523 trilha exemplo/trilha.json --ritmo 45
./bin/ara523 pratica exemplo/pratica.json
./bin/ara523 grafico assets/grafico.svg
make test                                           # 23 testes, 100% offline
```

## Interface web

`./bin/ara523 serve` sobe um **fichário de madeira** em
<http://127.0.0.1:5230> (só localhost): divisórias por tema com a contagem
de vencidos, cartão pautado que vira ao clicar, botões de nota 0–5 que
chamam a API local e mostram o próximo vencimento calculado pelo SM-2,
além da gaveta com a trilha (ritmo ajustável) e o último simulado.

## API JSON (local)

| rota | o que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ARA 523 Estudos", ...}` |
| `GET /api/demo` | demo completa: resumo, fila, trilha, prática |
| `GET /api/fila` | cartões vencidos da demo, ordenados por atraso |
| `POST /api/revisar` | `{cartao, nota, hoje}` → cartão reagendado (SM-2) |
| `POST /api/trilha` | `{ritmo_min_dia}` → progresso e previsão |
| `POST /api/pratica` | `{questoes, respostas}` → correção por tema |

## Formato dos seus dados

Cartões, trilha e simulado são JSON simples — veja `exemplo/cartoes.json`,
`exemplo/trilha.json` e `exemplo/pratica.json`. Copie, edite com os seus
temas e aponte a CLI para os seus arquivos.

## Privacidade

Tudo local e privado: o servidor escuta só em `127.0.0.1`, não há rede
externa, telemetria nem dependências além da biblioteca padrão do Python.
Nenhum cartão, nota ou resultado sai da sua máquina.

## Testes

```bash
make test    # unittest: SM-2, fila, carga, trilha, prática, servidor
make check   # testes + demo + gráfico conferido byte a byte
```

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
