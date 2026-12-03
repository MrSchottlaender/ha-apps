/*
 * Ingress-Helfer der LubeLogger-App.
 * nginx setzt dieses Skript als erstes <script> in jede Seite ein und übergibt den
 * Ingress-Präfix im Attribut data-praefix. Der Helfer ergänzt den Präfix bei Anfragen
 * (XMLHttpRequest, fetch, WebSocket), deren Adresse mit "/" beginnt. Der Inhalt der
 * Anfragen (Formulare, JSON) bleibt unverändert. __ingress(pfad) wird von den
 * nginx-Regeln für Seitenwechsel zu Pfaden aus Server-Antworten benutzt.
 */
(function () {
    'use strict';

    var skript = document.currentScript;
    var praefix = (skript && skript.getAttribute('data-praefix')) || '';
    praefix = praefix.replace(/\/+$/, '');

    function mitPraefix(url) {
        if (!praefix || typeof url !== 'string') {
            return url;
        }
        // Nur Pfade auf demselben Server ("/…"), keine "//…" oder "http(s)://…"
        if (url.charAt(0) !== '/' || url.charAt(1) === '/') {
            return url;
        }
        // Präfix schon vorhanden: nicht doppelt ergänzen
        if (url === praefix || url.indexOf(praefix + '/') === 0) {
            return url;
        }
        return praefix + url;
    }

    window.__ingress = mitPraefix;

    // AJAX (jQuery $.get/$.post/$.ajax laufen über XMLHttpRequest)
    var originalOpen = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (methode, url) {
        var argumente = Array.prototype.slice.call(arguments);
        argumente[1] = mitPraefix(url);
        return originalOpen.apply(this, argumente);
    };

    // fetch: nur wenn die Adresse als Text übergeben wird
    if (typeof window.fetch === 'function') {
        var originalFetch = window.fetch;
        window.fetch = function (eingabe, optionen) {
            var argumente = Array.prototype.slice.call(arguments);
            if (typeof eingabe === 'string') {
                argumente[0] = mitPraefix(eingabe);
            }
            return originalFetch.apply(this, argumente);
        };
    }

    // WebSocket (in dieser App ausgeschaltet, nur vorsorglich)
    if (typeof window.WebSocket === 'function') {
        var OriginalWebSocket = window.WebSocket;
        var IngressWebSocket = function (url, protokolle) {
            if (typeof url === 'string' && url.charAt(0) === '/' && url.charAt(1) !== '/') {
                var schema = window.location.protocol === 'https:' ? 'wss://' : 'ws://';
                url = schema + window.location.host + mitPraefix(url);
            }
            return protokolle === undefined
                ? new OriginalWebSocket(url)
                : new OriginalWebSocket(url, protokolle);
        };
        IngressWebSocket.prototype = OriginalWebSocket.prototype;
        IngressWebSocket.CONNECTING = OriginalWebSocket.CONNECTING;
        IngressWebSocket.OPEN = OriginalWebSocket.OPEN;
        IngressWebSocket.CLOSING = OriginalWebSocket.CLOSING;
        IngressWebSocket.CLOSED = OriginalWebSocket.CLOSED;
        window.WebSocket = IngressWebSocket;
    }
})();
