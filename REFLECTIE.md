# Reflectie – Smart Sensor Gateway

Cloud computing opdracht – VIVES Bachelor Elektronica-ICT – academiejaar 2025–2026

Groep: Roeddy Bodja Mbengi, Jethushan Jeyaranjan, Jarne Boodts

---

## 1. Taakverdeling

> Vul per persoon in welke onderdelen hij uitwerkte. Elk lid is mee verantwoordelijk voor het geheel.

| Onderdeel | Roeddy | Jethushan | Jarne |
|---|---|---|---|
| Data-generatie (Python) | | | |
| MQTT / Mosquitto | | | |
| Node-RED (flow + validatie) | | | |
| InfluxDB + dashboard | | | |
| Docker Compose + Portainer | | | |
| CI/CD (GitHub Actions + runner op VM) | | | |
| Studenten-VM opzetten | | | |
| Bonus 1: MQTT-authenticatie | | | |
| Bonus 2: healthchecks | | | |
| Documentatie (README) | | | |

---

## 2. Wat ging goed?

- …

## 3. Moeilijkheden en hoe we ze oplosten

> Voorbeelden die we tijdens het project tegenkwamen – vul aan of pas aan in eigen woorden.

- **InfluxDB startte niet na de eerste deploy** (`missing parameter`): de GitHub Secrets bestonden nog niet toen de run startte, waardoor `.env` op de VM leeg was. Opgelost door de secrets aan te maken en een nieuwe run te starten.
- **Node-RED startte leeg op de VM**: de flow zat enkel in een Docker-volume op de laptop. Opgelost met een eigen Node-RED-image waarin `flows.json` en de InfluxDB-node zitten.
- **Geheimen niet in Git**: het InfluxDB-token en het MQTT-wachtwoord komen via `.env` / GitHub Secrets binnen en worden door `start.sh` als credentials klaargezet.
- **Te weinig geheugen in de VM**: VS Code Server werd door Linux afgesloten (out of memory). Opgelost door via gewone SSH te werken en Docker Desktop op de laptop uit te zetten.
- **Node-RED stond op "unhealthy"**: de standaard-healthcheck zocht `/data/settings.js`, dat in ons image elders staat. Opgelost met een eigen healthcheck.
- …

## 4. Wat hebben we geleerd?

- …

## 5. Wat zouden we volgende keer anders doen?

- …
