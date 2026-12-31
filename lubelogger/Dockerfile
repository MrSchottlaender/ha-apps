# Basis: offizielles LubeLogger-Image, fest gepinnt (Update = diese Zeile ändern)
FROM ghcr.io/hargata/lubelogger:v1.7.7

# nginx (Ingress-Proxy), jq (liest die App-Optionen),
# Python mit paho-mqtt (Sensoren für Home Assistant, Lizenz EPL-2.0/EDL-1.0)
RUN apt-get update \
 && apt-get install -y --no-install-recommends nginx jq python3 python3-paho-mqtt=1.6.1-1 \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /etc/nginx/sites-enabled/default

COPY nginx.conf /etc/nginx/nginx.conf
COPY run.sh /run.sh
# Browser-Helfer für Ingress-Pfade (nginx liefert ihn unter /__ha-ingress/helfer.js aus)
COPY ingress-helfer.js /usr/share/lubelogger-app/ingress-helfer.js
# Oberflächen-Helfer (Kopfzeile, Dezimalkomma), Adresse /__ha-ingress/oberflaeche.js
COPY oberflaechen-helfer.js /usr/share/lubelogger-app/oberflaechen-helfer.js
# Meldet die Fahrzeuge per MQTT an Home Assistant
COPY mqtt-sensoren.py /usr/share/lubelogger-app/mqtt-sensoren.py
# Mitgeliefertes Theme; run.sh legt es beim Start in den Datenordner
COPY themes/ /usr/share/lubelogger-app/themes/
# Mitgelieferte deutsche Übersetzung; run.sh legt sie beim Start in den Datenordner
COPY uebersetzungen/ /usr/share/lubelogger-app/uebersetzungen/
COPY LICENSE-lovelace-ios-themes LICENSE-lubelog_translations /usr/share/lubelogger-app/

# Windows-Zeilenenden entfernen, Skript ausführbar machen, Programm und nginx-Konfiguration prüfen
RUN sed -i 's/\r$//' /run.sh \
 && chmod +x /run.sh \
 && python3 -c "import ast, paho.mqtt.client; ast.parse(open('/usr/share/lubelogger-app/mqtt-sensoren.py', encoding='utf-8').read())" \
 && nginx -t

WORKDIR /App
ENTRYPOINT ["/run.sh"]
# Upstream-CMD (./CarCareTracker) leeren, run.sh startet LubeLogger selbst
CMD []
