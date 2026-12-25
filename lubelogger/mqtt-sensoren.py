#!/usr/bin/env python3
"""Meldet die Fahrzeuge aus LubeLogger als Geräte mit Sensoren an Home Assistant.

Nur lesend: Das Programm fragt LubeLogger intern ab und sendet per MQTT.
Es nimmt keine Befehle entgegen und schreibt nichts in LubeLogger.
Zugangsdaten des Brokers kommen zur Laufzeit vom Supervisor und bleiben im Speicher.
"""

import json
import os
import random
import re
import signal
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import paho.mqtt.client as mqtt

LUBELOGGER = "http://127.0.0.1:8080"
SUPERVISOR = "http://supervisor"
OPTIONEN = "/data/options.json"
EINSTELLUNGEN = "/App/data/config/userConfig.json"

STATUS_TOPIC = "lubelogger/status"
HA_STATUS_TOPIC = "homeassistant/status"

ABFRAGE = 300        # Sekunden zwischen zwei Abfragen
NACH_FEHLER = 30     # nach einer fehlgeschlagenen Abfrage
BEIM_START = 5       # bis LubeLogger zum ersten Mal antwortet
FEHLER_BIS_OFFLINE = 3
HALTBAR = 900        # älter dürfen Werte nicht sein, wenn eine Abfrage fehlschlägt
PAUSE = 60           # Broker nicht erreichbar oder Anmeldung eingeschaltet
TEXT_MAX = 255       # längster Zustand, den Home Assistant annimmt
MARKE = "LubeLogger-App"  # steht in jedem eigenen Eintrag beim Broker

DRINGLICHKEIT = {
    "PastDue": (0, "überfällig"),
    "VeryUrgent": (1, "sehr dringend"),
    "Urgent": (2, "dringend"),
    "NotUrgent": (3, "nicht dringend"),
}

# Nur eindeutige Symbole; mehrdeutige werden über das Land aufgelöst
WAEHRUNG_SYMBOL = {
    "€": "EUR", "£": "GBP", "CHF": "CHF", "zł": "PLN", "Kč": "CZK", "Ft": "HUF",
    "₺": "TRY", "₴": "UAH", "₹": "INR", "₽": "RUB", "R$": "BRL", "₩": "KRW", "₪": "ILS",
}
WAEHRUNG_LAND = {
    "US": "USD", "CA": "CAD", "AU": "AUD", "NZ": "NZD", "SE": "SEK", "NO": "NOK",
    "DK": "DKK", "IS": "ISK", "JP": "JPY", "CN": "CNY",
}


class Fehler(Exception):
    """LubeLogger antwortet nicht oder nicht wie erwartet."""


class AnmeldungNoetig(Fehler):
    """In LubeLogger ist die Anmeldung eingeschaltet."""


def log(text):
    print(f"[LubeLogger-App] MQTT: {text}", flush=True)


# ---------------------------------------------------------------- LubeLogger

class KeineWeiterleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


# Ohne Proxy: LubeLogger und Supervisor sind immer direkt erreichbar
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}), KeineWeiterleitung)


def hole(pfad, **parameter):
    """Fragt LubeLogger ab und gibt die JSON-Antwort zurück."""
    adresse = LUBELOGGER + pfad
    if parameter:
        adresse += "?" + urllib.parse.urlencode(parameter)
    anfrage = urllib.request.Request(adresse, headers={"culture-invariant": "true"})
    try:
        with HTTP.open(anfrage, timeout=30) as antwort:
            return json.loads(antwort.read().decode("utf-8"), parse_float=Decimal)
    except urllib.error.HTTPError as fehler:
        if fehler.code in (301, 302, 401, 403):
            raise AnmeldungNoetig from None
        raise Fehler(f"Code {fehler.code}") from None
    except (OSError, ValueError) as fehler:
        raise Fehler(type(fehler).__name__) from None


