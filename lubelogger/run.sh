#!/usr/bin/env bash
# Startskript der LubeLogger-App: verbindet die Datenordner mit /data,
# startet LubeLogger und nginx und beendet die App, wenn einer der beiden stirbt.
# Daneben läuft das MQTT-Programm für die Sensoren in Home Assistant.
set -uo pipefail

log() {
    echo "[LubeLogger-App] $*"
}

OPTIONS_FILE=/data/options.json

if [ ! -f "$OPTIONS_FILE" ]; then
    log "FEHLER: $OPTIONS_FILE fehlt – App-Optionen können nicht gelesen werden."
    exit 1
fi

LOCALE=$(jq -r '.locale // "de-DE"' "$OPTIONS_FILE")
log "Zahlen- und Datumsformat (locale): $LOCALE"

# Verbindet <ziel> per Symlink mit <quelle> unter /data.
# Vorhandene Daten werden nie gelöscht: ein nicht leerer Ordner stoppt die App.
verbinde() {
    local ziel=$1
    local quelle=$2

    if [ -L "$ziel" ]; then
        if [ "$(readlink "$ziel")" = "$quelle" ]; then
            log "$ziel ist bereits mit $quelle verbunden."
            return 0
        fi
        log "FEHLER: $ziel zeigt auf $(readlink "$ziel") statt auf $quelle."
        exit 1
    fi

    if [ -d "$ziel" ]; then
        if [ -z "$(ls -A "$ziel")" ]; then
            rmdir "$ziel"
        else
            log "FEHLER: $ziel ist ein nicht leerer Ordner. Nichts gelöscht – App wird gestoppt."
            exit 1
        fi
    elif [ -e "$ziel" ]; then
        log "FEHLER: $ziel existiert, ist aber kein Ordner. App wird gestoppt."
        exit 1
    fi

    mkdir -p "$(dirname "$ziel")"
    ln -s "$quelle" "$ziel"
    log "$ziel mit $quelle verbunden."
}

mkdir -p /data/lubelogger /data/dataprotection-keys
verbinde /App/data /data/lubelogger
verbinde /root/.aspnet/DataProtection-Keys /data/dataprotection-keys

# Mitgelieferte Themes anbieten. Vorhandene Dateien und die Auswahl bleiben unverändert.
themes_bereitstellen() {
    local ziel=/data/lubelogger/themes
    local zwischen=/data/lubelogger-theme.tmp
    local quelle name
    mkdir -p "$ziel" || return 1
    for quelle in /usr/share/lubelogger-app/themes/*.css; do
        [ -f "$quelle" ] || continue
        name=$(basename "$quelle")
        if [ -e "$ziel/$name" ]; then
            cmp -s "$quelle" "$ziel/$name" \
                || log "Theme $name ist schon vorhanden und weicht ab – bleibt unverändert."
            continue
        fi
        # Erst vollständig kopieren, dann umbenennen: nie eine halbe Datei
        cp "$quelle" "$zwischen" && mv "$zwischen" "$ziel/$name" || return 1
        log "Theme $name bereitgestellt."
    done
}
themes_bereitstellen || log "WARNUNG: Theme konnte nicht bereitgestellt werden. LubeLogger startet trotzdem."

# Mitgelieferte Übersetzungen anbieten. Eine vorhandene Datei wird nur ersetzt, wenn sie
# unverändert aus einer früheren Fassung der App stammt. Die Sprachauswahl bleibt, wie sie ist.
uebersetzungen_bereitstellen() {
    local ordner=/usr/share/lubelogger-app/uebersetzungen
    local ziel=/data/lubelogger/translations
    local zwischen=/data/lubelogger-uebersetzung.tmp
    local quelle name summe
    mkdir -p "$ziel" || return 1
    for quelle in "$ordner"/*.json; do
        [ -f "$quelle" ] || continue
        name=$(basename "$quelle")
        if [ -e "$ziel/$name" ]; then
            cmp -s "$quelle" "$ziel/$name" && continue
            summe=$(sha256sum < "$ziel/$name" | cut -d ' ' -f 1)
            if [ -z "$summe" ] || ! grep -q "^$summe  $name\$" "$ordner/frueher.sha256"; then
                log "Übersetzung $name ist schon vorhanden und weicht ab – bleibt unverändert."
                continue
            fi
        fi
        cp "$quelle" "$zwischen" && mv "$zwischen" "$ziel/$name" || return 1
        log "Übersetzung $name bereitgestellt."
    done
}
uebersetzungen_bereitstellen || log "WARNUNG: Übersetzung konnte nicht bereitgestellt werden. LubeLogger startet trotzdem."

# LubeLogger nur lokal erreichbar; der Zugriff läuft ausschließlich über nginx
export ASPNETCORE_URLS=http://127.0.0.1:8080
export LUBELOGGER_LOCALE_OVERRIDE="$LOCALE"
export LUBELOGGER_WEB_SOCKET=false

# Startet das MQTT-Programm und nach einem Absturz mit Pause neu. Es gehört nicht zu den
# Prozessen, deren Ende die App stoppt. Ein Stopp-Signal reicht die Schleife weiter.
mqtt_schleife() {
    local kind="" code
    trap 'kill -TERM "$kind" 2>/dev/null; wait "$kind" 2>/dev/null; exit 0' TERM INT
    while true; do
        python3 /usr/share/lubelogger-app/mqtt-sensoren.py &
        kind=$!
        wait "$kind"
        code=$?
        log "MQTT-Programm hat sich beendet (Code $code). Neustart in 30 Sekunden, LubeLogger läuft weiter."
        sleep 30 &
        kind=$!
        wait "$kind"
    done
}

cd /App || { log "FEHLER: /App fehlt."; exit 1; }

# LubeLogger und nginx brauchen das Supervisor-Token nicht: Damit ließe sich das
# MQTT-Passwort abfragen.
env -u SUPERVISOR_TOKEN -u HASSIO_TOKEN ./CarCareTracker &
LL_PID=$!
log "LubeLogger gestartet (PID $LL_PID)."

env -u SUPERVISOR_TOKEN -u HASSIO_TOKEN nginx -g 'daemon off;' &
NG_PID=$!
log "nginx gestartet (PID $NG_PID)."

# Nur ein ausdrückliches "false" schaltet ab; nach einem Update fehlt der Eintrag noch
MQ_PID=""
if [ "$(jq -r '.mqtt == false' "$OPTIONS_FILE")" = "true" ]; then
    log "MQTT: ausgeschaltet (App-Option „mqtt“)."
else
    mqtt_schleife &
    MQ_PID=$!
fi

stoppe_alle() {
    kill -TERM $MQ_PID "$LL_PID" "$NG_PID" 2>/dev/null
    wait $MQ_PID "$LL_PID" "$NG_PID" 2>/dev/null
}

beenden() {
    log "App wird beendet."
    stoppe_alle
    exit 0
}
trap beenden TERM INT

wait -n "$LL_PID" "$NG_PID"
CODE=$?
log "Ein Prozess hat sich beendet (Code $CODE) – App wird gestoppt."
stoppe_alle
if [ "$CODE" -eq 0 ]; then
    CODE=1
fi
exit "$CODE"
