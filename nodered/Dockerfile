# Eigen Node-RED-image: flow en InfluxDB-node zitten erin,
# zodat Node-RED op elke machine (ook de studenten-VM) meteen werkt.
FROM nodered/node-red:latest

WORKDIR /usr/src/node-red

# Extra node voor InfluxDB installeren
RUN npm install --no-audit --no-fund --no-update-notifier node-red-contrib-influxdb

# Eigen userDir buiten /data (/data is in het basisimage een volume,
# waardoor een nieuwe flows.json anders niet altijd zou worden opgepikt)
RUN mkdir -p /usr/src/node-red/userdir
COPY --chown=node-red:node-red flows.json /usr/src/node-red/userdir/flows.json
COPY --chown=node-red:node-red start.sh /usr/src/node-red/start.sh

# Windows-regeleinden (CRLF) verwijderen, zodat het script ook werkt
# als het op Windows bewerkt werd
USER root
RUN sed -i 's/\r$//' /usr/src/node-red/start.sh \
 && chmod +x /usr/src/node-red/start.sh \
 && chown -R node-red:node-red /usr/src/node-red/userdir
USER node-red

# Healthcheck van het basisimage leest /data/settings.js, maar onze userDir
# staat elders. Daarom een eigen healthcheck: is de editor bereikbaar op 1880?
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD node -e "require('http').get('http://127.0.0.1:1880',r=>process.exit(r.statusCode<500?0:1)).on('error',()=>process.exit(1))"

ENTRYPOINT ["/usr/src/node-red/start.sh"]