def liste(wert):
    if not isinstance(wert, list) or not all(isinstance(x, dict) for x in wert):
        raise Fehler("unerwartete Antwort")
    return wert


class Einheiten:
    """Kilometer oder Meilen, Verbrauchseinheit: aus den LubeLogger-Einstellungen (nur lesen)."""

    def __init__(self, daten):
        # Fehlt der Eintrag, rechnet LubeLogger mit MPG (Helper/ConfigHelper.cs)
        self.mpg = self._ja(daten.get("UseMPG"), True)
        self.uk = self._ja(daten.get("UseUKMPG"), False)
        self.km_je_liter = daten.get("PreferredGasMileageUnit") == "km/l"
        self.meilen = self.mpg or self.uk

    @staticmethod
    def _ja(wert, standard):
        if isinstance(wert, bool):
            return wert
        return {"true": True, "false": False}.get(str(wert).strip().lower(), standard)

    def verbrauch(self, strom, stunden):
        """Wie GetFuelEconomyUnit in LubeLogger, in der Schreibweise von Home Assistant."""
        if strom:
            if self.mpg:
                return "h/kWh" if stunden else "mi/kWh"
            return "kWh/100h" if stunden else "kWh/100km"
        if self.mpg:
            return "h/gal" if stunden else "mpg"
        if stunden:
            return "L/100h"
        if self.uk:
            return "L/100mi"
        return "km/L" if self.km_je_liter else "L/100km"


def lies_einheiten(bisher):
    """Während LubeLogger speichert, kann die Datei kurz unvollständig sein.

    Sie enthält auch Prüfsummen von Zugangsdaten: Inhalte nie ausgeben.
    """
    for _ in range(3):
        try:
            with open(EINSTELLUNGEN, encoding="utf-8-sig") as datei:
                daten = json.load(datei)
            if isinstance(daten, dict):
                return Einheiten(daten)
        except FileNotFoundError:
            # Neuinstallation: LubeLogger legt die Datei erst beim ersten Speichern an
            return Einheiten({})
        except (OSError, ValueError):
            pass
        time.sleep(0.2)
    if bisher is None:
        raise Fehler("Einstellungen nicht lesbar")
    return bisher


def finde_waehrung(option, info):
    if option:
        return option
    symbol = str(info.get("currencySymbol") or "").strip()
    if symbol in WAEHRUNG_SYMBOL:
        return WAEHRUNG_SYMBOL[symbol]
    land = str(info.get("locale") or "").split("-")[-1].upper()
    return WAEHRUNG_LAND.get(land)


def zahl(wert):
    """Zahl für JSON; None bleibt None (in Home Assistant „unbekannt“)."""
    if wert is None:
        return None
    wert = Decimal(str(wert))
    return int(wert) if wert == wert.to_integral_value() else float(wert)


def gerundet(wert):
    """Drei Stellen wie auf dem LubeLogger-Dashboard."""
    return wert.quantize(Decimal("0.001"), ROUND_HALF_UP)


def verbrauch(eintraege, einheiten, strom, stunden):
    """Durchschnitt und letzter Verbrauch, gerechnet wie GetAverageGasMileage in LubeLogger."""
    strecke = menge = Decimal(0)
    vorher = 0
    letzter = None
    for nummer, eintrag in enumerate(eintraege):
        stand = int(eintrag["odometer"])
        wert = Decimal(str(eintrag["fuelEconomy"]))
        voll, ausgelassen = eintrag["isFillToFull"], eintrag["missedFuelUp"]
        differenz = max(stand - vorher, 0) if nummer else 0
        if wert > 0 or (not voll and not ausgelassen) or (stand == 0 and not ausgelassen):
            strecke += differenz
            menge += Decimal(str(eintrag["fuelConsumed"]))
        if wert > 0:
            letzter = wert
        if stand:
            vorher = stand

    schnitt = None
    if strecke > 0 and menge > 0:
        schnitt = strecke / menge
        if not einheiten.mpg:
            schnitt = 100 / schnitt
        schnitt = gerundet(schnitt)
        if einheiten.verbrauch(strom, stunden) == "km/L" and schnitt > 0:
            schnitt = gerundet(100 / schnitt)
    if letzter is not None:
        if einheiten.verbrauch(strom, stunden) == "km/L":
            letzter = 100 / letzter
        letzter = gerundet(letzter)
    # 0 bedeutet in LubeLogger „unbekannt“
    return schnitt or None, letzter or None


