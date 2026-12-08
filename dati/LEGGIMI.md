# Dati

I dati verificati delle storie, con lo stesso schema per tutti i generi. Le pagine non leggono questi file dal vivo: `incorpora.py` li controlla, li esporta e li mette dentro la pagina della storia.

```
dati/
  schema.json                 tabelle, campi, tipi, valori ammessi, collegamenti
  generi/<genere>/*.csv       una tabella per file, prima riga = nomi dei campi
  generi/<genere>/genere.json perimetro, data di raccolta, note generali
  strumenti/                  conversione, controllo, esportazione
```

## Le tabelle

| Tabella | Una riga è… | Collegata a |
| --- | --- | --- |
| `fonti` | una fonte (URL, titolo, editore, tipo, data di consultazione) | citata da tutte le altre |
| `gruppi` | una band, un solista con il suo gruppo, un collettivo (`ruolo`: centro, antenato, contorno) | |
| `persone` | un musicista, produttore, DJ, familiare | |
| `membri` | un periodo di una persona in un gruppo | gruppi, persone |
| `uscite` | un singolo, album, EP, raccolta | gruppi |
| `classifiche` | un picco: uscita × classifica × lato (picco vuoto = la fonte conferma che non entra) | uscite |
| `certificazioni` | un livello di un ente (RIAA, BPI…) | uscite |
| `eventi` | un fatto datato | gruppi, luoghi |
| `luoghi` | un posto sulla mappa (`coordinate`: da_fonte, approssimate, mancanti) | gruppi |
| `morti` | una morte con causa ufficiale (`relazione`: membro, scena, familiare) | persone, gruppi |
| `da_fare` | una discordanza generale o un dato da raccogliere | |

Ogni riga ha `fonti` (id della tabella fonti, separati da `;`) e i campi `nota`, `discordanza`, `verifica`, `stato`. Lo stato si calcola da solo: `discordanza` se le fonti non concordano, `da_verificare` se manca o è dedotto qualcosa, altrimenti `verificato`. Quello che vale per un solo genere va in `extra` (JSON); se serve a più generi diventa una colonna dello schema.

Le date hanno la precisione della fonte (`1956`, `1956-03`, `1956-03-23`), mai di più.

## Gli strumenti

```bash
python3 dati/strumenti/controlla.py                 # controlla tutti i generi (esce con errore se qualcosa non va)
python3 dati/strumenti/incorpora.py rock-and-roll   # controlla, esporta e aggiorna rock-and-roll/index.html
python3 dati/strumenti/a_json.py rock-and-roll      # solo l'esportazione, a schermo
python3 dati/strumenti/da_json.py <dati.json> <genere>   # converte una raccolta vecchia nelle tabelle
```

Il controllo guarda colonne, campi obbligatori, tipi, valori ammessi, chiavi ripetute, collegamenti tra tabelle, una fonte per ogni riga, fonti mai citate e coerenza dello stato. Gira anche su GitHub a ogni pull request che tocca `dati/`.

## Con Airtable o Grist

Ogni CSV si importa come tabella. I campi `gruppo`, `persona`, `uscita`, `luogo` e `fonti` diventano campi collegati (per `fonti` con più valori, separatore `;`). Per tornare qui si esporta ogni tabella in CSV con gli stessi nomi di colonna e si lancia `controlla.py`.
