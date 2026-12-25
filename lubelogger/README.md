# LubeLogger

Fahrzeugbuch für Home Assistant: Wartungen, Reparaturen, Tankvorgänge, Kosten und Erinnerungen
für alle Fahrzeuge an einem Ort.

> **Vorabversion 0.5.0:** Die Oberfläche funktioniert über die HA-Seitenleiste, ist aber noch
> nicht vollständig getestet. Bitte noch keine echten Daten eingeben.

## Besonderheiten

- Nur über die HA-Seitenleiste erreichbar (Ingress), kein eigener Port.
- Die Anmeldung von LubeLogger bleibt aus: Home Assistant entscheidet, wer Zugriff hat.
  Alle HA-Nutzer mit Zugriff teilen sich eine gemeinsame Garage.
- Meldet jedes Fahrzeug per MQTT als Gerät mit Sensoren an Home Assistant (Kilometerstand, Kosten,
  Verbrauch, nächste Erinnerung), nur lesend und abschaltbar.
- Bringt ein dunkles Theme im iOS-Stil und eine nahezu vollständige deutsche Übersetzung mit (beide
  wählbar, nicht vorausgewählt).
- Kleine Anpassungen: Pfeil zur Garage auf der Fahrzeugseite, Punkt wird in Dezimalfeldern zum
  Komma, große Fahrzeugfotos werden vor dem Hochladen verkleinert, ruhigeres Handy-Menü.
- Nur für die Architektur amd64.

## Herkunft

Inoffizielle App. Sie nutzt unverändert das offizielle Image `ghcr.io/hargata/lubelogger:v1.7.5`
des Projekts [LubeLogger](https://github.com/hargata/lubelog) und ergänzt nur einen kleinen
Proxy (nginx), ein Startskript, ein Programm für die Sensoren (MQTT), ein Theme, eine Übersetzung
und zwei kleine Browser-Helfer: einen, damit die Seiten über die HA-Seitenleiste richtig laden, und
einen für die Anpassungen der Oberfläche.

Ausführliche Anleitung: Reiter „Dokumentation“ der App bzw. [DOCS.md](DOCS.md).

## Lizenz

- LubeLogger sowie das übernommene Icon und Logo: MIT-Lizenz, © Hargata Softworks –
  vollständiger Text in [LICENSE-LubeLogger](LICENSE-LubeLogger).
- Mitgeliefertes Theme: Farbwerte aus
  [lovelace-ios-themes](https://github.com/basnijholt/lovelace-ios-themes), MIT-Lizenz,
  © 2019 Bas Nijholt – vollständiger Text in
  [LICENSE-lovelace-ios-themes](LICENSE-lovelace-ios-themes).
- Mitgelieferte deutsche Übersetzung: Grundlage ist die deutsche Datei aus
  [lubelog_translations](https://github.com/hargata/lubelog_translations), hier ergänzt.
  MIT-Lizenz, © 2024 Hargata Softworks – vollständiger Text in
  [LICENSE-lubelog_translations](LICENSE-lubelog_translations).
- Die Dateien dieser App (Konfiguration, Startskript, Doku): MIT-Lizenz, siehe [LICENSE](../LICENSE).
