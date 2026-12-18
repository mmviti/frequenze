#!/usr/bin/env python3
"""Genera admin/config.yml per Sveltia CMS a partire dai testi.json delle storie.

Ogni storia sullo scheletro fisso ha i suoi testi in <storia>/testi.json
(letto da FQ.testi del design system). Il CMS riscrive il file usando solo
i campi del config, nell'ordine del config: per questo i campi si ricavano
dal file stesso, chiave per chiave, così nulla va perso.

Quando arriva una storia nuova con testi.json, o cambiano le chiavi di una
storia: python3 strumenti/cms.py
"""
from pathlib import Path
import json

import yaml

RADICE = Path(__file__).resolve().parent.parent
USCITA = RADICE / "admin" / "config.yml"

ETICHETTE = {
    "voce": "Voce nella scaletta",
    "tk": "Traccia (occhiello)",
    "kick": "Occhiello",
    "titolo": "Titolo",
    "sotto": "Sottotitolo",
    "lede": "Testo",
    "lede2": "Testo (secondo paragrafo)",
    "didascalia": "Didascalia",
    "didascalia2": "Seconda didascalia",
    "suggerimento": "Suggerimento",
    "aiuto": "Aiuto",
    "citazione": "Citazione",
    "citazione_fonte": "Fonte della citazione",
    "chiusura": "Chiusura",
    "chiusura_fonte": "Fonte della chiusura",
    "cifra": "Cifra",
    "kpi1": "Numero 1, spiegazione",
    "kpi2": "Numero 2, spiegazione",
    "kpi3": "Numero 3, spiegazione",
    "d": "Data",
    "t": "Titolo del passo",
    "p": "Testo del passo",
}


def etichetta(chiave):
    return ETICHETTE.get(chiave, chiave.replace("_", " ").capitalize())


def campo_testo(chiave, valore):
    lungo = len(valore) > 90 or "\n" in valore
    return {
        "name": chiave,
        "label": etichetta(chiave),
        "widget": "text" if lungo else "string",
        "required": False,
    }


def campo_oggetto(chiave, label, campi, chiuso=True):
    return {"name": chiave, "label": label, "widget": "object",
            "collapsed": chiuso, "fields": campi}


def campi_capitolo(capitolo):
    campi = []
    for chiave, valore in capitolo.items():
        if chiave == "figure":
            figure = [
                campo_oggetto(fid, f"Grafico {fid}",
                              [campo_testo(k, v) for k, v in fig.items()])
                for fid, fig in valore.items()
            ]
            campi.append(campo_oggetto("figure", "Grafici", figure))
        elif isinstance(valore, str):
            campi.append(campo_testo(chiave, valore))
        else:
            raise SystemExit(f"valore non previsto in {chiave}: {valore!r}")
    return campi


def campi_passi(passi):
    campi = []
    for sezione, elenco in passi.items():
        chiavi = list(dict.fromkeys(k for passo in elenco for k in passo))
        esempio = {k: max((p.get(k, "") for p in elenco), key=len) for k in chiavi}
        campi.append({
            "name": sezione, "label": f"Passi della mappa: {sezione}",
            "widget": "list", "required": False, "collapsed": True,
            "summary": "{{t}}",
            "fields": [campo_testo(k, esempio[k]) for k in chiavi],
        })
    return campi


def file_storia(cartella, testi):
    capitoli = testi["capitoli"]
    titolo = next(iter(capitoli.values())).get("titolo", cartella.name)
    campi = [campo_oggetto(
        "capitoli", "Capitoli",
        [campo_oggetto(cid, f"{n:02d} · {c.get('voce', cid)}", campi_capitolo(c))
         for n, (cid, c) in enumerate(capitoli.items(), 1)],
        chiuso=False)]
    if testi.get("passi"):
        campi.append(campo_oggetto("passi", "Passi delle mappe",
                                   campi_passi(testi["passi"])))
    extra = set(testi) - {"capitoli", "passi"}
    if extra:
        raise SystemExit(f"{cartella.name}: chiavi non previste {extra}")
    return {
        "name": cartella.name,
        "label": f"{titolo} ({cartella.name})",
        "file": f"{cartella.name}/testi.json",
        "format": "json",
        "fields": campi,
    }


def main():
    storie = [
        file_storia(f.parent, json.loads(f.read_text(encoding="utf-8")))
        for f in sorted(RADICE.glob("*/testi.json"))
    ]
    config = {
        "backend": {
            "name": "github",
            "repo": "mmviti/frequenze",
            "branch": "main",
            "auth_methods": ["token"],
            "commit_messages": {"update": "Testi aggiornati dal CMS: {{path}}"},
        },
        "site_url": "https://frequenze.net",
        "display_url": "https://frequenze.net",
        "media_folder": "comune/caricamenti",
        "public_folder": "/comune/caricamenti",
        "output": {"json": {"indent_style": "space", "indent_size": 1}},
        "collections": [{
            "name": "storie",
            "label": "Testi delle storie",
            "label_singular": "Storia",
            "description": "Titoli, capitoli, didascalie dei grafici e passi delle "
                           "mappe delle storie sullo scheletro fisso. Si salva "
                           "direttamente sul sito pubblicato.",
            "editor": {"preview": False},
            "files": storie,
        }],
    }
    intestazione = ("# Generato da strumenti/cms.py: non modificare a mano.\n"
                    "# Sveltia CMS, https://sveltiacms.app/\n")
    USCITA.write_text(intestazione + yaml.safe_dump(
        config, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")
    print(f"{USCITA.relative_to(RADICE)}: {len(storie)} storie")


if __name__ == "__main__":
    main()
