"""Gera o PDF do currículo a partir de src/curriculo-pdf.html.

O PDF sai com tags de acessibilidade (estrutura de títulos, listas e links),
idioma pt-BR e título, para leitores de tela e sistemas de recrutamento (ATS).
Uso (na raiz do repositório): python3 tools/build_pdf.py
Requer: pip install playwright && playwright install chromium
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "curriculo-pdf.html"
OUT = ROOT / "assets" / "Carlos-Menezes-Curriculo-Product-Designer.pdf"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(SRC.as_uri())
    page.evaluate("document.fonts.ready")
    page.pdf(path=str(OUT), format="A4", print_background=True, prefer_css_page_size=True,
             tagged=True, outline=True)
    browser.close()
print(f"{OUT.relative_to(ROOT)} gerado")
