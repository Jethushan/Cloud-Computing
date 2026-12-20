# Reflectie – Smart Sensor Gateway

Cloud computing opdracht – VIVES Bachelor Elektronica-ICT – academiejaar 2025–2026

Groep: Roeddy Bodja Mbengi, Jethushan Jeyaranjan, Jarne Boodts

---

## 1. Taakverdeling

| Onderdeel | Roeddy | Jethushan | Jarne |
|---|---|---|---|
| Data-generatie (Python) | | |X|
| MQTT / Mosquitto |X| | |
| Node-RED (flow + validatie) | | |X|
| InfluxDB + dashboard |X| | |
| Docker Compose + Portainer | |X| |
| CI/CD (GitHub Actions + runner op VM) | |X| |
| Studenten-VM opzetten | |X| |
| Bonus 1: MQTT-authenticatie | |X| |
| Bonus 2: healthchecks | | |X|
| Documentatie (README) |X|X|X|

Elk lid werkte zijn eigen onderdelen uit, maar we zijn samen verantwoordelijk voor het geheel. Bij problemen die meerdere onderdelen raakten (bv. de koppeling Node-RED ↔ InfluxDB of de eerste deploy op de VM) hebben we samen gezocht naar de oorzaak.

---

## 2. Wat ging goed?

- **Duidelijke taakverdeling.** Door het project op te splitsen in onderdelen (data-generatie, MQTT, Node-RED, InfluxDB, Docker, CI/CD) kon iedereen parallel werken zonder elkaar in de weg te zitten.
- **De datastroom werkte snel end-to-end.** Het Python-script publiceert de sensordata via MQTT, Node-RED valideert ze en schrijft ze weg naar InfluxDB, waar ze in het dashboard zichtbaar zijn. Eens elk onderdeel apart werkte, was de koppeling vrij eenvoudig.
- **Alles draait in containers.** Met één `docker compose up` start de volledige stack. Dat maakte het testen op de laptop en de overstap naar de VM veel eenvoudiger.
- **Automatische deploy.** Na het opzetten van GitHub Actions met een self-hosted runner op de VM wordt elke push naar de repo automatisch uitgerold. We moeten niet meer manueel inloggen op de VM om containers te herstarten.
- **Geheimen zitten niet in Git.** Tokens en wachtwoorden komen via GitHub Secrets en `.env` binnen, zodat de repository veilig gedeeld kan worden.
- **Beide bonussen zijn gelukt.** MQTT-authenticatie en healthchecks werken, en Portainer geeft een goed overzicht van de status van alle containers.

## 3. Moeilijkheden en hoe we ze oplosten

- **InfluxDB startte niet na de eerste deploy** (`missing parameter`): de GitHub Secrets bestonden nog niet toen de run startte, waardoor `.env` op de VM leeg was. Opgelost door de secrets aan te maken en een nieuwe run te starten.
- **Node-RED startte leeg op de VM**: de flow zat enkel in een Docker-volume op de laptop. Opgelost met een eigen Node-RED-image waarin `flows.json` en de InfluxDB-node zitten.
- **Geheimen niet in Git**: het InfluxDB-token en het MQTT-wachtwoord komen via `.env` / GitHub Secrets binnen en worden door `start.sh` als credentials klaargezet.
- **Te weinig geheugen in de VM**: VS Code Server werd door Linux afgesloten (out of memory). Opgelost door via gewone SSH te werken en Docker Desktop op de laptop uit te zetten.
- **Node-RED stond op "unhealthy"**: de standaard-healthcheck zocht `/data/settings.js`, dat in ons image elders staat. Opgelost met een eigen healthcheck.

## 4. Wat hebben we geleerd?

- **Hoe een volledige IoT-keten in elkaar zit**: van datageneratie via een message broker (MQTT) en een verwerkingslaag (Node-RED) tot opslag in een time-series database (InfluxDB) en visualisatie in een dashboard.
- **Werken met Docker Compose**: meerdere services samen definiëren, netwerken en volumes gebruiken, en eigen images bouwen wanneer de standaard-image niet volstaat.
- **Het verschil tussen "werkt op mijn laptop" en "werkt op de server".** Data in volumes, configuratie in `.env` en ontbrekende secrets zorgden ervoor dat iets lokaal werkte maar op de VM niet. We hebben geleerd om alles wat nodig is mee in de repository of in de pipeline te stoppen.
- **CI/CD in de praktijk**: een GitHub Actions-workflow schrijven, een self-hosted runner installeren en de logs van een mislukte run lezen om de fout te vinden.
- **Veilig omgaan met geheimen**: wachtwoorden en tokens horen niet in de code, maar in GitHub Secrets en omgevingsvariabelen.
- **Monitoring**: met healthchecks en Portainer zie je meteen welke container een probleem heeft, in plaats van zelf te moeten zoeken.
- **Foutzoeken op Linux**: logs bekijken met `docker logs`, het geheugengebruik van de VM opvolgen en begrijpen waarom een proces afgesloten wordt.

## 5. Wat zouden we volgende keer anders doen?

- **Vroeger op de VM testen.** We hebben lang enkel lokaal gewerkt, waardoor de meeste problemen pas bij de eerste deploy opdoken. Volgende keer zetten we de VM en de pipeline van in het begin op, zodat elke stap meteen ook op de server getest wordt.
- **Secrets en `.env` eerst klaarzetten.** Een lijst maken van alle variabelen die nodig zijn en die als eerste aanmaken in GitHub, vóór de eerste run.
- **Configuratie meteen in de repository bewaren.** Node-RED-flows en andere configuratie van bij het begin exporteren en in Git zetten, in plaats van ze in een Docker-volume te laten zitten.
- **Rekening houden met de beperkte resources van de VM.** Vooraf nagaan hoeveel geheugen de containers en tools nodig hebben.
- **Regelmatiger samen afstemmen.** Korte afspraken over hoe de onderdelen op elkaar aansluiten (topicnamen, dataformaat, poorten) voorkomen aanpassingen achteraf.
- **De README bijhouden tijdens het project** in plaats van alles op het einde te schrijven.