def tage_bis(datum):
    """Kalendertage bis zum Datum. LubeLoggers dueDays meldet für heute und morgen 0."""
    return (date.fromisoformat(datum) - date.today()).days


def naechste_erinnerung(erinnerungen, streckenname):
    """Überfällige zuerst, dann nach Dringlichkeit, Tagen und Reststrecke."""
    def rang(e):
        stufe = DRINGLICHKEIT.get(e.get("urgency"), (9, ""))[0]
        # metric = was die Dringlichkeit auslöst, userMetric = Vorgabe des Nutzers
        nach_strecke = "Odometer" in (e.get("metric"), e.get("userMetric"))
        rest = int(e["dueDistance"]) if nach_strecke else tage_bis(e["dueDate"])
        return stufe, nach_strecke, rest, int(e["id"])

    if not erinnerungen:
        return None, {}
    e = min(erinnerungen, key=rang)
    text = " ".join(str(e.get("description") or "").split()) or "Ohne Beschreibung"
    if len(text) > TEXT_MAX:
        text = text[:TEXT_MAX - 1] + "…"
    attribute = {"dringlichkeit": DRINGLICHKEIT.get(e.get("urgency"), (9, "unbekannt"))[1]}
    if e.get("userMetric") in ("Date", "Both"):
        attribute["datum"] = e["dueDate"]
        attribute["tage"] = tage_bis(e["dueDate"])
    if e.get("userMetric") in ("Odometer", "Both"):
        attribute[streckenname] = int(e["dueDistance"])
    return text, attribute


# ------------------------------------------------------------- Geräte und Werte

