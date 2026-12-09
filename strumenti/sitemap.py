#!/usr/bin/env python3
"""Genera sitemap.xml a partire dalle pagine del sito.

Prende ogni index.html del repo (una pagina = una cartella), salta quelle con
<meta name="robots" content="noindex..."> (404, rotocalco...) e scrive
sitemap.xml con URL assoluti su https://frequenze.net. La data di modifica
(lastmod) e' quella dell'ultimo commit che ha toccato la pagina.

Uso: python3 strumenti/sitemap.py   (dalla radice del repo)
Un genere nuovo in /nome/index.html compare da solo.
"""
import re
import subprocess
from datetime import date
from pathlib import Path

BASE = "https://frequenze.net"
RADICE = Path(__file__).resolve().parent.parent
ESCLUSE = {"comune", "og", ".git", ".github", "strumenti"}
NOINDEX = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)


def ultima_modifica(percorso: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(percorso)],
            cwd=RADICE, capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        out = ""
    return out or date.today().isoformat()


def pagine():
    for f in sorted(RADICE.rglob("index.html")):
        rel = f.relative_to(RADICE)
        if rel.parts[0] in ESCLUSE:
            continue
        if NOINDEX.search(f.read_text(encoding="utf-8", errors="ignore")):
            continue
        cartella = "/".join(rel.parts[:-1])
        url = f"{BASE}/{cartella}/" if cartella else f"{BASE}/"
        yield url, ultima_modifica(f)


def main():
    righe = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    # la home per prima, poi le altre in ordine alfabetico
    elenco = sorted(pagine(), key=lambda p: (p[0] != f"{BASE}/", p[0]))
    for url, lastmod in elenco:
        righe.append(f"  <url><loc>{url}</loc><lastmod>{lastmod}</lastmod></url>")
    righe.append("</urlset>")
    (RADICE / "sitemap.xml").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print(f"sitemap.xml: {len(elenco)} pagine")


if __name__ == "__main__":
    main()
