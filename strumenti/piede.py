#!/usr/bin/env python3
"""Scrive il footer comune nell'HTML di ogni pagina del sito.

Il modello unico sta nel design system (base/v1/piede.html). Lo script lo legge,
sostituisce {r} con il data-fq-root della pagina e {atlante} con la radice (o ./),
toglie il footer .fq-foot gia' presente e mette quello nuovo prima di </body>.
Cosi' i link alle pagine di servizio sono nell'HTML e i motori di ricerca li vedono
senza eseguire JavaScript. frequenze.js non tocca un footer gia' presente.

Uso (dalla radice del repo):
  python3 strumenti/piede.py                 # scarica il modello dal design system
  python3 strumenti/piede.py ../frequenze-design-system/base/v1/piede.html
Va rilanciato quando cambia il modello o si aggiunge una pagina.
"""
import re
import sys
import urllib.request
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
MODELLO = "https://raw.githubusercontent.com/mmviti/frequenze-design-system/main/base/v1/piede.html"
ESCLUSE = {"comune", "og", ".git", ".github", "strumenti"}
ROOT = re.compile(r'<body[^>]*\bdata-fq-root="([^"]*)"')
FISSO = re.compile(r'<body[^>]*\bdata-fq-foot="fixed"')
VECCHIO = re.compile(r'\n?<footer class="fq-foot[^"]*"[^>]*>.*?</footer>', re.S)


def modello() -> str:
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    with urllib.request.urlopen(MODELLO, timeout=20) as r:
        return r.read().decode("utf-8").strip()


def pagine():
    yield RADICE / "index.html"
    yield RADICE / "404.html"
    for p in sorted(RADICE.glob("*/index.html")):
        if p.parent.name not in ESCLUSE:
            yield p


def main():
    m = modello()
    for p in pagine():
        html = p.read_text(encoding="utf-8")
        r = ROOT.search(html)
        if not r or "</body>" not in html:
            print("salto", p.relative_to(RADICE))
            continue
        piede = m.replace("{atlante}", r.group(1) or "./").replace("{r}", r.group(1))
        if FISSO.search(html):
            piede = piede.replace('class="fq-foot"', 'class="fq-foot fixed"', 1)
        nuovo = VECCHIO.sub("", html)
        i = nuovo.rfind("</body>")
        nuovo = nuovo[:i] + piede + "\n" + nuovo[i:]
        if nuovo != html:
            p.write_text(nuovo, encoding="utf-8")
            print("aggiornato", p.relative_to(RADICE))


if __name__ == "__main__":
    main()