def beschreibe(info, einheiten, waehrung):
    """Fragt ein Fahrzeug ab. Ergebnis: Beschreibung für die Erkennung und aktuelle Werte."""
    fahrzeug = info["vehicleData"]
    nummer = int(fahrzeug["id"])
    strom, stunden = bool(fahrzeug["isElectric"]), bool(fahrzeug["useHours"])

    tanken = liste(hole("/api/vehicle/gasrecords", vehicleId=nummer,
                        useMPG=str(einheiten.mpg).lower(), useUKMPG=str(einheiten.uk).lower()))
    erinnerungen = liste(hole("/api/vehicle/reminders", vehicleId=nummer))

    schnitt, letzter = verbrauch(tanken, einheiten, strom, stunden)
    streckenname = "betriebsstunden" if stunden else "meilen" if einheiten.meilen else "kilometer"
    text, attribute = naechste_erinnerung(erinnerungen, streckenname)
    kosten = {
        "cost_service": info["serviceRecordCost"], "cost_repair": info["repairRecordCost"],
        "cost_upgrade": info["upgradeRecordCost"], "cost_fuel": info["gasRecordCost"],
        "cost_tax": info["taxRecordCost"],
    }
    werte = {
        "quelle": MARKE,
        "odometer": int(info["lastReportedOdometer"]) or None,
        "cost_total": zahl(sum(Decimal(str(k)) for k in kosten.values())),
        **{name: zahl(k) for name, k in kosten.items()},
        "consumption_average": zahl(schnitt),
        "consumption_last": zahl(letzter),
        "last_refuel": max((t["date"] for t in tanken), default=None),
        "next_reminder": text,
        "next_reminder_attributes": attribute,
        "reminders_overdue": int(info["pastDueReminderCount"]),
        "reminders_urgent": int(info["veryUrgentReminderCount"]) + int(info["urgentReminderCount"]),
    }

    kennung = f"lubelogger_{nummer}"
    sensoren = {}

    def sensor(schluessel, name, icon=None, **felder):
        eintrag = {
            "p": "sensor",
            "unique_id": f"{kennung}_{schluessel}",
            "name": name,
            "value_template": "{{ value_json.%s }}" % schluessel,
            **felder,
        }
        if icon:
            eintrag["icon"] = icon
        sensoren[schluessel] = eintrag

    if stunden:
        sensor("odometer", "Betriebsstunden", device_class="duration", state_class="total",
               unit_of_measurement="h")
    else:
        sensor("odometer", "Kilometerstand", "mdi:counter", device_class="distance",
               state_class="total", unit_of_measurement="mi" if einheiten.meilen else "km")

    geld = {"state_class": "total"}
    if waehrung:
        geld.update(device_class="monetary", unit_of_measurement=waehrung)
    for schluessel, name, icon in (
        ("cost_total", "Kosten gesamt", "mdi:cash-multiple"),
        ("cost_service", "Kosten Wartung", "mdi:wrench"),
        ("cost_repair", "Kosten Reparatur", "mdi:car-wrench"),
        ("cost_upgrade", "Kosten Upgrades", "mdi:car-cog"),
        ("cost_fuel", "Kosten Strom" if strom else "Kosten Kraftstoff",
         "mdi:ev-station" if strom else "mdi:gas-station"),
        ("cost_tax", "Kosten Gebühren", "mdi:file-document"),
    ):
        sensor(schluessel, name, icon, **geld)

    einheit = einheiten.verbrauch(strom, stunden)
    messung = {"state_class": "measurement", "unit_of_measurement": einheit,
               "suggested_display_precision": 2}
    if einheit in ("kWh/100km", "mi/kWh"):
        messung["device_class"] = "energy_distance"
    sensor("consumption_average", "Durchschnittsverbrauch", "mdi:gauge", **messung)
    sensor("consumption_last", "Letzter Verbrauch", "mdi:gauge", **messung)
    sensor("last_refuel", "Letztes Laden" if strom else "Letztes Tanken",
           "mdi:ev-station" if strom else "mdi:gas-station", device_class="date")
    sensor("next_reminder", "Nächste Erinnerung", "mdi:bell-ring",
           json_attributes_topic=f"lubelogger/{nummer}/state",
           json_attributes_template="{{ value_json.next_reminder_attributes | tojson }}")
    sensor("reminders_overdue", "Überfällige Erinnerungen", "mdi:bell-alert",
           state_class="measurement")
    sensor("reminders_urgent", "Dringende Erinnerungen", "mdi:bell", state_class="measurement")

    marke = str(fahrzeug.get("make") or "").strip()
    modell = str(fahrzeug.get("model") or "").strip()
    geraet = {"identifiers": [kennung], "name": f"{marke} {modell}".strip() or f"Fahrzeug {nummer}"}
    if marke:
        geraet["manufacturer"] = marke
    if modell:
        geraet["model"] = modell
    erkennung = {
        "device": geraet,
        "origin": {"name": MARKE,
                   "support_url": "https://github.com/MrSchottlaender/ha-apps"},
        "availability_topic": STATUS_TOPIC,
        "state_topic": f"lubelogger/{nummer}/state",
        "components": sensoren,
    }
    return nummer, erkennung, werte


def frage_ab(einheiten, waehrung_option):
    """Alle Fahrzeuge. Schlägt ein Teil fehl, gilt die ganze Abfrage als fehlgeschlagen."""
    try:
        infos = liste(hole("/api/vehicle/info"))
        einheiten = lies_einheiten(einheiten)
        waehrung = finde_waehrung(waehrung_option, hole("/api/info"))
        fahrzeuge = {}
        for info in infos:
            nummer, erkennung, werte = beschreibe(info, einheiten, waehrung)
            fahrzeuge[nummer] = (erkennung, werte)
        return fahrzeuge, einheiten, waehrung
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as fehler:
        raise Fehler(f"unerwartete Antwort ({type(fehler).__name__})") from None


