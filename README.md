# HA-Apps

Inoffizielle Apps (früher „Add-ons“) für Home Assistant. Sie stammen weder vom
Home-Assistant-Projekt noch von den jeweiligen Upstream-Projekten.

## Repo in Home Assistant hinzufügen

1. Einstellungen → Apps → App-Store → ⋮ (oben rechts) → **Repositories**.
2. Diese Adresse eintragen und hinzufügen:

   ```
   https://github.com/MrSchottlaender/ha-apps
   ```

3. Die Apps erscheinen danach im App-Store.

## Apps

| App | Beschreibung |
|---|---|
| [LubeLogger](lubelogger/) | Fahrzeugbuch für Wartung, Tanken und Kosten, nur über die HA-Seitenleiste erreichbar. |
| [Mealie (für alle Nutzer)](mealie/) | Rezeptverwaltung und Essensplanung auf Basis der Community-App, auch für Nicht-Admin-Nutzer in der Seitenleiste. |

## Upstream-Projekte und Lizenzen

| Projekt | Verwendet für | Lizenz |
|---|---|---|
| [LubeLogger](https://github.com/hargata/lubelog) | App „LubeLogger“ (offizielles Image, unverändert) | MIT |
| [Home Assistant Community App: Mealie](https://github.com/hassio-addons/app-mealie) | App „Mealie“ (Image der Community-App) | MIT |
| [Mealie](https://github.com/mealie-recipes/mealie) | in der Mealie-App enthalten | AGPL-3.0 |

## Lizenz dieses Repos

MIT, siehe [LICENSE](LICENSE). Die Upstream-Projekte behalten ihre eigenen Lizenzen.
