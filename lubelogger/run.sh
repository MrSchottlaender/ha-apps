#!/usr/bin/env bash
# Startskript der LubeLogger-App: verbindet die Datenordner mit /data,
# startet LubeLogger und nginx und beendet die App, wenn einer der beiden stirbt.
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

cd /App || { log "FEHLER: /App fehlt."; exit 1; }

./CarCareTracker &
LL_PID=$!
log "LubeLogger gestartet (PID $LL_PID)."

nginx -g 'daemon off;' &
NG_PID=$!
log "nginx gestartet (PID $NG_PID)."

beenden() {
    log "App wird beendet."
    kill -TERM "$LL_PID" "$NG_PID" 2>/dev/null
    wait "$LL_PID" "$NG_PID" 2>/dev/null
    exit 0
}
trap beenden TERM INT

wait -n "$LL_PID" "$NG_PID"
CODE=$?
log "Ein Prozess hat sich beendet (Code $CODE) – App wird gestoppt."
kill -TERM "$LL_PID" "$NG_PID" 2>/dev/null
wait "$LL_PID" "$NG_PID" 2>/dev/null
if [ "$CODE" -eq 0 ]; then
    CODE=1
fi
exit "$CODE"
