# Cartella comune

La base comune di Frequenze (footer, scaletta, cornice dei grafici, chip, scheda, tooltip, helper `FQ`) non sta più qui: vive nel design system, con la sua documentazione.

- Documentazione: https://mmviti.github.io/frequenze-design-system/
- Repository: https://github.com/mmviti/frequenze-design-system
- File caricati da tutte le pagine:
  - `https://mmviti.github.io/frequenze-design-system/base/v1/frequenze.css`
  - `https://mmviti.github.io/frequenze-design-system/base/v1/frequenze.js`

Un componente nuovo o modificato nasce nel design system, con la sua pagina di documentazione, e le storie lo importano da lì. Una modifica che cambia l'aspetto delle pagine esistenti va in `base/v2/`, così chi usa `v1` non cambia.

Qui restano solo le librerie esterne in `vendor/` (d3, Observable Plot, Scrollama) con le loro licenze.
