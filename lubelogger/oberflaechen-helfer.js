/*
 * Oberflächen-Helfer der LubeLogger-App.
 * Ergänzt einige Kleinigkeiten in der Oberfläche, ohne LubeLogger zu verändern:
 *   1. Fahrzeug-Kopfzeile: Pfeil zur Garage, Bild und Name führen zum Dashboard
 *   2. Punkt als Komma in Dezimalfeldern
 *   3. Handy-Menü: Inhalt behält beim Öffnen seine Breite
 *   4. Fahrzeugfoto: vor dem Hochladen verkleinern
 *   5. QR-Symbol in den Dialogen ausblenden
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

    // Handy-Menü: LubeLogger setzt body beim Öffnen auf position:fixed, ohne Breite.
    // Der Inhalt schrumpft dann sichtbar zusammen. Mit fester Breite bleibt er stehen.
    function menueOhneSchrumpfen() {
        document.body.style.width = '100%';
    }

    // LubeLoggers Ladeanzeige. "sloader" ist dort mit const angelegt, steht also nicht in window.
    function ladeanzeige(an) {
        if (typeof sloader === 'undefined') { return; }
        if (an) { sloader.show(); } else { sloader.hide(); }
    }

    // Fahrzeugfoto vor dem Hochladen verkleinern (längste Seite höchstens 1280 px).
    // Klappt etwas nicht, wird das Original wie bisher hochgeladen.
    function fotoVerkleinern() {
        var original = window.uploadThumbnail;
        if (typeof original !== 'function') { return; }
        var MAX = 1280;
        window.uploadThumbnail = function (eingabe) {
            var datei = eingabe && eingabe.files && eingabe.files[0];
            // Auswahl abgebrochen: LubeLogger würde ohne Datei einen Skriptfehler auslösen
            if (!datei) { return; }
            // LubeLoggers eigene Verkleinerung hat Vorrang, PNG bleibt wegen Transparenz unverändert
            if (datei.type !== 'image/jpeg'
                || (typeof window.getGlobalConfig === 'function' && window.getGlobalConfig().resizeThumbnailEnabled)) {
                return original.call(this, eingabe);
            }
            var adresse = URL.createObjectURL(datei);
            var bild = new Image();
            var fertig = false;
            function hochladen(neu) {
                if (fertig) { return; }
                fertig = true;
                URL.revokeObjectURL(adresse);
                ladeanzeige(false);
                original({ files: [neu || datei] });
            }
            bild.onerror = function () { hochladen(null); };
            bild.onload = function () {
                try {
                    var faktor = MAX / Math.max(bild.naturalWidth, bild.naturalHeight);
                    if (faktor >= 1) { hochladen(null); return; }
                    var flaeche = document.createElement('canvas');
                    flaeche.width = Math.round(bild.naturalWidth * faktor);
                    flaeche.height = Math.round(bild.naturalHeight * faktor);
                    var stift = flaeche.getContext('2d');
                    stift.imageSmoothingQuality = 'high';
                    stift.drawImage(bild, 0, 0, flaeche.width, flaeche.height);
                    flaeche.toBlob(function (blob) {
                        var neu = null;
                        try {
                            if (blob) { neu = new File([blob], datei.name, { type: 'image/jpeg' }); }
                        } catch (fehler) { /* dann das Original */ }
                        hochladen(neu);
                    }, 'image/jpeg', 0.85);
                } catch (fehler) { hochladen(null); }
            };
            // Seite sperren: Speichern vor dem Ende würde das neue Foto verlieren
            ladeanzeige(true);
            bild.src = adresse;
        };
    }

    // QR-Symbol: Der Code enthielte die Ingress-Adresse, die ohne laufende Sitzung in Home
    // Assistant mit 401 antwortet. Eine Stilregel gilt auch für später geladene Dialoge.
    function qrAusblenden() {
        var stil = document.createElement('style');
        stil.textContent = 'a[onclick*="createQR("] { display: none !important; }';
        document.head.appendChild(stil);
    }
    try { qrAusblenden(); } catch (fehler) { console.warn('Oberflächen-Helfer: QR-Symbol', fehler); }

    document.addEventListener('DOMContentLoaded', function () {
        try { kopfzeile(); } catch (fehler) { console.warn('Oberflächen-Helfer: Kopfzeile', fehler); }
        try { menueOhneSchrumpfen(); } catch (fehler) { console.warn('Oberflächen-Helfer: Handy-Menü', fehler); }
        try { fotoVerkleinern(); } catch (fehler) { console.warn('Oberflächen-Helfer: Fahrzeugfoto', fehler); }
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
