# LubeLogger – Anleitung

LubeLogger ist ein Fahrzeugbuch für Wartungen, Reparaturen, Tankvorgänge, Kosten und Erinnerungen.
Diese App startet das offizielle LubeLogger-Image unverändert und macht es über die
Home-Assistant-Seitenleiste erreichbar.

> **Vorabversion 0.3.0:** Die Oberfläche funktioniert über die Seitenleiste, ist aber noch
> nicht vollständig getestet (siehe „Bekannte Grenzen“). Bitte noch keine echten Daten eingeben.

## Installation

1. Einstellungen → Apps → App-Store → ⋮ → Repositories: die Adresse dieses Repos hinzufügen.
2. Im App-Store „LubeLogger“ auswählen und installieren. Home Assistant baut die App dabei
   selbst; das kann einige Minuten dauern.
3. Die App starten und „In Seitenleiste anzeigen“ einschalten.
4. In der Seitenleiste erscheint der Eintrag „Fahrzeuge“.

## Optionen

| Option | Standard | Bedeutung |
|---|---|---|
| `locale` | `de-DE` | Zahlen-, Datums- und Währungsformat (z. B. `de-DE`, `de-AT`, `en-US`). Ändert **nicht** die Sprache der Oberfläche. |

Ein ungültiger Wert (z. B. `de_DE` mit Unterstrich) wird von Home Assistant abgelehnt.

## Ersteinrichtung

- In LubeLogger unter Einstellungen die Option **„Enable Authentication“ (Authentifizierung
  aktivieren) ausgeschaltet lassen.** Die Zugangskontrolle übernimmt Home Assistant.
- Wichtig: Jeder HA-Nutzer, der die Seitenleiste „Fahrzeuge“ öffnen kann, hat in LubeLogger
  volle Administratorrechte. Alle teilen sich dieselben Fahrzeuge.
- Einstellungen im LubeLogger-„Server Settings Configurator“ haben Vorrang vor den App-Optionen
  (z. B. für das Zahlenformat). Im Zweifel dort nichts ändern.

## Daten und Backup

- Alle LubeLogger-Daten (Datenbank, Bilder, Dokumente, Einstellungen, Übersetzungen, Themes)
  und die Schlüssel für Anmelde-Cookies liegen im Datenordner der App.
- Dieser Ordner ist im Home-Assistant-Backup enthalten. Die App wird für ein Backup kurz
  gestoppt (`backup: cold`), damit die Datenbank in einem sauberen Zustand gesichert wird.

## Bekannte Grenzen

- Nur Architektur amd64.
- Kein Zugriff über einen eigenen Port oder von außerhalb von Home Assistant.
- Die Oberfläche ist vorerst Englisch.
- Live-Aktualisierung zwischen mehreren offenen Browsern (WebSocket) ist ausgeschaltet.
- Hochgeladene Dateien dürfen höchstens 100 MB groß sein.
- „Copy Link Address“ bei Anhängen und das Kopieren eines Pfads auf der API-Seite liefern nur
  den Pfad (z. B. `/documents/…`) ohne die Home-Assistant-Adresse.
- QR-Codes enthalten die interne Seitenleisten-Adresse von Home Assistant. Sie funktionieren nur
  auf Geräten, die in Home Assistant angemeldet sind.

## Fehlersuche

Im Reiter „Protokoll“ der App müssen nach dem Start diese Zeilen stehen:

- `LubeLogger gestartet`
- `nginx gestartet`
- `Now listening on: http://127.0.0.1:8080`

Erscheint die Seite ohne Farben und Formatierung oder reagieren Schaltflächen nicht: App neu
starten und die Seite im Browser neu laden (Strg+F5).

Ein in LubeLogger gewähltes Theme gilt nach dem automatischen Neuladen der Seite. In anderen
offenen Browsern die Seite einmal neu laden. Die App bringt noch kein eigenes Theme mit.

Ein Theme immer unter einem neuen Dateinamen hochladen oder das alte vorher löschen. Bei gleichem
Namen behält LubeLogger die alte Datei.

Beim allerersten Start legt LubeLogger seine Ordner an (Zeilen „Created … directory“). Bei
späteren Starts fehlen diese Zeilen – das ist richtig.

Häufige Meldungen:

| Meldung | Bedeutung |
|---|---|
| `… ist ein nicht leerer Ordner. Nichts gelöscht – App wird gestoppt.` | Die App wollte einen Datenordner verbinden, dort lagen aber schon Dateien. Es wurde nichts gelöscht. Bitte ein Problem im Repo melden. |
| `Ein Prozess hat sich beendet (Code …) – App wird gestoppt.` | LubeLogger oder nginx ist abgestürzt. Die Zeilen davor im Protokoll zeigen den Grund. |
| `… options.json fehlt` | Die App-Optionen konnten nicht gelesen werden. App neu starten. |
| `Storing keys in a directory '/root/.aspnet/DataProtection-Keys' that may not be persisted outside of the container …` | Harmlos. Allgemeiner Hinweis von ASP.NET Core. Die App leitet diesen Ordner in ihren Datenordner um; die Schlüssel bleiben bei Neustart und Update erhalten und sind im Backup. |
| `Created translations directory` erscheint beim ersten Start zweimal | Harmlos. Schreibfehler in LubeLogger: Beim Anlegen des Ordners `temp` wird der falsche Name ausgegeben. Alle Ordner werden richtig angelegt. |