# ---------------------------------------------------------------------- Broker

def hole_zugang():
    """Zugangsdaten vom Supervisor. None: Es ist kein Broker eingerichtet."""
    anfrage = urllib.request.Request(
        SUPERVISOR + "/services/mqtt",
        headers={"Authorization": "Bearer " + os.environ.get("SUPERVISOR_TOKEN", "")})
    try:
        with HTTP.open(anfrage, timeout=10) as antwort:
            daten = json.loads(antwort.read().decode("utf-8"))["data"]
        return daten if daten.get("host") else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


class Broker:
    """Eine Verbindung zum Broker. paho verbindet sich nach Abbrüchen selbst neu."""

    def __init__(self, zugang, wecker):
        self.wecker = wecker
        self.verbunden = False
        self.neu_senden = False
        self.abgelehnt = False
        self.bekannt = set()
        self.gesendet = {}
        protokoll = mqtt.MQTTv31 if str(zugang.get("protocol")) == "3.1" else mqtt.MQTTv311
        # Feste Kennung: Nach einem Absturz löst der Broker die alte Verbindung sofort ab
        self.client = mqtt.Client("lubelogger-ha-app", clean_session=True, protocol=protokoll)
        if zugang.get("username"):
            self.client.username_pw_set(zugang["username"], zugang.get("password"))
        if zugang.get("ssl"):
            self.client.tls_set()
        self.client.will_set(STATUS_TOPIC, "offline", qos=1, retain=True)
        self.client.reconnect_delay_set(min_delay=2, max_delay=30)
        self.client.on_connect = self._verbunden
        self.client.on_disconnect = self._getrennt
        self.client.on_message = self._nachricht
        self.client.connect_async(str(zugang["host"]), int(zugang.get("port") or 1883), keepalive=30)
        self.client.loop_start()

    def _verbunden(self, client, _daten, _flags, code):
        if code != 0:
            self.abgelehnt = code in (4, 5)
            return
        self.abgelehnt = False
        # Eigene, beim Broker liegende Einträge: zeigen früher gemeldete Fahrzeuge
        client.subscribe([(HA_STATUS_TOPIC, 1), ("lubelogger/+/state", 1)])
        self.verbunden = True
        self.neu_senden = True
        self.wecker.set()

    def _getrennt(self, _client, _daten, _code):
        self.verbunden = False
        self.wecker.set()

    def _nachricht(self, _client, _daten, nachricht):
        if nachricht.topic == HA_STATUS_TOPIC:
            # Liegt die Meldung nur noch vom letzten Start da, ist sie nichts Neues
            if nachricht.payload == b"online" and not nachricht.retain:
                self.neu_senden = True
                self.wecker.set()
            return
        treffer = re.fullmatch(r"lubelogger/([1-9][0-9]*)/state", nachricht.topic)
        try:
            eigener = json.loads(nachricht.payload).get("quelle") == MARKE
        except (ValueError, AttributeError):
            return
        if treffer and eigener:
            self.bekannt.add(int(treffer.group(1)))

    def sende(self, topic, inhalt):
        """Sendet nur, was sich seit dem letzten Mal geändert hat."""
        if self.gesendet.get(topic) != inhalt:
            if self.client.publish(topic, inhalt, qos=1, retain=True).rc == mqtt.MQTT_ERR_SUCCESS:
                self.gesendet[topic] = inhalt

    def sende_fahrzeug(self, nummer, erkennung, werte):
        # Zuerst die Werte: Ihr Eintrag zeigt später, welche Fahrzeuge gemeldet wurden
        self.sende(f"lubelogger/{nummer}/state", json.dumps(werte, ensure_ascii=False))
        self.sende(f"homeassistant/device/lubelogger_{nummer}/config",
                   json.dumps(erkennung, ensure_ascii=False))

    def entferne_fahrzeug(self, nummer):
        self.sende(f"homeassistant/device/lubelogger_{nummer}/config", "")
        self.sende(f"lubelogger/{nummer}/state", "")
        self.bekannt.discard(nummer)

    def schliesse(self):
        if self.verbunden:
            meldung = self.client.publish(STATUS_TOPIC, "offline", qos=1, retain=True)
            try:
                meldung.wait_for_publish(2)
            except (ValueError, RuntimeError):
                pass
        self.client.disconnect()
        self.client.loop_stop()


