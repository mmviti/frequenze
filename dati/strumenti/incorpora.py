"""Rimette nella pagina della storia i dati esportati dalle tabelle.

Uso:  python3 dati/strumenti/incorpora.py rock-and-roll
Controlla le tabelle, le esporta (a_json.py) e sostituisce l'oggetto dopo 'const D=' in <genere>/index.html.
Si ferma se il controllo trova errori: una pagina non riceve mai dati non validi.
"""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from a_json import esporta
from controlla import controlla

SITO = pathlib.Path(__file__).resolve().parents[2]


def main(genere):
    err, _ = controlla(genere)
    if err:
        print('\n'.join(err[:30]))
        sys.exit(f'{genere}: {len(err)} errori, pagina non toccata')
    pagina = SITO / genere / 'index.html'
    h = pagina.read_text()
    dati = json.dumps(esporta(genere), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    m = re.search(r'const D=(\{.*?\});\n', h, flags=re.S)
    if not m:
        sys.exit("non trovo 'const D={…};' nella pagina")
    json.loads(m.group(1).replace('<\\/', '</'))  # quello che sostituisco è davvero l'oggetto dei dati
    h = h[:m.start(1)] + dati + h[m.end(1):]
    pagina.write_text(h)
    print(f'{pagina.relative_to(SITO)}: dati aggiornati dalle tabelle ({len(dati)} caratteri)')


if __name__ == '__main__':
    main(sys.argv[1])
