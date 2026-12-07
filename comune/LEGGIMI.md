# Base comune di Frequenze

Due file caricati da tutte le pagine del sito:

- `frequenze.css`: footer comune e, per le storie che lo scelgono, i componenti della serie (scaletta, cornice dei grafici, legenda, chip, scheda, tooltip, scrollytelling, versione telefono).
- `frequenze.js`: inserisce il footer (Atlante, Fonti, Risorse, Il progetto, Chi sono) ed espone l'oggetto `FQ` con gli helper per i grafici.

## Come si usa in una nuova storia (es. `/thrash/`)

```html
<head>
  …Google Fonts del genere…
  <link rel="stylesheet" href="../comune/frequenze.css">
  <script src="../comune/frequenze.js" defer></script>
  <style>
    /* solo la pelle del genere */
    body.fq{--ink:#…;--paper:#…;--surface:#…;--grey:#…;--hair:#…;--spot:#…;
            --fq-title:'Font dei titoli',sans-serif;--fq-text:'Font del testo',serif}
  </style>
</head>
<body class="fq" data-fq-root="../">
  <div class="mbar"><button id="mnu" aria-expanded="false" aria-controls="nav">☰ Scaletta</button><span>Titolo</span></div>
  <nav class="nav" id="nav"><a class="back" href="../">← Atlante</a><b>TITOLO</b></nav>
  <main>
    <section id="c01" data-t="Intro">…</section>
    <section id="c02" data-t="La radice comune">
      <div class="cf"><h3>Titolo che dice la scoperta</h3><p class="sub2">MISURA · periodo · scala</p>
        <div class="lg">…</div><div class="scr"><svg id="g1" viewBox="0 0 1000 400"></svg></div>
        <p class="cap">Fonte: …</p></div>
    </section>
    <section id="fonti" data-t="Fonti">rimando a ../fonti/</section>
  </main>
  <script>
    document.addEventListener('DOMContentLoaded',()=>{
      const {el,tx,$,hov,fmtD,yf}=FQ;
      FQ.scaletta();               // costruisce la scaletta dalle section[data-t]
      // …grafici: el('circle',{…},svg); hov(nodo,'<b>testo</b>')
    });
  </script>
</body>
```

- Il footer non va scritto nella pagina: lo aggiunge `frequenze.js`. `data-fq-root` è il percorso verso la radice del sito (`""` nell'atlante, `"../"` nelle storie). `data-fq-foot="fixed"` lo tiene fisso in basso, come nell'atlante.
- Il tooltip si crea da solo al primo `FQ.hov`.
- I componenti valgono solo dentro `<body class="fq">`. Le storie già pubblicate (grunge, punk, nu metal, ska e reggae) usano per ora solo il footer comune e tengono i loro componenti dentro la pagina: si possono portare sulla base comune una alla volta.
- Regole della serie (fonte sotto ogni grafico, dati in IBM Plex Mono, niente testi di canzoni, foto o copertine): vedi il design system di Frequenze.
