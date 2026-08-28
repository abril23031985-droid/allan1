// ==UserScript==
// @name         AI Betting Advisor (Poisson) - Shadow DOM Isolato
// @namespace    http://tampermonkey.net/
// @version      10.0
// @description  Grafica impenetrabile al CSS del sito tramite Shadow DOM
// @author       Antigravity
// @match        *://*.goldbet.it/*
// @grant        GM_xmlhttpRequest
// ==/UserScript==

(function() {
    'use strict';

    // Evita di eseguire lo script dentro gli iframe (Goldbet ne ha tantissimi!)
    if (window !== window.top) return;

    let leaguesData = [];

    // --- 1. CREAZIONE SHADOW DOM PER ISOLAMENTO TOTALE CSS ---
    const host = document.createElement('div');
    host.style.position = 'fixed';
    host.style.top = '20px';
    host.style.right = '20px';
    host.style.width = '360px';
    host.style.zIndex = '999999';
    host.style.resize = 'both';
    host.style.overflow = 'hidden';
    document.body.appendChild(host);

    const shadow = host.attachShadow({mode: 'open'});
    // ---------------------------------------------------------

    const widget = document.createElement('div');
    widget.style.width = '100%';
    widget.style.height = '100%';
    widget.style.overflow = 'auto';
    widget.style.backgroundColor = '#121212';
    widget.style.color = '#ffffff';
    widget.style.border = '2px solid #00e676';
    widget.style.borderRadius = '12px';
    widget.style.padding = '18px';
    widget.style.fontFamily = '"Segoe UI", Roboto, Helvetica, Arial, sans-serif';
    widget.style.boxShadow = '0 10px 30px rgba(0,0,0,0.8), 0 0 20px rgba(0, 230, 118, 0.4)';
    
    // Inietto uno stile globale ma confinato solo allo Shadow DOM
    const style = document.createElement('style');
    style.textContent = `
        * { box-sizing: border-box; margin: 0; padding: 0; }
        select {
            width: 100%; margin-bottom: 15px; padding: 10px 12px;
            background-color: #242424; color: #00e676; font-weight: bold; font-size: 14px;
            border: 1px solid #444; border-radius: 6px; cursor: pointer; outline: none;
        }
        select:disabled { opacity: 0.6; cursor: not-allowed; }
        option, optgroup { background-color: #242424; color: #ffffff; }
        optgroup { background-color: #111; color: #00e676; font-style: normal; }
        label { font-size: 13px; color: #eeeeee; font-weight: 600; display: block; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.5px; }
        button {
            width: 100%; padding: 12px; background: linear-gradient(135deg, #00e676 0%, #00b359 100%);
            color: #000; border: none; font-weight: 900; font-size: 15px; cursor: pointer;
            margin-top: 5px; border-radius: 6px; text-transform: uppercase; letter-spacing: 1px;
            box-shadow: 0 4px 10px rgba(0,230,118,0.3); transition: transform 0.1s;
        }
        button:hover { transform: scale(1.02); }
        table { width: 100%; text-align: left; border-collapse: collapse; font-size: 15px; background: transparent; }
        th { padding-bottom: 8px; color: #ffffff; font-size: 13px; text-transform: uppercase; border-bottom: 2px solid #555; }
        td { padding: 8px 0; color: #ffffff; border-bottom: 1px solid #333; }
        tr:last-child td { border-bottom: none; }
    `;
    shadow.appendChild(style);

    widget.innerHTML = `
        <div id="ai-widget-header" style="cursor: move; display:flex; justify-content:space-between; align-items:center; background: linear-gradient(90deg, #1f1f1f 0%, #2a2a2a 100%); padding: 12px; margin: -18px -18px 18px -18px; border-radius: 10px 10px 0 0; border-bottom: 2px solid #333;">
            <div style="width:24px;"></div> <!-- Spacer -->
            <h3 style="margin:0; color:#ffffff; font-size:16px; font-weight:800; user-select: none; letter-spacing:1px;">⚡ AI <span style="color:#00e676;">BETTING</span> PRO</h3>
            <div id="ai-minimize" style="cursor:pointer; width:24px; height:24px; line-height:22px; text-align:center; background:#444; border-radius:4px; font-weight:bold; font-size:18px; color:#fff;" title="Riduci a icona">-</div>
        </div>
        <div id="ai-widget-content">
        
        <label>🏆 Campionato</label>
        <select id="ai-league">
            <option value="">Caricamento campionati...</option>
        </select>
        
        <label>📅 Calendario Partite</label>
        <select id="ai-match" disabled>
            <option value="">Prima scegli il campionato</option>
        </select>
        
        <button id="ai-predict">📊 Calcola Quote e Valore</button>
        <div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>
        <button id="ai-news" style="margin-top:10px; background:linear-gradient(135deg, #1e90ff, #0066cc); font-size:13px; padding:10px;">📰 Cerca Notizie Squadre</button>
        <div id="ai-news-result" style="margin-top:10px; font-size:13px;"></div>
        </div>
    `;
    
    shadow.appendChild(widget);

    // Drag & Drop
    const header = shadow.getElementById('ai-widget-header');
    let isDragging = false, offsetX, offsetY;
    header.addEventListener('mousedown', function(e) {
        isDragging = true;
        offsetX = e.clientX - host.getBoundingClientRect().left;
        offsetY = e.clientY - host.getBoundingClientRect().top;
    });
    document.addEventListener('mousemove', function(e) {
        if (isDragging) {
            host.style.left = (e.clientX - offsetX) + 'px';
            host.style.top = (e.clientY - offsetY) + 'px';
            host.style.bottom = 'auto'; host.style.right = 'auto';  
        }
    });
    document.addEventListener('mouseup', function() { isDragging = false; });
    const minimizeBtn = shadow.getElementById('ai-minimize');
    const contentDiv = shadow.getElementById('ai-widget-content');
    minimizeBtn.addEventListener('click', function(e) {
        e.stopPropagation(); // Evita il drag
        if (contentDiv.style.display === 'none') {
            contentDiv.style.display = 'block';
            minimizeBtn.innerText = '-';
            host.style.height = 'auto';
        } else {
            contentDiv.style.display = 'none';
            minimizeBtn.innerText = '+';
            host.style.height = '48px';
        }
    });


    const leagueSelect = shadow.getElementById('ai-league');
    const matchSelect = shadow.getElementById('ai-match');
    const resultDiv = shadow.getElementById('ai-result');

    GM_xmlhttpRequest({
        method: "GET",
        url: "http://127.0.0.1:5000/teams",
        onload: function(response) {
            if(response.status === 200) {
                let leaguesData = JSON.parse(response.responseText);
                leagueSelect.innerHTML = '<option value="">-- Seleziona Campionato --</option>';
                leaguesData.forEach(league => {
                    leagueSelect.innerHTML += `<option value="${league.id}">${league.name}</option>`;
                });
            }
        }
    });

    leagueSelect.addEventListener('change', function() {
        const selectedLeagueId = this.value;
        if(!selectedLeagueId) {
            matchSelect.innerHTML = '<option value="">Prima scegli il campionato</option>';
            matchSelect.disabled = true;
            return;
        }

        matchSelect.innerHTML = '<option value="">Ricerca calendario in corso... ⏳</option>';
        matchSelect.disabled = true;

        GM_xmlhttpRequest({
            method: "GET",
            url: `http://127.0.0.1:5000/fixtures?league=${selectedLeagueId}`,
            onload: function(response) {
                if(response.status === 200) {
                    const fixtures = JSON.parse(response.responseText);
                    if (fixtures.length === 0) {
                        matchSelect.innerHTML = '<option value="">Nessuna partita nei prossimi 3 giorni</option>';
                        return;
                    }
                    
                    const groups = {};
                    fixtures.forEach(f => {
                        if(!groups[f.day]) groups[f.day] = [];
                        groups[f.day].push(f);
                    });
                    
                    let optionsHtml = '<option value="">-- Scegli la partita --</option>';
                    for (const [day, matches] of Object.entries(groups)) {
                        optionsHtml += `<optgroup label="--- ${day.toUpperCase()} ---">`;
                        matches.forEach(m => {
                            optionsHtml += `<option value="${m.home}|${m.away}">${m.time} - ${m.home} vs ${m.away} ${m.status}</option>`;
                        });
                        optionsHtml += `</optgroup>`;
                    }
                    
                    matchSelect.innerHTML = optionsHtml;
                    matchSelect.disabled = false;
                }
            }
        });
    });

    shadow.getElementById('ai-predict').addEventListener('click', function() {
        const matchVal = matchSelect.value;
        if(!matchVal) return;
        
        const [home, away] = matchVal.split('|');
        resultDiv.innerHTML = '<div style="text-align:center; color:#00e676;">Elaborazione statistica in corso... ⏳</div>';

        GM_xmlhttpRequest({
            method: "GET",
            url: `http://127.0.0.1:5000/predict?home=${encodeURIComponent(home)}&away=${encodeURIComponent(away)}`,
            onload: function(response) {
                if(response.status === 200) {
                    const data = JSON.parse(response.responseText);
                    
                    const quota1 = data.prob_1 > 0 ? (100 / data.prob_1).toFixed(2) : "N/A";
                    const quotaX = data.prob_X > 0 ? (100 / data.prob_X).toFixed(2) : "N/A";
                    const quota2 = data.prob_2 > 0 ? (100 / data.prob_2).toFixed(2) : "N/A";
                    const quotaMgCasa = data.mg_casa_13 > 0 ? (100 / data.mg_casa_13).toFixed(2) : "N/A";
                    const quotaMgFuori = data.mg_fuori_13 > 0 ? (100 / data.mg_fuori_13).toFixed(2) : "N/A";

                    const b365_1 = data.b365_1 ? parseFloat(data.b365_1).toFixed(2) : "--";
                    const b365_X = data.b365_X ? parseFloat(data.b365_X).toFixed(2) : "--";
                    const b365_2 = data.b365_2 ? parseFloat(data.b365_2).toFixed(2) : "--";

                    function formatOdd(real, bookie) {
                        if(bookie !== "--" && parseFloat(bookie) > parseFloat(real)) {
                            return `<span style="background-color:#d50000; color:#fff; padding:3px 6px; border-radius:4px; font-weight:bold; box-shadow:0 0 5px red;">${bookie} VALUE</span>`;
                        }
                        return `<span style="color:#aaaaaa;">${bookie}</span>`;
                    }

                    let html = `<div style="text-align:center; margin-bottom:15px; background: transparent;">`;
                    html += `<span style="font-size:18px; font-weight:900; color:#ffffff; background:#333; padding:5px 10px; border-radius:5px; border:1px solid #555;">${data.match}</span>`;
                    html += `</div>`;
                    
                    html += `<div style="background-color:#000000; padding:15px; border-radius:8px; border:2px solid #444;">`;
                    
                    html += `<table>`;
                    html += `<tr><th>Esito</th><th>Prob</th><th>Q.Reale</th><th>Bet365</th></tr>`;
                    html += `<tr><td><b>1</b></td><td><span style="color:#00ff00; font-weight:900; font-size:16px;">${data.prob_1}%</span></td><td style="color:#ffffff; font-weight:bold;">${quota1}</td><td>${formatOdd(quota1, b365_1)}</td></tr>`;
                    html += `<tr><td><b>X</b></td><td><span style="color:#00ff00; font-weight:900; font-size:16px;">${data.prob_X}%</span></td><td style="color:#ffffff; font-weight:bold;">${quotaX}</td><td>${formatOdd(quotaX, b365_X)}</td></tr>`;
                    html += `<tr><td><b>2</b></td><td><span style="color:#00ff00; font-weight:900; font-size:16px;">${data.prob_2}%</span></td><td style="color:#ffffff; font-weight:bold;">${quota2}</td><td>${formatOdd(quota2, b365_2)}</td></tr>`;
                    html += `</table>`;

                    html += `<div style="margin-top:15px; border-top:2px dashed #555; padding-top:15px; font-size:14px; background: transparent;">`;
                    html += `<div style="display:flex; justify-content:space-between; margin-bottom:8px; background:#111; padding:5px; border-radius:4px;"><span style="color:#ffffff; background:transparent;"><b>MG Casa 1-3:</b> <span style="color:#00bfff; font-weight:bold; font-size:15px; background:transparent;">${data.mg_casa_13}%</span></span> <span style="color:#ffffff; font-weight:bold; background:transparent;">(Q: ${quotaMgCasa})</span></div>`;
                    html += `<div style="display:flex; justify-content:space-between; margin-bottom:15px; background:#111; padding:5px; border-radius:4px;"><span style="color:#ffffff; background:transparent;"><b>MG Trasf 1-3:</b> <span style="color:#00bfff; font-weight:bold; font-size:15px; background:transparent;">${data.mg_fuori_13}%</span></span> <span style="color:#ffffff; font-weight:bold; background:transparent;">(Q: ${quotaMgFuori})</span></div>`;
                    html += `<div style="text-align:center; background:#222; padding:10px; border-radius:6px; font-weight:bold; color:#ffffff; border:1px solid #666; font-size:15px;">Gol Attesi: <span style="color:#00ff00; font-size:18px; background:transparent;">${data.exp_home}</span> - <span style="color:#00ff00; font-size:18px; background:transparent;">${data.exp_away}</span></div>`;
                    html += `</div></div>`;
                    
                    if(data.suggestions.length > 0) {
                        html += `<div style="margin-top:15px; background:rgba(0, 230, 118, 0.1); border:1px solid #00e676; padding:10px; border-radius:8px;">`;
                        html += `<b style="color:#00e676; display:block; margin-bottom:5px;">💎 CONSIGLI DI VALORE:</b>`;
                        data.suggestions.forEach(s => {
                            html += `✅ <span style="color:#fff; font-weight:bold;">${s}</span><br>`;
                        });
                        html += `</div>`;
                    }
                    
                    if(data.news_insights && data.news_insights.length > 0) {
                        html += `<div style="margin-top:15px; background:rgba(30, 144, 255, 0.1); border:1px solid #1e90ff; padding:10px; border-radius:8px;">`;
                        html += `<b style="color:#1e90ff; display:block; margin-bottom:5px;">📰 AI NEWS RADAR:</b>`;
                        data.news_insights.forEach(n => {
                            html += `<span style="color:#fff; font-size:13px;">${n}</span><br>`;
                        });
                        html += `</div>`;
                    }
                    
                    resultDiv.innerHTML = html;
                } else {
                    const errorData = JSON.parse(response.responseText);
                    resultDiv.innerHTML = `<span style="color:#ff4444; font-weight:bold;">Errore: ${errorData.error}</span>`;
                }
            },
            onerror: function(err) {
                resultDiv.innerHTML = '<span style="color:#ff4444; font-weight:bold;">Impossibile connettersi al server. Avvia_AI_Betting.bat è aperto?</span>';
            }
        });
    });

    
    // --- PULSANTE NEWS SEPARATO ---
    const newsBtn = shadow.getElementById('ai-news');
    const newsDiv = shadow.getElementById('ai-news-result');
    newsBtn.addEventListener('click', function() {
        if(!matchSelect.value) return;
        const parts = matchSelect.value.split('|');
        if(parts.length < 2) return;
        const home = parts[0];
        const away = parts[1];
        newsDiv.innerHTML = '<span style="color:#1e90ff;">Ricerca notizie in corso... ⏳</span>';
        GM_xmlhttpRequest({
            method: "GET",
            url: "http://127.0.0.1:5000/news?home=" + encodeURIComponent(home) + "&away=" + encodeURIComponent(away),
            onload: function(response) {
                if(response.status === 200) {
                    const data = JSON.parse(response.responseText);
                    let html = '<div style="background:rgba(30, 144, 255, 0.1); border:1px solid #1e90ff; padding:10px; border-radius:8px;">';
                    html += '<b style="color:#1e90ff; display:block; margin-bottom:5px;">📰 AI NEWS RADAR:</b>';
                    data.news_insights.forEach(n => {
                        html += '<span style="color:#fff; font-size:13px; display:block; margin-bottom:4px;">' + n + '</span>';
                    });
                    html += '</div>';
                    newsDiv.innerHTML = html;
                }
            },
            onerror: function() {
                newsDiv.innerHTML = '<span style="color:red;">Errore di connessione.</span>';
            }
        });
    });

    // --- HEARTBEAT AUTOMATICO ---
    // Avvisa il server ogni 20 secondi che la pagina è aperta.
    // Se chiudi la pagina, il server non riceve più i battiti e si spegne da solo!
    setInterval(() => {
        GM_xmlhttpRequest({ method: "GET", url: "http://127.0.0.1:5000/heartbeat" });
    }, 20000);

})();
