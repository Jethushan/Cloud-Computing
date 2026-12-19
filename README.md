# Smart Sensor Gateway

Cloud computing opdracht – VIVES Bachelor Elektronica-ICT – academiejaar 2025–2026

Een containergebaseerde edge-gateway die sensordata (een gesimuleerde game-controller) verzamelt via MQTT, valideert met Node-RED, opslaat in InfluxDB en visualiseert in een dashboard. De volledige stack draait in Docker, wordt beheerd met Portainer en wordt bij elke push automatisch uitgerold op de studenten-VM via GitHub Actions.

---

## Inhoud

1. [Architectuur](#1-architectuur)
2. [Services en poorten](#2-services-en-poorten)
3. [Installatie](#3-installatie)
4. [Werking](#4-werking)
5. [Docker Compose](#5-docker-compose)
6. [Monitoring en beheer](#6-monitoring-en-beheer)
7. [CI/CD](#7-cicd)
8. [Bonussen](#8-bonussen)
9. [Projectstructuur](#9-projectstructuur)
10. [Ontwikkeld door](#10-ontwikkeld-door)

---

## 1. Architectuur

```
 ┌──────────────┐  MQTT (login)  ┌──────────────┐  MQTT (login)  ┌──────────────┐   HTTP + token  ┌──────────────┐
 │  controller  │ ─────────────▶ │  mosquitto   │ ─────────────▶ │   nodered    │ ──────────────▶ │   influxdb   │
 │   (Python)   │  publish       │   (broker)   │  subscribe     │ (validatie)  │  enkel geldige  │ (tijdreeks-  │
 │ data-generator│ 2 topics      │   :1883      │  gateway/#     │   :1880      │  metingen       │  databank)   │
 └──────────────┘                └──────────────┘                └──────────────┘                 │   :8086      │
                                                                                                    └──────────────┘
                                ┌──────────────┐
                                │  portainer   │  beheer en monitoring van alle containers  (:9443)
                                └──────────────┘

          Alle containers draaien in één Docker-netwerk: gateway-net
```

| Component | Technologie | Rol |
|---|---|---|
| **controller** | Python 3.12 + paho-mqtt | Simuleert een game-controller (joystick + 2 knoppen) en publiceert elke seconde naar MQTT |
| **mosquitto** | Eclipse Mosquitto 2 | MQTT-broker, ontvangt en verdeelt de berichten. Alleen ingelogde clients toegelaten |
| **nodered** | Node-RED (eigen image) | Leest MQTT in, valideert de data in een eigen function-node, schrijft enkel geldige metingen weg |
| **influxdb** | InfluxDB 2 | Tijdreeksdatabank: opslag van de metingen + dashboard |
| **portainer** | Portainer CE | Webinterface om de containers, de stack, images en volumes te beheren en te monitoren |

De containers communiceren via hun **servicenaam** (bv. `mosquitto:1883`, `http://influxdb:8086`) binnen het eigen netwerk `gateway-net`.

---

## 2. Services en poorten

| Service | URL | Login |
|---|---|---|
| Node-RED | `http://<host>:1880` | – |
| InfluxDB | `http://<host>:8086` | `INFLUX_USER` / `INFLUX_PASSWORD` |
| Portainer | `https://<host>:9443` | admin-account aangemaakt bij eerste start |
| MQTT-broker | `<host>:1883` | `MQTT_USER` / `MQTT_PASSWORD` |

`<host>` is `localhost` bij een lokale installatie, of het IP-adres van de studenten-VM.

---

## 3. Installatie

### 3.1 Lokaal (ontwikkeling)

Vereisten: Git en Docker (Docker Desktop of Docker Engine met de Compose-plugin).

```bash
git clone https://github.com/Jethushan/Cloud-Computing.git
cd Cloud-Computing

# Geheimen instellen (dit bestand staat in .gitignore en komt nooit in Git)
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# Open .env en vul eigen waarden in

docker compose up -d --build
docker compose ps
```

Inhoud van `.env`:

| Variabele | Betekenis | Opmerking |
|---|---|---|
| `INFLUX_USER` | admin-gebruiker van InfluxDB | |
| `INFLUX_PASSWORD` | wachtwoord van InfluxDB | minstens 8 tekens |
| `INFLUX_ORG` | organisatie in InfluxDB | moet `vives` zijn (zo staat het in de flow) |
| `INFLUX_BUCKET` | bucket voor de metingen | moet `sensordata` zijn (zo staat het in de flow) |
| `INFLUX_TOKEN` | API-token, gebruikt door Node-RED | |
| `MQTT_USER` | gebruiker voor de MQTT-broker | |
| `MQTT_PASSWORD` | wachtwoord voor de MQTT-broker | |

InfluxDB gebruikt de `INFLUX_*`-waarden enkel bij de **eerste** start om zichzelf in te stellen. Wie ze achteraf wijzigt, moet het volume opnieuw aanmaken met `docker compose down -v` (dit wist de data).

Na de eerste start: in InfluxDB het dashboard importeren via **Dashboards → Create Dashboard → Import Dashboard → `influxdb/dashboard.json`**.

### 3.2 Studenten-VM (productie)

De studenten-VM is een **Ubuntu Server-VM in Hyper-V** op de laptop van een groepslid. Ze krijgt via de Hyper-V *Default Switch* internettoegang en een IP-adres uit het bereik `172.x.x.x`; dat adres kan na een herstart van de laptop veranderen. Voor de CI/CD maakt dat niet uit, omdat de runner zelf de verbinding met GitHub legt. De VM moet wel **aanstaan** om een deploy uit te voeren: staat ze uit, dan wacht de deploy-job (maximaal 24 uur) tot de runner weer online is. Tip: stel in Hyper-V bij de VM *Automatische startactie → Altijd automatisch starten* in, zodat ze mee opstart met de laptop.

De VM wordt **niet** manueel bijgewerkt: dat gebeurt via de CI/CD-pipeline (zie [hoofdstuk 7](#7-cicd)). Eenmalige voorbereiding:

1. **VM aanmaken** in Hyper-V: Ubuntu Server 26.04 LTS, Generatie 2, 2 vCPU, ±2–3 GB RAM, 40 GB schijf, netwerk *Default Switch*, OpenSSH-server geïnstalleerd.
2. **Volledige schijf in gebruik nemen** (de installer gebruikt standaard maar een deel):
   ```bash
   sudo lvextend -r -l +100%FREE /dev/ubuntu-vg/ubuntu-lv
   ```
3. **Docker installeren**:
   ```bash
   curl -fsSL https://get.docker.com | sh
   sudo usermod -aG docker $USER      # daarna opnieuw inloggen
   ```
4. **GitHub Secrets** aanmaken in de repo (*Settings → Secrets and variables → Actions*): `INFLUX_USER`, `INFLUX_PASSWORD`, `INFLUX_ORG`, `INFLUX_BUCKET`, `INFLUX_TOKEN`, `MQTT_USER`, `MQTT_PASSWORD`.
5. **Self-hosted runner installeren** (*Settings → Actions → Runners → New self-hosted runner → Linux x64*), de getoonde commando's uitvoeren en de runner als service installeren:
   ```bash
   sudo ./svc.sh install
   sudo ./svc.sh start
   ```

Vanaf dan rolt elke push naar `main` automatisch uit op de VM.

---

## 4. Werking

### 4.1 Data-generatie (Python)

`controller/controller.py` simuleert elke seconde (instelbaar met `INTERVAL`) een game-controller:

- **Joystick**: `x` en `y` tussen **-100 en 100**, met kleine stapjes zodat de beweging realistisch verloopt.
- **Knoppen**: `a` en `b` zijn `0` (los) of `1` (ingedrukt).

De controller logt in op de broker met `MQTT_USER` / `MQTT_PASSWORD` en probeert opnieuw te verbinden als de broker (nog) niet bereikbaar is.

### 4.2 MQTT-communicatie

Twee topics, als JSON:

| Topic | Voorbeeld payload |
|---|---|
| `gateway/controller/joystick` | `{"device": "ctrl01", "x": -7, "y": -1, "ts": 1797677847.97}` |
| `gateway/controller/buttons` | `{"device": "ctrl01", "a": 1, "b": 0, "ts": 1797677847.97}` |

Node-RED abonneert zich met de wildcard `gateway/#` op beide topics.

### 4.3 Dataverwerking (Node-RED)

![Node-RED flow](docs/screenshots/nodered-flow.png)

Flow: **mqtt in** (`gateway/#`) → **function-node "Validatie"** (2 uitgangen) → uitgang 1: **InfluxDB** + debug *geldig*, uitgang 2: debug *fout*.

De zelfgeschreven function-node **valideert** en **filtert**:

- payload moet een JSON-object zijn;
- **joystick**: `x` en `y` moeten getallen zijn tussen -100 en 100;
- **knoppen**: `a` en `b` moeten exact 0 of 1 zijn;
- onbekende topics worden geweigerd.

Geldige metingen worden omgezet naar het formaat van de InfluxDB-node (`[velden, tags]`, met `device` als tag en de measurement `joystick` of `buttons`) en naar uitgang 1 gestuurd. Ongeldige metingen gaan naar uitgang 2 en komen **nooit** in de databank.

**Test:** een foute meting (`{"device":"ctrl01","x":500,"y":"abc"}`) gepubliceerd op `gateway/controller/joystick` komt bij *fout* terecht en niet in InfluxDB.

![Debug geldig en fout](docs/screenshots/nodered-debug.png)

De flow staat in `nodered/flows.json` en wordt mee in het Node-RED-image gebouwd. Wijzigingen in de editor exporteer je naar dat bestand en commit je in Git.

### 4.4 Opslag en visualisatie (InfluxDB)

Bucket `sensordata` in de organisatie `vives`, met de measurements `joystick` (velden `x`, `y`) en `buttons` (velden `a`, `b`), tag `device`.

Het dashboard (`influxdb/dashboard.json`) bevat:

| Cel | Type | Inhoud |
|---|---|---|
| Joystick live | Graph | x en y van de laatste minuten |
| Buttons live | Graph (step) | a (0–1) en b (verschoven naar 1,5–2,5 voor leesbaarheid) |
| Joystick gemiddelde 1u / 24u | Table | `mean()` van x en y over het laatste uur / de laatste 24 uur |
| Knoppen % ingedrukt 1u / 24u | Table | gemiddelde van de 0/1-waarden × 100 = percentage van de tijd dat de knop ingedrukt was |

Voorbeeldquery (joystick, gemiddelde over 1 uur):

```flux
from(bucket: "sensordata")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "joystick")
  |> filter(fn: (r) => r._field == "x" or r._field == "y")
  |> mean()
  |> group()
  |> keep(columns: ["_field", "_value"])
```

![InfluxDB dashboard](docs/screenshots/influxdb-dashboard.png)

Het dashboard ververst automatisch elke 5 seconden.

---

## 5. Docker Compose

`docker-compose.yml` start de volledige stack met één commando en orkestreert:

- **eigen images**: `controller` en `nodered` worden gebouwd uit hun eigen `Dockerfile`;
- **standaardimages**: `eclipse-mosquitto:2`, `influxdb:2`, `portainer/portainer-ce`;
- **configuratiebestanden**: `mosquitto/config/mosquitto.conf`, `nodered/flows.json`;
- **een eigen netwerk** `gateway-net`;
- **volumes** voor persistente data: `influxdb-data` (metingen en dashboards) en `portainer-data`;
- **geheimen via `.env`**, zodat er geen wachtwoorden in Git staan;
- **opstartvolgorde** met `depends_on: condition: service_healthy`: controller en Node-RED starten pas als de broker en InfluxDB gezond zijn;
- **`restart: unless-stopped`**: containers starten automatisch opnieuw na een crash of een herstart van de VM.

### Eigen Node-RED-image

`nodered/Dockerfile` bouwt een image met:

- de node `node-red-contrib-influxdb` al geïnstalleerd;
- de flow `flows.json` erin gekopieerd;
- het startscript `start.sh`, dat de geheimen (`INFLUX_TOKEN`, `MQTT_USER`, `MQTT_PASSWORD`) bij het opstarten als credentials voor de config-nodes klaarzet.

Zo werkt Node-RED op elke machine meteen, zonder manuele configuratie in de editor.

Handige commando's:

```bash
docker compose up -d --build     # bouwen en starten
docker compose ps                # status
docker compose logs -f nodered   # logs van één service
docker compose down              # stoppen (volumes blijven)
```

---

## 6. Monitoring en beheer

- **InfluxDB-dashboard**: live weergave van de joystick- en knopwaarden (zie 4.4).
- **Portainer** (`https://<host>:9443`): overzicht van de stack, containers, images, volumes en netwerken, met de gezondheidsstatus per container.
- **Healthchecks** (bonus, zie 8.2): Docker en Portainer tonen per container of hij *healthy* is.

![Portainer dashboard](docs/screenshots/portainer.png)

---

## 7. CI/CD

De pipeline staat in `.github/workflows/deploy.yml` en draait via **GitHub Actions**.

### 7.1 Overzicht

```
 Ontwikkelaar               GitHub                                   Studenten-VM
 ────────────               ──────                                   ────────────
 git push  ───────────▶  workflow start
                          │
                          ├─ Job 1: Build & test  (runner van GitHub)
                          │     compose controleren, images bouwen
                          │
                          │  geslaagd?  (needs: build)
                          │
                          └─ Job 2: Deploy   ◀──── self-hosted runner vraagt zelf
                                                   naar werk (uitgaande verbinding)
                                             ────▶ .env uit GitHub Secrets
                                                   docker compose down
                                                   docker compose up -d --build --wait
                                                   controle: alles healthy?
```

### 7.2 Triggers

| Gebeurtenis | Build & test | Deploy |
|---|---|---|
| Push naar `main` | ✅ | ✅ |
| Pull request naar `main` | ✅ | ❌ (overgeslagen) |
| Manueel (*Run workflow*) | ✅ | ✅ |

### 7.3 Job 1 – Build & test (Continuous Integration)

Draait op een runner van GitHub (`ubuntu-latest`):

1. code ophalen;
2. test-`.env` maken uit `.env.example`;
3. `docker compose config` – controleert of het compose-bestand geldig is;
4. `docker compose build` – bouwt de images van `controller` en `nodered`.

Faalt een stap, dan wordt de job rood, is de fout zichtbaar in het log van GitHub Actions en wordt er **niet** gedeployed.

### 7.4 Job 2 – Deploy naar studenten-VM (Continuous Deployment)

Draait op de **self-hosted runner** op de studenten-VM (`runs-on: self-hosted`), enkel als job 1 geslaagd is:

1. code ophalen op de VM;
2. `.env` aanmaken uit de **GitHub Secrets**;
3. `docker compose down` – bestaande containers stoppen en verwijderen;
4. `docker compose up -d --build --wait` – nieuwe images bouwen, de stack opnieuw starten en **wachten tot alle containers healthy zijn**;
5. controle van de status; bij een gestopte of unhealthy container worden de logs getoond en faalt de job;
6. oude images opruimen.

Volumes blijven bewaard, dus de metingen in InfluxDB en de Portainer-instellingen overleven elke deploy.

### 7.5 Waarom een self-hosted runner?

De opdracht verbiedt een verbinding van GitHub **naar** de VM. De runner is een service op de VM die zelf een **uitgaande** verbinding met GitHub openhoudt, nieuwe jobs ophaalt en ze lokaal uitvoert. GitHub kent het IP-adres van de VM niet en er hoeft geen enkele poort open te staan. De runner draait als systemd-service en start mee op met de VM.

### 7.6 Aangetoonde werking

| Run | Situatie | Resultaat |
|---|---|---|
| Pull request *Test fout* | bewuste fout in `controller/Dockerfile` (`RUN dit-commando-bestaat-niet`) | Build ❌, fout zichtbaar in het log (`Dockerfile:7`), deploy overgeslagen |
| #4 | MQTT-secrets nog niet aangemaakt | Deploy ❌: Mosquitto start niet, foute configuratie tegengehouden |
| #3, #5 | normale push naar `main` | Build ✅ + deploy ✅ in ±1 minuut, zonder manuele tussenkomst |

![GitHub Actions runs](docs/screenshots/actions-runs.png)

Pull request met de bewuste fout: de build faalt zichtbaar, de deploy wordt overgeslagen.

![Pull request met gefaalde check](docs/screenshots/actions-pullrequest.png)

Foutmelding in het log van de build:

![Foutmelding in de build](docs/screenshots/actions-fout.png)
![Self-hosted runner](docs/screenshots/runner.png)

---

## 8. Bonussen

### 8.1 Bonus 1 – Beveiliging: MQTT-authenticatie

Standaard aanvaardt Mosquitto anonieme verbindingen. In dit project niet meer:

- `mosquitto.conf`: `allow_anonymous false` en een `password_file`;
- het wachtwoordbestand wordt bij elke start gemaakt met `mosquitto_passwd` uit `MQTT_USER` / `MQTT_PASSWORD`, zodat er geen wachtwoord in Git staat;
- de controller en Node-RED loggen in met dezelfde gegevens (via `.env` / GitHub Secrets).

Test: een client zonder of met een fout wachtwoord krijgt `Connection Refused: not authorised`. Om met MQTT Explorer te verbinden moet je gebruikersnaam en wachtwoord invullen.

### 8.2 Bonus 2 – Monitoring: healthchecks

Elke container (behalve Portainer, waarvan het image geen tools bevat om een controle uit te voeren) heeft een healthcheck:

| Container | Controle |
|---|---|
| mosquitto | een ingelogde client ontvangt een bericht op `$SYS/broker/uptime` |
| influxdb | `influx ping` antwoordt |
| controller | er werd de laatste 15 seconden data verstuurd (heartbeat-bestand) |
| nodered | de editor antwoordt op poort 1880 |

Gevolgen:

- Docker en Portainer tonen per container *healthy* / *unhealthy*;
- controller en Node-RED starten pas als broker en databank gezond zijn;
- de deploy in GitHub Actions faalt als niet alles gezond wordt (`--wait`).

![Healthy containers](docs/screenshots/docker-ps-healthy.png)

---

## 9. Projectstructuur

```
Cloud-Computing/
├── .github/workflows/deploy.yml   CI/CD-pipeline
├── controller/
│   ├── controller.py              data-generator
│   ├── requirements.txt
│   └── Dockerfile                 image + healthcheck
├── mosquitto/config/
│   └── mosquitto.conf             broker met verplichte login
├── nodered/
│   ├── flows.json                 Node-RED flow (validatie)
│   ├── start.sh                   zet geheimen als credentials klaar
│   └── Dockerfile                 eigen image + healthcheck
├── influxdb/
│   └── dashboard.json             export van het InfluxDB-dashboard
├── docs/screenshots/              screenshots voor deze documentatie
├── docker-compose.yml             volledige stack
├── .env.example                   voorbeeld van de geheimen
├── .gitattributes                 LF-regeleinden voor shellscripts
├── .gitignore                     .env en .venv blijven buiten Git
├── README.md
└── REFLECTIE.md                   reflectie en taakverdeling
```

---

## 10. Ontwikkeld door

Roeddy Bodja Mbengi, Jethushan Jeyaranjan en Jarne Boodts, voor het opleidingsonderdeel Cloud Computing (VIVES). De taakverdeling staat in [REFLECTIE.md](REFLECTIE.md).
