"""Converte un dati.json della raccolta (formato libero, uno per genere) nelle tabelle dello schema comune.

Uso:  python3 dati/strumenti/da_json.py <dati.json> <genere> [data_consultazione]
Scrive dati/generi/<genere>/*.csv e genere.json. Pensato sul formato di Memphis (rock-and-roll):
gli altri generi usano nomi simili (band, membri, singoli, album, eventi, luoghi, morti) e si
aggiungono qui caso per caso. Non inventa niente: un campo che non trova posto va in 'extra'.
"""
import csv, json, pathlib, re, sys, unicodedata
from urllib.parse import unquote, urlparse

R = pathlib.Path(__file__).resolve().parents[1]


def slug(t):
    t = unicodedata.normalize('NFKD', str(t)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


class Fonti:
    def __init__(self, consultata):
        self.per_url, self.righe, self.consultata = {}, [], consultata

    def id(self, url):
        if not url:
            return None
        if url in self.per_url:
            return self.per_url[url]
        u = urlparse(url)
        host = u.netloc.replace('www.', '')
        ultimo = unquote(u.path.rstrip('/').split('/')[-1]) or host
        if 'wikipedia.org' in host:
            pre, editore, tipo, titolo = 'wp', 'Wikipedia', 'enciclopedia', ultimo.replace('_', ' ')
        elif 'officialcharts.com' in host:
            pre, editore, tipo = 'occ', 'Official Charts Company', 'classifica'
            titolo = 'Official Charts: ' + ultimo.replace('-', ' ').replace('_', '').strip()
        elif 'library.ucsb.edu' in host:
            pre, editore, tipo, titolo = 'dahr', 'UCSB · Discography of American Historical Recordings', 'archivio', 'DAHR ' + ultimo
        else:
            pre = slug(host.split('.')[-2] if host.count('.') else host)
            editore = host
            tipo = 'stampa' if any(k in host for k in ('history.com', 'pbs.org', 'americansongwriter')) else 'sito_dedicato'
            titolo = ultimo.replace('-', ' ').replace('+', ' ').replace('.html', '')
        base = f"{pre}-{slug(titolo.replace('Official Charts: ', ''))}"[:60].strip('-')
        i, fid = 2, base
        while any(r['id'] == fid for r in self.righe):
            fid, i = f'{base}-{i}', i + 1
        self.per_url[url] = fid
        self.righe.append({'id': fid, 'url': url, 'titolo': titolo, 'editore': editore, 'tipo': tipo, 'consultata': self.consultata})
        return fid

    def lista(self, *urls):
        ids = [self.id(u) for u in urls if u]
        return ';'.join(dict.fromkeys(ids))


def stato(x):
    return 'discordanza' if x.get('discordanza') else 'da_verificare' if x.get('verifica') else 'verificato'


def extra(x, usati):
    e = {k: v for k, v in x.items() if k not in usati and v not in (None, '')}
    return json.dumps(e, ensure_ascii=False) if e else ''


def data_nato(t):
    """'1935-01-08, Tupelo (Mississippi)' -> ('1935-01-08', 'Tupelo (Mississippi)')"""
    if not t:
        return '', ''
    m = re.match(r'(\d{4}(?:-\d{2}){0,2}),?\s*(.*)', t)
    return (m.group(1), m.group(2)) if m else ('', t)


LIV = re.compile(r'(?:(?P<n>\d+)×\s*)?(?P<liv>Platino|Oro|Argento|Diamante)(?:\s*\((?P<par>[^)]*)\))?')


def parti(testo):
    """Divide sul ';' fuori dalle parentesi."""
    out, buf, lv = [], '', 0
    for ch in testo or '':
        lv += ch == '('
        lv -= ch == ')'
        if ch == ';' and lv == 0:
            out.append(buf)
            buf = ''
        else:
            buf += ch
    return [x.strip() for x in out + [buf] if x.strip()]


def certificazioni(testo, uscita, s, fonti_ids, b_titolo):
    """'RIAA: 2× Platino; BPI: Argento' -> una riga per ente e livello. Quel che non è un livello va in nota."""
    out = []
    for parte in parti(testo):
        m = re.search(r'\b(RIAA|BPI|RMNZ|BVMI|IFPI)\b:?', parte)
        if not m:
            continue
        ente, prima, dopo = m.group(1), parte[:m.start()].strip(), parte[m.end():].strip()
        lato = 'b' if (b_titolo and b_titolo.lower() in prima.lower()) else 'a'
        if 'secondo' in dopo:  # fonti in disaccordo sul livello: tengo il primo e scrivo il disaccordo
            l = LIV.search(dopo)
            livelli, disc = [l], f'{ente}: {dopo}'
        else:
            livelli, disc = list(LIV.finditer(dopo)), ''
        for l in livelli:
            par = (l.group('par') or '').strip()
            if par == 'lato B':
                lato, par = 'b', ''
            out.append({'uscita': uscita, 'ente': ente, 'livello': l.group('liv').lower(), 'multiplo': l.group('n') or '',
                        'lato': lato, 'nota': '' if disc else par, 'discordanza': disc, 'verifica': '',
                        'stato': 'discordanza' if disc else 'verificato', 'fonti': fonti_ids})
    return out


def main(src, genere, consultata='2026-12-07'):
    d = json.loads(pathlib.Path(src).read_text())
    F = Fonti(consultata)
    T = {k: [] for k in ('gruppi', 'persone', 'membri', 'uscite', 'classifiche', 'certificazioni', 'eventi', 'luoghi', 'morti', 'da_fare')}
    persone = {}

    def persona(nome, **kw):
        pid = slug(nome)
        p = persone.setdefault(pid, {'id': pid, 'nome': nome, 'nascita': '', 'luogo_nascita': '', 'ruolo_scena': '',
                                     'nota': '', 'discordanza': '', 'verifica': '', 'stato': 'verificato', 'fonti': '', 'extra': ''})
        for k, v in kw.items():
            if v and not p.get(k):
                p[k] = v
            elif v and k == 'fonti' and v not in p[k]:
                p[k] = ';'.join(dict.fromkeys((p[k] + ';' + v).split(';')))
        return pid

    # gruppi
    vista = set()
    for b in d.get('band', []) + [x for x in d.get('antenati_e_scena', []) if 'membri' in x]:
        if b['id'] in vista:
            continue
        vista.add(b['id'])
        T['gruppi'].append({'id': b['id'], 'nome': b['nome'], 'ruolo': 'antenato' if b.get('antenato') else 'centro',
                            'citta': b.get('citta', ''), 'inizio': b.get('nascita', ''), 'fine': b.get('fine', ''),
                            'serie': b.get('serie', ''), 'nota': b.get('nota', ''), 'discordanza': b.get('discordanza', ''),
                            'verifica': b.get('verifica', ''), 'stato': stato(b), 'fonti': F.lista(b.get('fonte'), b.get('fonte2')),
                            'extra': extra(b, {'id', 'nome', 'antenato', 'citta', 'nascita', 'fine', 'serie', 'nota', 'discordanza', 'verifica', 'fonte', 'fonte2', 'membri'})})
    # chi firma uscite o eventi senza essere tra i gruppi (Rufus Thomas, Bill Justis): gruppo di contorno
    firmatari = {x.get('band') for k in ('singoli', 'album', 'eventi', 'luoghi', 'morti') for x in d.get(k, []) if x.get('band')}
    for x in d.get('antenati_e_scena', []):
        if x['id'] in firmatari and x['id'] not in vista and 'membri' not in x:
            vista.add(x['id'])
            T['gruppi'].append({'id': x['id'], 'nome': x['nome'], 'ruolo': 'contorno', 'citta': x.get('citta', ''), 'inizio': '', 'fine': '',
                                'serie': '', 'nota': x.get('ruolo', ''), 'discordanza': '', 'verifica': '', 'stato': 'verificato',
                                'fonti': F.lista(x.get('fonte'), x.get('fonte2')), 'extra': ''})
    # persone della scena (non membri di un gruppo)
    for x in d.get('antenati_e_scena', []):
        if 'membri' in x:
            continue
        n, l = data_nato(x.get('nato'))
        pid = persona(x['nome'], nascita=n, luogo_nascita=l, ruolo_scena=x.get('ruolo', ''), fonti=F.lista(x.get('fonte'), x.get('fonte2')))
        persone[pid].setdefault('_id_vecchio', []).append(x['id'])
    # membri
    for m in d.get('membri', []):
        n, l = data_nato(m.get('nato'))
        pid = persona(m['persona'], nascita=n, luogo_nascita=l, fonti=F.lista(m.get('fonte')))
        T['membri'].append({'gruppo': m['band'], 'persona': pid, 'da': m['da'], 'a': m.get('a', ''), 'ruolo': m['ruolo'],
                            'nota': m.get('nota', ''), 'discordanza': m.get('discordanza', ''), 'verifica': m.get('verifica', ''),
                            'stato': stato(m), 'fonti': F.lista(m.get('fonte')),
                            'extra': extra(m, {'persona', 'band', 'da', 'a', 'ruolo', 'nato', 'nota', 'discordanza', 'verifica', 'fonte'})})
    # uscite, classifiche, certificazioni
    usati = {}

    def uid(gruppo, titolo, data):
        base = f"{gruppo}-{slug(titolo)}-{str(data)[:4]}"
        i, u = 2, base
        while u in usati:
            u, i = f'{base}-{i}', i + 1
        usati[u] = 1
        return u

    for s in d.get('singoli', []):
        u = uid(s['band'], s['a'], s['uscita'])
        fonti = F.lista(s.get('fonte'), s.get('fonte2'), s.get('fonte3'))
        T['uscite'].append({'id': u, 'gruppo': s['band'], 'formato': 'singolo', 'titolo': s['a'], 'lato_b': s.get('b') or '',
                            'data': s['uscita'], 'etichetta': s.get('etichetta', ''), 'tipo': '', 'nota': s.get('nota', ''),
                            'discordanza': s.get('discordanza', ''), 'verifica': s.get('verifica', ''), 'stato': stato(s), 'fonti': fonti,
                            'extra': extra(s, {'band', 'a', 'b', 'uscita', 'etichetta', 'nota', 'discordanza', 'verifica', 'fonte', 'fonte2', 'fonte3', 'fonte_uk', 'fonte_picchi', 'cert',
                                               'picco_us', 'picco_us_b', 'picco_country', 'picco_country_b', 'picco_rnb', 'picco_rnb_b', 'picco_uk', 'sett_uk', 'sett_n1_us', 'sett_n1_country', 'sett_n1_uk'})})
        f_us = F.lista(s.get('fonte_picchi') or s.get('fonte'))
        f_uk = F.lista(s.get('fonte_uk') or s.get('fonte'))
        for cl, k, lato, f in (('us_pop', 'picco_us', 'a', f_us), ('us_pop', 'picco_us_b', 'b', f_us),
                               ('us_country', 'picco_country', 'a', f_us), ('us_country', 'picco_country_b', 'b', f_us),
                               ('us_rnb', 'picco_rnb', 'a', f_us), ('us_rnb', 'picco_rnb_b', 'b', f_us), ('uk_singoli', 'picco_uk', 'a', f_uk)):
            if s.get(k) is None:
                # fonte dedicata senza picco: la fonte conferma che non entra (es. Official Charts per i singoli Sun)
                if not (cl == 'uk_singoli' and s.get('fonte_uk')) and not (lato == 'a' and cl == 'us_pop' and s.get('fonte_picchi')):
                    continue
            n1 = {'us_pop': s.get('sett_n1_us'), 'us_country': s.get('sett_n1_country'), 'uk_singoli': s.get('sett_n1_uk')}.get(cl) if lato == 'a' else None
            T['classifiche'].append({'uscita': u, 'classifica': cl, 'lato': lato, 'picco': s[k],
                                     'settimane': s.get('sett_uk') if cl == 'uk_singoli' and s.get('sett_uk') is not None else '',
                                     'settimane_n1': n1 if n1 is not None else '', 'nota': '', 'discordanza': '', 'verifica': '', 'stato': 'verificato', 'fonti': f})
        T['certificazioni'] += certificazioni(s.get('cert'), u, s, fonti, s.get('b'))
    for a in d.get('album', []):
        u = uid(a['band'], a['titolo'], a['uscita'])
        fonti = F.lista(a.get('fonte'))
        T['uscite'].append({'id': u, 'gruppo': a['band'], 'formato': 'album', 'titolo': a['titolo'], 'lato_b': '', 'data': a['uscita'],
                            'etichetta': a.get('etichetta', ''), 'tipo': a.get('tipo', ''), 'nota': a.get('nota', ''),
                            'discordanza': a.get('discordanza', ''), 'verifica': a.get('verifica', ''), 'stato': stato(a), 'fonti': fonti,
                            'extra': extra(a, {'band', 'titolo', 'uscita', 'etichetta', 'tipo', 'nota', 'discordanza', 'verifica', 'fonte', 'fonte_uk', 'picco_us', 'picco_uk', 'sett_uk', 'riaa', 'bpi'})})
        if a.get('picco_us') is not None:
            T['classifiche'].append({'uscita': u, 'classifica': 'us_album', 'lato': 'a', 'picco': a['picco_us'], 'settimane': '', 'settimane_n1': '',
                                     'nota': '', 'discordanza': '', 'verifica': '', 'stato': 'verificato', 'fonti': fonti})
        if a.get('picco_uk') is not None:
            T['classifiche'].append({'uscita': u, 'classifica': 'uk_album', 'lato': 'a', 'picco': a['picco_uk'],
                                     'settimane': a.get('sett_uk') if a.get('sett_uk') is not None else '', 'settimane_n1': '',
                                     'nota': '', 'discordanza': '', 'verifica': '', 'stato': 'verificato', 'fonti': F.lista(a.get('fonte_uk') or a.get('fonte'))})
        for ente in ('riaa', 'bpi'):
            if a.get(ente):
                T['certificazioni'] += certificazioni(f"{ente.upper()}: {a[ente]}", u, a, F.lista(a.get('fonte_uk') if ente == 'bpi' and a.get('fonte_uk') else a.get('fonte')), None)
    # eventi
    for i, e in enumerate(d.get('eventi', []), 1):
        T['eventi'].append({'id': f'e{i:03d}', 'data': e['data'], 'tipo': e['tipo'], 'testo': e['evento'], 'gruppo': e.get('band', ''), 'luogo': '',
                            'nota': e.get('nota', ''), 'discordanza': e.get('discordanza', ''), 'verifica': e.get('verifica', ''), 'stato': stato(e),
                            'fonti': F.lista(e.get('fonte'), e.get('fonte2'))})
    # luoghi
    for l in d.get('luoghi', []):
        T['luoghi'].append({'id': l['id'], 'nome': l['nome'], 'tipo': l['tipo'], 'indirizzo': l.get('indirizzo', ''), 'lat': l['lat'], 'lon': l['lon'],
                            'coordinate': 'mancanti' if l.get('lat') is None else 'da_fonte' if l.get('fonte_coord') else 'approssimate', 'fonte_coordinate': F.id(l.get('fonte_coord')) or '',
                            'dal': l.get('dal', ''), 'gruppo': l.get('band', ''), 'nota': l.get('nota', ''), 'discordanza': l.get('discordanza', ''),
                            'verifica': l.get('verifica', ''), 'stato': stato(l), 'fonti': F.lista(l.get('fonte'), l.get('fonte2'))})
    # morti
    for m in d.get('morti', []):
        pid = persona(m['persona'], fonti=F.lista(m.get('fonte'), m.get('fonte2')))
        T['morti'].append({'persona': pid, 'relazione': 'membro' if m.get('band') else 'scena', 'legame': '', 'gruppo': m.get('band', ''),
                           'data': m['data'], 'luogo': m.get('luogo', ''), 'causa': m['causa'], 'categoria': m.get('categoria', ''),
                           'nota': m.get('nota', ''), 'discordanza': m.get('discordanza', ''), 'verifica': m.get('verifica', ''), 'stato': stato(m),
                           'fonti': F.lista(m.get('fonte'), m.get('fonte2'))})
    for m in d.get('morti_familiari', []):
        pid = persona(m['persona'], ruolo_scena=m.get('legame', ''), fonti=F.lista(m.get('fonte')))
        T['morti'].append({'persona': pid, 'relazione': 'familiare', 'legame': m.get('legame', ''), 'gruppo': '', 'data': m['data'],
                           'luogo': m.get('luogo', ''), 'causa': m['causa'], 'categoria': m.get('categoria', ''), 'nota': m.get('nota', ''),
                           'discordanza': '', 'verifica': '', 'stato': 'verificato', 'fonti': F.lista(m.get('fonte'))})
    # da fare
    for i, t in enumerate(d.get('discordanze', []) + d.get('disaccordi', []), 1):
        T['da_fare'].append({'id': f'd{i:02d}', 'tipo': 'discordanza', 'testo': t, 'stato': 'aperto'})
    for i, t in enumerate(d.get('da_raccogliere', []), 1):
        T['da_fare'].append({'id': f'r{i:02d}', 'tipo': 'da_raccogliere', 'testo': t, 'stato': 'aperto'})
    # persone: id vecchi della scena in extra, per l'esportazione
    for p in persone.values():
        if '_id_vecchio' in p:
            p['extra'] = json.dumps({'id_storia': p.pop('_id_vecchio')[0]}, ensure_ascii=False)
        p['stato'] = stato(p)
    T['persone'] = list(persone.values())
    T['fonti'] = F.righe

    schema = json.loads((R / 'schema.json').read_text())
    out = R / 'generi' / genere
    out.mkdir(parents=True, exist_ok=True)
    for nome, righe in T.items():
        sc = schema['tabelle'][nome]['campi']
        with open(out / f'{nome}.csv', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(sc), lineterminator='\n')
            w.writeheader()
            for r in righe:
                w.writerow({k: ('' if r.get(k) is None else r.get(k, '')) for k in sc})
    meta = dict(d.get('meta', {}))
    if d.get('luoghi_nota'):
        meta['luoghi_nota'] = d['luoghi_nota']
    (out / 'genere.json').write_text(json.dumps({'id': genere, **meta}, ensure_ascii=False, indent=1) + '\n')
    print(genere, {k: len(v) for k, v in T.items()})


if __name__ == '__main__':
    main(*sys.argv[1:])
