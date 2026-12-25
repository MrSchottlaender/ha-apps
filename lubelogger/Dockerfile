# Basis: offizielles LubeLogger-Image, fest gepinnt (Update = diese Zeile ändern)
FROM ghcr.io/hargata/lubelogger:v1.7.5

# nginx (Ingress-Proxy) und jq (liest die App-Optionen)
RUN apt-get update \
 && apt-get install -y --no-install-recommends nginx jq \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /etc/nginx/sites-enabled/default

COPY nginx.conf /etc/nginx/nginx.conf
COPY run.sh /run.sh
# Browser-Helfer für Ingress-Pfade (nginx liefert ihn unter /__ha-ingress/helfer.js aus)
COPY ingress-helfer.js /usr/share/lubelogger-app/ingress-helfer.js
# Oberflächen-Helfer (Kopfzeile, Dezimalkomma), Adresse /__ha-ingress/oberflaeche.js
COPY oberflaechen-helfer.js /usr/share/lubelogger-app/oberflaechen-helfer.js
# Mitgeliefertes Theme; run.sh legt es beim Start in den Datenordner
COPY themes/ /usr/share/lubelogger-app/themes/
# Mitgelieferte deutsche Übersetzung; run.sh legt sie beim Start in den Datenordner
COPY uebersetzungen/ /usr/share/lubelogger-app/uebersetzungen/
COPY LICENSE-lovelace-ios-themes LICENSE-lubelog_translations /usr/share/lubelogger-app/

# Windows-Zeilenenden entfernen, Skript ausführbar machen, nginx-Konfiguration prüfen
RUN sed -i 's/\r$//' /run.sh \
 && chmod +x /run.sh \
 && nginx -t

WORKDIR /App
ENTRYPOINT ["/run.sh"]
# Upstream-CMD (./CarCareTracker) leeren, run.sh startet LubeLogger selbst
CMD []
