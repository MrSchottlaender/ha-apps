/*
 * Oberflächen-Helfer der LubeLogger-App.
 * Ergänzt zwei Kleinigkeiten in der Oberfläche, ohne LubeLogger zu verändern:
 *   1. Fahrzeug-Kopfzeile: Pfeil zur Garage, Bild und Name führen zum Dashboard
 *   2. Punkt als Komma in Dezimalfeldern
 * Für die Pfade unter Ingress ist ingress-helfer.js zuständig.
 * Die benötigten LubeLogger-Namen stehen in ingress-waechter.tsv (Zeilen HELFER).
 * Fehlt einer davon, schaltet sich nur die betroffene Funktion ab.
 */
(function () {
    'use strict';

    // Fahrzeug-Kopfzeile: Pfeil = Garage, Bild und Name = Dashboard, Stift = Bearbeiten.
    // Erst alles prüfen, dann ändern: Fehlt etwas, bleibt die Original-Kopfzeile stehen.
    function kopfzeile() {
        var name = document.querySelector('.lubelogger-navbar > [onclick^="editVehicle"]');
        var leiste = name && name.parentElement;
        var bild = leiste && leiste.querySelector(':scope > [onclick="returnToGarage()"]');
        var tab = document.querySelector('ul.lubelogger-tab #report-tab');
        if (!bild || !tab || typeof name.onclick !== 'function'
            || typeof window.returnToGarage !== 'function'
            || !window.bootstrap || !window.bootstrap.Tab) { return; }

        var bearbeiten = name.onclick;
        var stift = name.querySelector(':scope > .lubelogger-tab');

        function dashboard() {
            // Ausgeblendeter Tab (d-none): nicht öffnen
            if (tab.classList.contains('d-none')) { return; }
            window.bootstrap.Tab.getOrCreateInstance(tab).show();
        }

        var pfeil = document.createElement('button');
        pfeil.type = 'button';
        // Über 48 px Leistenhöhe räumt LubeLogger die Tabs weg: daher py-0 und 44 px
        pfeil.className = 'btn btn-adaptive px-1 py-0 me-1 flex-shrink-0';
        pfeil.style.minWidth = '44px';
        pfeil.style.minHeight = '44px';
        pfeil.setAttribute('aria-label', 'Garage');
        pfeil.innerHTML = '<i class="bi bi-chevron-left fs-4"></i>';
        pfeil.addEventListener('click', function () { window.returnToGarage(); });

        leiste.insertBefore(pfeil, bild);
        bild.onclick = dashboard;
        name.onclick = dashboard;
        name.classList.add('me-auto');
        if (stift) {
            stift.onclick = function (e) { e.stopPropagation(); bearbeiten.call(name, e); };
        }
        // Das mitgelieferte Theme zeichnet dann keinen eigenen Pfeil
        leiste.classList.add('app-nav');
    }

    document.addEventListener('DOMContentLoaded', function () {
        try { kopfzeile(); } catch (fehler) { console.warn('Oberflächen-Helfer: Kopfzeile', fehler); }
    });

    // Punkt als Komma übernehmen, wenn LubeLogger mit Komma rechnet.
    // Bei mehreren Trennzeichen (1.234,56) gilt nur das letzte als Komma.
    // Ausgenommen: Kilometerstand erhöhen (ganze Zahl, Punkt = Tausenderpunkt).
    var DEZIMALFELDER = 'input[inputmode="decimal"]:not(#inputOdometerIncrement),'
        + ' #inputSupplyAddQuantity, #inputSupplyAddCost, #inputOdometerMultiplier';

    document.addEventListener('input', function (e) {
        var feld = e.target;
        if (!feld || !feld.matches || !feld.matches(DEZIMALFELDER)) { return; }
        if (typeof window.globalFloatToString !== 'function'
            || window.globalFloatToString('1.5') !== '1,5') { return; }
        var alt = feld.value;
        var teile = alt.split(/[.,]/);
        if (teile.length < 2) { return; }
        var nachkomma = teile.pop();
        var neu = teile.join('') + ',' + nachkomma;
        if (neu === alt) { return; }
        var vomEnde = alt.length - feld.selectionStart;
        feld.value = neu;
        var stelle = Math.max(0, neu.length - vomEnde);
        feld.setSelectionRange(stelle, stelle);
    }, true);
})();
