"""Abre o site num navegador de verdade para ele não dormir (e acorda se já dormiu).

O Streamlit Community Cloud põe o app para dormir depois de horas sem visita. Um pedido HTTP
simples não conta como visita: é preciso abrir a página num navegador. Quando o app já
dormiu, a página mostra um botão para acordá-lo; este script aperta esse botão e espera o
site voltar.

Uso: python scripts/acordar_site.py [URL]
Não usa o LLM nem lê livros: só abre a página inicial.
NAVEGADOR=chrome usa o Chrome já instalado (no GitHub Actions) em vez de baixar o Chromium.
"""

from __future__ import annotations

import os
import re
import sys

from playwright.sync_api import TimeoutError as TempoEsgotado
from playwright.sync_api import sync_playwright

URL_PADRAO = "https://oraculo-do-mestre.streamlit.app/"
BOTAO_ACORDAR = re.compile(r"get this app back up", re.I)


def acordar(url: str) -> str:
    with sync_playwright() as p:
        navegador = p.chromium.launch(channel=os.environ.get("NAVEGADOR") or None)
        pagina = navegador.new_page()
        pagina.goto(url, wait_until="domcontentloaded", timeout=90_000)
        botao = pagina.get_by_role("button", name=BOTAO_ACORDAR)
        try:
            botao.wait_for(state="visible", timeout=20_000)
        except TempoEsgotado:
            estado = "acordado"
        else:
            botao.click()
            estado = "dormindo: botão de acordar apertado"
            botao.wait_for(state="hidden", timeout=180_000)
        # O app roda dentro de um iframe; esperar ele carregar conta como visita completa.
        pagina.frame_locator("iframe[title='streamlitApp']").locator(
            "[data-testid='stApp']"
        ).wait_for(timeout=180_000)
        navegador.close()
    return estado


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else URL_PADRAO
    print(f"{url}: {acordar(url)}")
