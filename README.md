# Solar Monitor per Home Assistant

Integrazione per i display **Solar Monitor**. Home Assistant trova da solo i display nella rete di casa, senza MQTT e senza configurazione.

Solar Monitor è un ecosistema di display touch che mostrano in tempo reale produzione solare, consumi, batterie e meteo, collegati al portale [Solar Monitor](https://www.solarmonitorportal.it). Sul portale trovi la presentazione dei prodotti, la galleria e l'area riservata per gestire i tuoi impianti.

## Modelli supportati

| Modello | Descrizione | Nome di rete |
|---|---|---|
| [Solar Monitor 10"](https://www.solarmonitorportal.it/Prodotti/Smart10) | Schermo grande con supporto da tavolo, il più completo: flussi di energia, autosufficienza, meteo a tre giorni, sensore di luminosità, lettura diretta dal datalogger dell'inverter | `solar-monitor-10.local` |
| [Solar Monitor 7"](https://www.solarmonitorportal.it/Prodotti/Smart7) | Display con supporto da tavolo, sempre acceso: produzione, consumo di casa e scambio con la rete, anche in locale dal datalogger | `solar-monitor-7.local` |
| [Solar Monitor 4"](https://www.solarmonitorportal.it/Prodotti/Smart4) | Compatto, schermo quadrato, alimentato dal quadro elettrico di barca, camper o van: solare, inverter, batterie di servizio e motore, meteo | — |

Il 4" non ha ancora la pagina locale nel firmware, quindi per ora Home Assistant non lo rileva.

## Installazione con HACS

1. HACS → menu ⋮ → **Repository personalizzati**.
2. Incolla `https://github.com/giuseppeborrelli/ha-solar-monitor`, scegli la categoria **Integrazione** e premi **Aggiungi**.
3. Cerca **Solar Monitor** in HACS, installala e riavvia Home Assistant.
4. Apri Impostazioni → Dispositivi e servizi. Il display compare tra i dispositivi **rilevati**: premi **Configura**.

Se il display non compare, premi **Aggiungi integrazione** → **Solar Monitor** e inserisci il suo nome di rete (`solar-monitor-10.local` per il 10", `solar-monitor-7.local` per il 7"; con un firmware precedente al 2026.12.27.2 sono `smart-solar-10.local` e `smart-solar-7.local`) oppure il suo indirizzo IP.

L'integrazione usa il nome di rete `.local`, non l'indirizzo IP: se il router assegna al display un nuovo indirizzo, Home Assistant continua a trovarlo. I display già configurati con l'indirizzo IP passano al nome di rete al successivo riavvio di Home Assistant.

## Requisiti

- Un display Solar Monitor con la pagina locale attiva: il firmware deve annunciare il servizio `_solarmonitor._tcp`.
- Home Assistant 2025.2 o successivo.

## Dati

Ogni display diventa un dispositivo. L'integrazione legge `http://<display>/status.json` ogni 30 secondi.

Dati dell'impianto, nella sezione **Sensori** (dalla versione 0.2.0, con firmware del display 2026.12.22.1 o successivo):

| Entità | Esempio |
|---|---|
| Produzione | 3250 W |
| Consumo | 840 W |
| Immissione in rete | 1900 W |
| Batteria | 76 % |

Ogni sensore compare quando il display fornisce il primo valore: senza accumulo il sensore **Batteria** può non comparire. Se il display non riceve dati dall'inverter da più di 15 minuti, i valori diventano **Sconosciuto**. Sono potenze istantanee in W: la dashboard Energia richiede invece energie in kWh, che si ricavano con l'aiutante **Integrale** di Home Assistant.

Stato del display, nella sezione **Diagnostica**:

| Entità | Esempio |
|---|---|
| Collegamento al Portal | Connesso |
| Firmware | 2026.12.16.2 |
| Indirizzo IP | 192.168.XXX.XXX |
| Motivo ultimo avvio | riavvio software |
| Pagina locale | http://solar-monitor-7.local/ |
| PSRAM libera | 2644 KiB |
| RAM interna libera | 49 KiB |
| RAM interna minima | 17 KiB |
| Segnale Wi-Fi | -52 dBm |
| Ultimo avvio | 20 ore fa |
| Ultimo contatto col Portal | 60 s |

Tutte le entità sono attive di serie (dalla versione 0.1.3).

Il pulsante **Visita** nella pagina del dispositivo apre la scheda del modello sul sito [solarmonitorportal.it](https://www.solarmonitorportal.it); l'indirizzo della pagina locale del display è nell'entità **Pagina locale** (dalla versione 0.1.4).

Tutto avviene nella rete locale: l'integrazione non usa servizi cloud.

---

**English** — Home Assistant integration for Solar Monitor displays: Solar Monitor 10", 7" and 4" (the 4" is not discoverable yet, its firmware has no local page). Displays are discovered via zeroconf (`_solarmonitor._tcp`) and polled locally from `/status.json`. Install it through HACS as a custom repository (category *Integration*). Products and the Solar Monitor portal: <https://www.solarmonitorportal.it>.