# --------------------------------------------------------------------- Ablauf

class Programm:
    def __init__(self, waehrung):
        self.waehrung_option = waehrung
        self.wecker = threading.Event()
        self.ende = False
        self.broker = None
        self.einheiten = None
        self.fahrzeuge = None      # letztes gültiges Ergebnis
        self.gueltig = False       # Werte aktuell genug für „online“
        self.fehler = 0
        self.gelesen = 0.0         # Zeitpunkt der letzten erfolgreichen Abfrage
        self.vermisst = {}
        self.meldung = {}

    def melde(self, bereich, text):
        """Jede Meldung nur einmal, bis sich der Zustand des Bereichs ändert."""
        if self.meldung.get(bereich) != text:
            self.meldung[bereich] = text
            if text:
                log(text)

    def beende(self, *_args):
        self.ende = True
        # Hängt der Broker, trotzdem zügig aufhören
        notbremse = threading.Timer(3, os._exit, [0])
        notbremse.daemon = True
        notbremse.start()
        # Nicht direkt hier: Das Signal kann den Wecker mitten in der Arbeit treffen
        threading.Thread(target=self.wecker.set, daemon=True).start()

    def abfrage(self):
        """Fragt LubeLogger ab. Ergebnis: Sekunden bis zur nächsten Abfrage."""
        try:
            fahrzeuge, self.einheiten, waehrung = frage_ab(self.einheiten, self.waehrung_option)
        except AnmeldungNoetig:
            self.gueltig = False
            self.melde("lubelogger", "In LubeLogger ist die Anmeldung eingeschaltet. Die Sensoren "
                       "sind nicht verfügbar. Bitte „Enable Authentication“ ausschalten.")
            return PAUSE
        except Fehler as fehler:
            if self.fahrzeuge is None and self.fehler < 24:
                self.fehler += 1
                return BEIM_START
            self.fehler += 1
            alt = time.monotonic() - self.gelesen > HALTBAR
            if self.fehler >= FEHLER_BIS_OFFLINE or alt:
                self.gueltig = False
                self.melde("lubelogger", f"LubeLogger antwortet nicht richtig ({fehler}). "
                           "Die Sensoren sind nicht verfügbar.")
            return NACH_FEHLER
        self.fehler = 0
        self.gelesen = time.monotonic()
        self.fahrzeuge = fahrzeuge
        self.gueltig = True
        self.melde("lubelogger", f"{len(fahrzeuge)} Fahrzeug(e) aus LubeLogger gelesen.")
        self.melde("waehrung", None if waehrung else "Währung nicht erkannt. Kosten erscheinen ohne "
                   "Einheit. Die App-Option „currency“ legt sie fest (z. B. EUR).")
        return ABFRAGE

    def suche_geloeschte(self):
        """Nach jeder gültigen Abfrage. Wahr: Ein Fahrzeug fehlt, bald noch einmal nachsehen.

        Entfernt wird erst, wenn es zweimal hintereinander fehlt. Ist die Liste ganz leer
        (z. B. während einer Wiederherstellung), erst nach drei Abfragen im normalen Abstand.
        """
        noetig = 2 if self.fahrzeuge else 3
        fehlend = self.broker.bekannt - set(self.fahrzeuge)
        self.vermisst = {n: self.vermisst.get(n, 0) + 1 for n in fehlend}
        for nummer, anzahl in list(self.vermisst.items()):
            if anzahl >= noetig:
                self.broker.entferne_fahrzeug(nummer)
                del self.vermisst[nummer]
                log(f"Fahrzeug {nummer} gibt es in LubeLogger nicht mehr, Sensoren entfernt.")
        return bool(self.vermisst and self.fahrzeuge)

    def sende(self):
        broker = self.broker
        if broker.neu_senden:
            broker.neu_senden = False
            broker.gesendet.clear()
        if self.gueltig:
            for nummer, (erkennung, werte) in self.fahrzeuge.items():
                broker.sende_fahrzeug(nummer, erkennung, werte)
        # Jedes Mal senden, falls beim Broker noch eine alte „offline“-Meldung liegt
        broker.gesendet.pop(STATUS_TOPIC, None)
        broker.sende(STATUS_TOPIC, "online" if self.gueltig else "offline")

    def pflege_broker(self, jetzt):
        """Baut die Verbindung auf und holt nach längerem Ausfall frische Zugangsdaten."""
        if self.broker and self.broker.verbunden:
            self.melde("broker", "Mit dem Broker verbunden.")
            self.broker_seit = jetzt
            return
        if self.broker and jetzt - self.broker_seit < PAUSE:
            if self.broker.abgelehnt:
                self.melde("broker", "Der Broker lehnt die Zugangsdaten ab. Neuer Versuch folgt.")
            return
        if self.broker:
            if not self.broker.abgelehnt:
                self.melde("broker", "Broker nicht erreichbar. Neuer Versuch folgt.")
            self.broker.schliesse()
            self.broker = None
        self.broker_seit = jetzt
        zugang = hole_zugang()
        if zugang is None:
            self.melde("broker", "Kein MQTT-Broker eingerichtet. Die App läuft ohne Sensoren weiter "
                       "und sieht regelmäßig nach.")
            return
        try:
            self.broker = Broker(zugang, self.wecker)
        except (OSError, ValueError, KeyError, TypeError) as fehler:
            self.melde("broker", f"Zugangsdaten des Brokers unbrauchbar ({type(fehler).__name__}).")

    def laufe(self):
        naechste = 0.0
        self.broker_seit = -PAUSE
        broker_pruefen = 0.0
        while not self.ende:
            jetzt = time.monotonic()
            if not (self.broker and self.broker.verbunden) and jetzt >= broker_pruefen:
                if self.broker or jetzt - self.broker_seit >= PAUSE:
                    self.pflege_broker(jetzt)
                broker_pruefen = jetzt + 5
            verbunden = bool(self.broker and self.broker.verbunden)
            if verbunden:
                self.pflege_broker(jetzt)
                if jetzt >= naechste:
                    naechste = time.monotonic() + self.abfrage()
                    if self.gueltig and not self.fehler and self.suche_geloeschte():
                        naechste = time.monotonic() + NACH_FEHLER
                elif self.broker.neu_senden and self.broker.gesendet:
                    # HA ist neu gestartet: nicht alle Geräte im selben Moment senden
                    self.wecker.wait(random.uniform(1, 4))
                if not self.ende:
                    self.sende()
            if self.ende:
                break
            warten = max(0.5, naechste - time.monotonic()) if verbunden else 5
            self.wecker.wait(warten)
            if not self.ende:
                self.wecker.clear()
        if self.broker:
            self.broker.schliesse()


def main():
    try:
        with open(OPTIONEN, encoding="utf-8") as datei:
            optionen = json.load(datei)
    except (OSError, ValueError):
        optionen = {}
    programm = Programm(optionen.get("currency") or None)
    signal.signal(signal.SIGTERM, programm.beende)
    signal.signal(signal.SIGINT, programm.beende)
    programm.laufe()
    return 0


if __name__ == "__main__":
    sys.exit(main())
