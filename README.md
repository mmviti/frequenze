# Frequenze

Un atlante dei generi musicali: sintonizzi un decennio, scegli una città ed entri nella storia del genere nato lì, raccontata con dati verificati, grafici interattivi e illustrazioni disegnate nel codice.

- `/` l'atlante (mappa, manopola dei decenni, palinsesto)
- `/punk/` Fuori registro, il punk tra New York e Londra (1974–1979)
- `/grunge/` Rumore di fondo, il grunge di Seattle (1984–2002)
- `/nu-metal/` Sette corde, il nu metal da Bakersfield a Meteora (1993–2003)
- `/ska-reggae/` Riddim, ska e reggae a Kingston (1959–1984)
- `/thrash/` Corde stoppate, il thrash metal della Bay Area (1979–1992)
- `/rock-and-roll/` 706 Union, il rock and roll di Memphis (1951–1963)

I dati verificati, con lo stesso schema per tutti i generi, stanno nel repo [frequenze-dati](https://github.com/mmviti/frequenze-dati): le pagine li leggono pubblicati in `v1/`. Dati, design ([frequenze-design-system](https://github.com/mmviti/frequenze-design-system)) e pagine sono tre istanze separate che si incontrano solo nella composizione.

Parti comuni (footer, scaletta, cornice dei grafici, tooltip, helper SVG) nel [design system](https://design.frequenze.net/) (`base/v1/`): vedi `comune/LEGGIMI.md`. Le librerie esterne (d3, Observable Plot, Scrollama) sono copiate in `/comune/vendor/` con le loro licenze, così le pagine non dipendono da un CDN.

Pagine statiche, nessuna build: si pubblicano con GitHub Pages dal branch principale.

## Redazione (Sveltia CMS)

I testi delle storie sullo scheletro fisso (`<storia>/testi.json`) si modificano da [frequenze.net/admin/](https://frequenze.net/admin/) con [Sveltia CMS](https://sveltiacms.app/): niente server, accesso con «Sign In Using Access Token» e un token GitHub (fine-grained, solo il repo `mmviti/frequenze`, permesso *Contents: read and write*). Ogni salvataggio è un commit su `main`, online dopo il deploy di GitHub Pages.

`admin/config.yml` si genera da `strumenti/cms.py` leggendo i `testi.json`: quando una storia nuova ottiene il suo `testi.json` o cambiano le chiavi, rilanciare `python3 strumenti/cms.py`.
