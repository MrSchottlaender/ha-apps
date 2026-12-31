# Changelog

## 0.5.1 – 2026-12-31

- Anhänge mit großgeschriebener Endung (z. B. `.JPG`) lassen sich jetzt hochladen
- Beträge mit mehr als drei Nachkommastellen werden angenommen
- Fahrzeugfoto: Nur noch `.jpg`, `.jpeg` und `.png` möglich. Andere Formate werden ohne Meldung abgelehnt
- Bekannt, neu mit dieser Version: Ein inzwischen gelöschtes Ersatzteil lässt sich nicht mehr aus einem
  Eintrag entfernen (Fehler in LubeLogger, siehe Dokumentation, „Bekannte Grenzen“)
- LubeLogger 1.7.7 (bisher 1.7.5), mit Sicherheitskorrekturen

## 0.5.0 – 2026-12-25

- Neu: Jedes Fahrzeug erscheint per MQTT als Gerät mit Sensoren in Home Assistant (Kilometerstand,
  Kosten, Verbrauch, letztes Tanken, Erinnerungen). Nur lesend, keine Benachrichtigungen
- Voraussetzung ist ein MQTT-Broker in Home Assistant; ohne Broker läuft die App wie bisher
- Neue Optionen: `mqtt` (Standard: an) und `currency` (nur falls die Währung nicht erkannt wird)
- Nahezu vollständige deutsche Übersetzung `Deutsch-komplett` wird mitgeliefert und steht zur Auswahl
- QR-Symbol in den Dialogen ausgeblendet: Der Code führte zu einer Seite, die sich nicht öffnen lässt
- LubeLogger 1.7.5 (unverändert)

## 0.4.1 – 2026-12-24

- Fahrzeugfoto: JPEG-Fotos werden vor dem Hochladen auf höchstens 1280 Pixel verkleinert
- Fahrzeugfoto: Der Browser behält Fotos 7 Tage und lädt sie nicht mehr bei jedem Seitenaufruf neu
- Hinweis: Schon hochgeladene Fotos bleiben groß; einmal neu hochladen (Fahrzeug bearbeiten)
- Handy-Menü: Der Seiteninhalt schrumpft beim Öffnen nicht mehr zusammen
- LubeLogger 1.7.5 (unverändert)

## 0.4.0 – 2026-12-24

- Theme `ios-dark-blue-v6` wird mitgeliefert und steht ohne Hochladen zur Auswahl
- Hinweis: Ein selbst hochgeladenes `ios-dark-blue-v6` vor dem Update löschen, danach das Theme neu auswählen
- Fahrzeugseite: neuer Pfeil führt zur Garage, Bild und Name führen zum Dashboard
- Dezimalfelder: Ein getippter Punkt wird zum Komma, wenn das Zahlenformat ein Komma verwendet
- LubeLogger 1.7.5 (unverändert)

## 0.3.0 – 2026-12-24

- Theme: Ein geändertes Theme erscheint sofort, die Theme-Datei wird nicht mehr zwischengespeichert
- LubeLogger 1.7.5 (unverändert)

## 0.2.0 – 2026-12-03

- Ingress: Links, Skripte, Styles, Bilder, Anfragen und Downloads funktionieren über die Seitenleiste
- Gespeicherte Pfade von Bildern und Anhängen bleiben unverändert (ohne Seitenleisten-Adresse)
- LubeLogger 1.7.5 (unverändert)

## 0.1.0 – 2026-12-03

- Erste Fassung (0.1.0) auf Basis von LubeLogger 1.7.5 (offizielles Image, unverändert)
- Zugriff nur über die HA-Seitenleiste (Ingress); LubeLogger lauscht nur intern
- Daten und Schlüssel werden im App-Ordner gespeichert und sind im HA-Backup
- Option `locale` für Zahlen- und Datumsformat
- Bekannt: Seiten werden über Ingress noch nicht vollständig geladen
