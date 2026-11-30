"""Relê os relatórios públicos e compara suas notas e regras com o extrato histórico."""

import re
import sys
from consolidar import RAIZ, ler_json


def conferir():
    from playwright.sync_api import sync_playwright, Error as ErroDeNavegacao

    amostra = ler_json(RAIZ / "amostra.json")
    base = {p["id"]: p for p in ler_json(RAIZ / "dados" / "extrato_2026-11-29.json")["paginas"]}
    igual = True
    with sync_playwright() as ferramenta:
        navegador = ferramenta.chromium.launch()
        pagina = navegador.new_page(locale="en-US")
        for ref in amostra:
            try:
                pagina.goto(ref["relatorio"], wait_until="domcontentloaded", timeout=120000)
                bloco = pagina.locator("#accessibility:visible").first
                bloco.wait_for(state="visible", timeout=90000)
                rotulo = pagina.locator('a[href="#accessibility"]:visible').first.inner_text()
                numero = re.search(r"\b\d{1,3}\b", rotulo)
                if numero is None:
                    raise ValueError("A nota não apareceu no relatório.")
                nota = int(numero.group())
                falhas = bloco.locator(".lh-audit--binary.lh-audit--fail").evaluate_all(
                    "(itens) => itens.map(item => item.id)")
                registro = base[ref["id"]]
                esperadas = {item["regra"] for item in registro["falhas"]}
                confere = nota == registro["nota"] and set(falhas) == esperadas
                igual = igual and confere
                estado = "confere" if confere else "diverge do extrato"
                print(f"{ref['pagina']}: {nota}/100; {', '.join(falhas)} — {estado}.")
            except (ErroDeNavegacao, ValueError) as erro:
                igual = False
                print(f"{ref['pagina']}: leitura indisponível ({erro}).", file=sys.stderr)
        navegador.close()
    return int(not igual)


if __name__ == "__main__":
    sys.exit(conferir())
