# LubeLogger – Anleitung

LubeLogger ist ein Fahrzeugbuch für Wartungen, Reparaturen, Tankvorgänge, Kosten und Erinnerungen.
Diese App startet das offizielle LubeLogger-Image unverändert und macht es über die
Home-Assistant-Seitenleiste erreichbar.

> **Vorabversion 0.4.1:** Die Oberfläche funktioniert über die Seitenleiste, ist aber noch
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

### Deutsche Oberfläche

Die App bringt eine nahezu vollständige deutsche Übersetzung mit. Sie ist nicht vorausgewählt:
In LubeLogger „Settings“ öffnen und bei „Language“ den Eintrag „deutsch (KOMPLETT)“ auswählen
(Datei `Deutsch-komplett`, die Schreibweise hängt vom Zahlenformat ab).

- **Eigene Änderungen bleiben:** Eine vorhandene Datei mit demselben Namen überschreibt die App
  nur, wenn sie unverändert aus einer früheren Fassung der App stammt.
- **Löschen:** Eine gelöschte Übersetzung legt die App beim nächsten Start wieder an.
- Andere Sprachen lassen sich weiter in LubeLogger herunterladen: „Settings“ → „Admin“ →
  „Manage Languages“ → „Get Translations“. Dafür braucht Home Assistant Internet.

## Theme

Die App bringt das Theme `ios-dark-blue-v6` mit (dunkle Oberfläche im iOS-Stil). Es ist nicht
vorausgewählt. So wird es eingeschaltet: in LubeLogger unter Einstellungen den „Color Mode“ auf
„Dark“ stellen und bei „Theme“ `ios-dark-blue-v6` wählen.

- **Selbst hochgeladenes Theme mit demselben Namen:** Die App überschreibt es nie. Damit die
  mitgelieferte Datei benutzt wird, die hochgeladene vor dem Update in LubeLogger löschen
  (Papierkorb neben der Theme-Auswahl) und das Theme nach dem Update neu auswählen. LubeLogger
  setzt die Auswahl beim Löschen auf „Default“ zurück.
- **Neue Version des Themes:** Sie erscheint nach einem App-Update als zusätzlicher Eintrag. Die
  bisherige Version und die Auswahl bleiben unverändert; die alte kann danach gelöscht werden.
- **Löschen:** Wird die aktuelle mitgelieferte Version gelöscht, legt die App sie beim nächsten
  Start wieder an. Die Auswahl bleibt dabei auf „Default“.
- **Hintergrundbild:** Der Browser lädt es direkt von `cdn.jsdelivr.net`. Der Anbieter erfährt
  dabei die Internetadresse des Geräts. Ohne Internet erscheint stattdessen ein Farbverlauf.
- Das Theme blendet auf der Fahrzeugübersicht den Bereich „Benutzer“ aus, weil er ohne
  LubeLogger-Anmeldung keine Funktion hat.

## Anpassungen der Oberfläche

Die App ändert einige Kleinigkeiten im Browser. LubeLogger selbst bleibt unverändert.

- **Kopfzeile der Fahrzeugseite:** Der Pfeil links führt zur Garage. Ein Klick auf Bild oder Name
  öffnet das Dashboard des Fahrzeugs. „Bearbeiten“ steht am Handy im Menü, am PC und Tablet am
  Stift neben dem Namen.
- **Punkt als Komma:** Verwendet das Zahlenformat ein Komma (z. B. `de-DE`), wird ein getippter
  Punkt in Dezimalfeldern zum Komma: `33.07` wird zu `33,07`. LubeLogger würde daraus sonst ohne
  Warnung 3307 machen. Ausgenommen ist das Feld zum Erhöhen des Kilometerstands, denn dort werden
  ganze Zahlen eingetragen.
- **Handy-Menü:** Der Seiteninhalt behält beim Öffnen des Menüs seine Breite.
- **Fahrzeugfoto:** JPEG-Fotos werden vor dem Hochladen auf höchstens 1280 Pixel (längste Seite)
  verkleinert. Kameradaten und Aufnahmeort entfallen dabei. Kleinere Fotos und PNG-Dateien bleiben
  unverändert. Ist in LubeLogger „Resize Vehicle Thumbnails“ eingeschaltet, gilt stattdessen diese
  Einstellung.
