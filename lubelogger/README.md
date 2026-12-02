# LubeLogger

Fahrzeugbuch für Home Assistant: Wartungen, Reparaturen, Tankvorgänge, Kosten und Erinnerungen
für alle Fahrzeuge an einem Ort.

> **Vorabversion 0.1.0:** Grundgerüst. Die Oberfläche funktioniert über die HA-Seitenleiste noch
> nicht vollständig (Seiten laden nur teilweise). Bitte noch keine echten Daten eingeben.

## Besonderheiten

- Nur über die HA-Seitenleiste erreichbar (Ingress), kein eigener Port.
- Die Anmeldung von LubeLogger bleibt aus: Home Assistant entscheidet, wer Zugriff hat.
  Alle HA-Nutzer mit Zugriff teilen sich eine gemeinsame Garage.
- Nur für die Architektur amd64.

## Herkunft

Inoffizielle App. Sie nutzt unverändert das offizielle Image `ghcr.io/hargata/lubelogger:v1.7.5`
des Projekts [LubeLogger](https://github.com/hargata/lubelog) und ergänzt nur einen kleinen
Proxy (nginx) und ein Startskript für Home Assistant.

Ausführliche Anleitung: Reiter „Dokumentation“ der App bzw. [DOCS.md](DOCS.md).

## Lizenz

- LubeLogger sowie das übernommene Icon und Logo: MIT-Lizenz, © Hargata Softworks –
  vollständiger Text in [LICENSE-LubeLogger](LICENSE-LubeLogger).
- Die Dateien dieser App (Konfiguration, Startskript, Doku): MIT-Lizenz, siehe [LICENSE](../LICENSE).
