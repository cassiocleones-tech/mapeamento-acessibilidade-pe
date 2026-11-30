"""Gera as três tabelas do levantamento usando somente a biblioteca padrão."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def escrever_csv(caminho, colunas, linhas):
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas, delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def consolidar(extrato, destino):
    amostra = {p["id"]: p for p in ler_json(RAIZ / "amostra.json")}
    rotulos = ler_json(RAIZ / "dados" / "regras.json")
    paginas = extrato["paginas"]
    if not paginas:
        raise ValueError("O extrato não contém medições válidas.")
    ids = [p["id"] for p in paginas]
    if len(ids) != len(set(ids)) or set(ids) - set(amostra):
        raise ValueError("Página desconhecida ou repetida no extrato.")
    resumo, pares, contagem = [], [], Counter()
    for pagina in paginas:
        ref = amostra[pagina["id"]]
        falhas = pagina["falhas"]
        regras = [item["regra"] for item in falhas]
        if len(regras) != len(set(regras)) or not 0 <= pagina["nota"] <= 100:
            raise ValueError(f"Medição inválida para {ref['pagina']}.")
        resumo.append({
            "id": ref["id"], "pagina": ref["pagina"], "url": ref["url"],
            "instante": pagina["instante"], "perfil": extrato["perfil"],
            "lighthouse": pagina["versao"], "nota": pagina["nota"],
            "regras_com_falha": len(falhas), "aprovadas": pagina["aprovadas"],
            "manuais": pagina["manuais"], "nao_aplicaveis": pagina["nao_aplicaveis"],
            "fonte": pagina.get("fonte", ref["relatorio"]),
        })
        for item in falhas:
            regra = item["regra"]
            pares.append({"id": ref["id"], "regra": regra,
                          "descricao": rotulos.get(regra, item.get("titulo", regra)),
                          "exemplo": item.get("exemplo", "")})
        contagem.update(regras)
    frequencias = [{"regra": regra, "paginas_com_falha": n,
                    "paginas_avaliadas": len(paginas)}
                   for regra, n in sorted(contagem.items(), key=lambda par: (-par[1], par[0]))]
    destino.mkdir(parents=True, exist_ok=True)
    escrever_csv(destino / "resumo_paginas.csv", list(resumo[0]), resumo)
    escrever_csv(destino / "falhas_por_pagina.csv", ["id", "regra", "descricao", "exemplo"], pares)
    escrever_csv(destino / "frequencia_regras.csv",
                 ["regra", "paginas_com_falha", "paginas_avaliadas"], frequencias)
    return len(paginas), len(pares), len(contagem)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--extrato", type=Path, default=RAIZ / "dados" / "extrato_2026-11-29.json")
    p.add_argument("--saida", type=Path, help="Destino dos CSV. O padrão é a pasta do extrato.")
    args = p.parse_args()
    destino = args.saida or args.extrato.resolve().parent
    n, pares, regras = consolidar(ler_json(args.extrato), destino)
    print(f"{n} páginas, {pares} pares página–regra e {regras} regras distintas.")
