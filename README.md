# Solar Monitor per Home Assistant

Integrazione per i display **Solar Monitor**. Home Assistant trova da solo i display nella rete di casa, senza MQTT e senza configurazione.

## Installazione con HACS

1. HACS → menu ⋮ → **Repository personalizzati**.
2. Incolla `https://github.com/giuseppeborrelli/ha-solar-monitor`, scegli la categoria **Integrazione** e premi **Aggiungi**.
3. Cerca **Solar Monitor** in HACS, installala e riavvia Home Assistant.
4. Apri Impostazioni → Dispositivi e servizi. Il display compare tra i dispositivi **rilevati**: premi **Configura**.

Se il display non compare, premi **Aggiungi integrazione** → **Solar Monitor** e inserisci il suo nome di rete (`smart-solar-10.local` per il 10", `smart-solar-7.local` per il 7") oppure il suo indirizzo IP.

L'integrazione usa il nome di rete `.local`, non l'indirizzo IP: se il router assegna al display un nuovo indirizzo, Home Assistant continua a trovarlo. I display già configurati con l'indirizzo IP passano al nome di rete al successivo riavvio di Home Assistant.

## Requisiti

- Un display Solar Monitor con la pagina locale attiva: il firmware deve annunciare il servizio `_solarmonitor._tcp`.
- Home Assistant 2025.2 o successivo.

## Dati

Ogni display diventa un dispositivo. L'integrazione legge `http://<display>/status.json` ogni 30 secondi e crea queste entità:

| Entità | Note |
|---|---|
| Segnale Wi-Fi | dBm |
| Ultimo avvio, Motivo ultimo avvio | |
| Firmware, Indirizzo IP | |
| Collegamento al Portal | connettività |
| Ultimo contatto col Portal | secondi |
| RAM interna libera, RAM interna minima, PSRAM libera | KiB |

Tutte le entità sono attive di serie (dalla versione 0.1.3). Sui display configurati con una versione precedente, Ultimo contatto col Portal, RAM interna minima e PSRAM libera vengono attivate in automatico dopo l'aggiornamento, tranne quelle che hai disattivato tu.

Tutto avviene nella rete locale: l'integrazione non usa servizi cloud.

---

**English** — Home Assistant integration for Solar Monitor displays. Displays are discovered via zeroconf (`_solarmonitor._tcp`) and polled locally from `/status.json`. Install it through HACS as a custom repository (category *Integration*).
