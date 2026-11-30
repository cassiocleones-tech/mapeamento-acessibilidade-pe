"""Faz uma nova medição móvel pela API v5 do PageSpeed Insights."""

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from consolidar import RAIZ, consolidar, ler_json


def consultar(url):
    parametros = {"url": url, "strategy": "mobile", "category": "accessibility", "locale": "pt-BR"}
    cabecalhos = {"Accept": "application/json"}
    if os.getenv("PAGESPEED_API_KEY"):
        cabecalhos["X-Goog-Api-Key"] = os.environ["PAGESPEED_API_KEY"]
    endpoint = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?"
    requisicao = Request(endpoint + urlencode(parametros), headers=cabecalhos)
    with urlopen(requisicao, timeout=180) as resposta:
        return json.load(resposta)["lighthouseResult"]


def resumir(resultado, identificador):
    if resultado.get("runtimeError"):
        raise ValueError(resultado["runtimeError"].get("code", "Falha na execução do Lighthouse."))
    categoria = resultado["categories"]["accessibility"]
    nota = categoria["score"]
    if not isinstance(nota, (int, float)) or not 0 <= nota <= 1:
        raise ValueError("Relatório sem nota válida de acessibilidade.")
    aprovadas = manuais = nao_aplicaveis = 0
    informativas, falhas = [], []
    for ref in categoria["auditRefs"]:
        regra = ref["id"]
        item = resultado["audits"][regra]
        modo = item["scoreDisplayMode"]
        if modo == "binary":
            if item.get("score") == 1:
                aprovadas += 1
            elif item.get("score") == 0:
                exemplos = (item.get("details") or {}).get("items") or []
                no = exemplos[0].get("node", {}) if exemplos else {}
                falhas.append({"regra": regra, "titulo": item["title"],
                               "exemplo": no.get("nodeLabel") or no.get("selector", "")})
            else:
                raise ValueError(f"Resultado binário inválido na regra {regra}.")
        elif modo == "manual":
            manuais += 1
        elif modo == "notApplicable":
            nao_aplicaveis += 1
        elif modo == "informative":
            informativas.append(regra)
        else:
            raise ValueError(f"Resultado incompleto ou modo não previsto em {regra}: {modo}")
    return {"id": identificador, "instante": resultado["fetchTime"],
            "versao": resultado["lighthouseVersion"], "nota": int(100 * nota + 0.5),
            "aprovadas": aprovadas, "manuais": manuais, "nao_aplicaveis": nao_aplicaveis,
            "informativas_exibidas": informativas, "falhas": falhas,
            "fonte": f"resposta_{identificador}.json"}


def gravar_json(caminho, objeto):
    caminho.write_text(json.dumps(objeto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def nova_coleta(diretorio):
    diretorio.mkdir(parents=True, exist_ok=True)
    prefixo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
    pasta = Path(tempfile.mkdtemp(prefix=prefixo, dir=diretorio))
    paginas, erros = [], {}
    for ref in ler_json(RAIZ / "amostra.json"):
        try:
            dados = consultar(ref["url"])
            pagina = resumir(dados, ref["id"])
            categoria = dados["categories"]["accessibility"]
            auditorias = {item["id"]: dados["audits"][item["id"]] for item in categoria["auditRefs"]}
            evidencia = {chave: dados.get(chave) for chave in
                         ("requestedUrl", "finalDisplayedUrl", "fetchTime", "lighthouseVersion")}
            evidencia.update({"categories": {"accessibility": categoria}, "audits": auditorias})
            gravar_json(pasta / pagina["fonte"], evidencia)
            paginas.append(pagina)
        except HTTPError as erro:
            erros[ref["id"]] = f"HTTP {erro.code}."
        except (URLError, TimeoutError, OSError, KeyError, ValueError) as erro:
            erros[ref["id"]] = str(erro)
    extrato = {"origem": "API PageSpeed Insights v5", "perfil": "mobile",
               "paginas": paginas, "erros": erros}
    gravar_json(pasta / "extrato.json", extrato)
    if paginas:
        consolidar(extrato, pasta)
    print(f"{len(paginas)} de 3 páginas medidas. Arquivos em {pasta}.")
    if erros:
        print("Consulte o campo erros de extrato.json. Páginas sem medição ficam fora das tabelas.",
              file=sys.stderr)
    return int(bool(erros))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--saida", type=Path, default=RAIZ / "coletas")
    sys.exit(nova_coleta(p.parse_args().saida))