- **Fotos im Browser:** Der Browser behält Fahrzeugfotos 7 Tage, damit sie nicht bei jedem
  Seitenaufruf neu geladen werden. Ein neu hochgeladenes Foto erscheint trotzdem sofort.

Fotos, die vor Version 0.4.1 hochgeladen wurden, bleiben groß. Zum Verkleinern das Fahrzeug
bearbeiten und das Foto einmal neu hochladen.

## Daten und Backup

- Alle LubeLogger-Daten (Datenbank, Bilder, Dokumente, Einstellungen, Übersetzungen, Themes)
  und die Schlüssel für Anmelde-Cookies liegen im Datenordner der App.
- Dieser Ordner ist im Home-Assistant-Backup enthalten. Die App wird für ein Backup kurz
  gestoppt (`backup: cold`), damit die Datenbank in einem sauberen Zustand gesichert wird.

## Bekannte Grenzen

- Nur Architektur amd64.
- Kein Zugriff über einen eigenen Port oder von außerhalb von Home Assistant.
- Live-Aktualisierung zwischen mehreren offenen Browsern (WebSocket) ist ausgeschaltet.
- Tausenderpunkte in Dezimalfeldern weglassen: `1.234` wird zu `1,234`. Mit Nachkommastellen
  stimmt es (`1.234,56` wird zu `1234,56`).
- Hochgeladene Dateien dürfen höchstens 100 MB groß sein.
- „Copy Link Address“ bei Anhängen und das Kopieren eines Pfads auf der API-Seite liefern nur
  den Pfad (z. B. `/documents/…`) ohne die Home-Assistant-Adresse.
- QR-Codes gibt es nicht. Sie enthielten die interne Seitenleisten-Adresse von Home Assistant, die
  auf anderen Geräten nicht funktioniert. Die App blendet das Symbol in den Dialogen deshalb aus.

## Fehlersuche

Im Reiter „Protokoll“ der App müssen nach dem Start diese Zeilen stehen:

- `LubeLogger gestartet`
- `nginx gestartet`
- `Now listening on: http://127.0.0.1:8080`

Erscheint die Seite ohne Farben und Formatierung oder reagieren Schaltflächen nicht: App neu
starten und die Seite im Browser neu laden (Strg+F5).

Ein in LubeLogger gewähltes Theme gilt nach dem automatischen Neuladen der Seite. In anderen
offenen Browsern die Seite einmal neu laden.

Ein Theme immer unter einem neuen Dateinamen hochladen oder das alte vorher löschen. Bei gleichem
Namen behält LubeLogger die alte Datei.

Beim allerersten Start legt LubeLogger seine Ordner an (Zeilen „Created … directory“). Bei
späteren Starts fehlen diese Zeilen – das ist richtig.

Häufige Meldungen:

| Meldung | Bedeutung |
|---|---|
| `… ist ein nicht leerer Ordner. Nichts gelöscht – App wird gestoppt.` | Die App wollte einen Datenordner verbinden, dort lagen aber schon Dateien. Es wurde nichts gelöscht. Bitte ein Problem im Repo melden. |
| `Ein Prozess hat sich beendet (Code …) – App wird gestoppt.` | LubeLogger oder nginx ist abgestürzt. Die Zeilen davor im Protokoll zeigen den Grund. |
| `Theme … ist schon vorhanden und weicht ab – bleibt unverändert.` | Es gibt schon ein Theme mit diesem Namen, z. B. ein selbst hochgeladenes. Die App lässt es in Ruhe. Was zu tun ist, steht im Abschnitt „Theme“. |
| `Übersetzung … ist schon vorhanden und weicht ab – bleibt unverändert.` | Es gibt schon eine geänderte Übersetzung mit diesem Namen. Die App lässt sie in Ruhe. Für die mitgelieferte Fassung die vorhandene löschen und die App neu starten. |
| `… options.json fehlt` | Die App-Optionen konnten nicht gelesen werden. App neu starten. |
| `Storing keys in a directory '/root/.aspnet/DataProtection-Keys' that may not be persisted outside of the container …` | Harmlos. Allgemeiner Hinweis von ASP.NET Core. Die App leitet diesen Ordner in ihren Datenordner um; die Schlüssel bleiben bei Neustart und Update erhalten und sind im Backup. |
| `Created translations directory` beim ersten Start | Harmlos. Schreibfehler in LubeLogger: Gemeint ist der Ordner `temp`. Alle Ordner werden richtig angelegt. |
