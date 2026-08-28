// ==UserScript==
// @name         AI Betting Advisor - MOBILE STANDALONE
// @namespace    http://tampermonkey.net/
// @version      11.0
// @description  Versione 100% autonoma senza PC
// @author       Antigravity
// @match        *://*/*
// @grant        GM_xmlhttpRequest
// @connect      site.api.espn.com
// @connect      www.football-data.co.uk
// ==/UserScript==

(function() {
    'use strict';

    const LEAGUES = {
        'E0': { name: 'Premier League (Inghilterra)', espn: 'eng.1' },
        'I1': { name: 'Serie A (Italia)', espn: 'ita.1' },
        'SP1': { name: 'La Liga (Spagna)', espn: 'esp.1' },
        'D1': { name: 'Bundesliga (Germania)', espn: 'ger.1' },
        'F1': { name: 'Ligue 1 (Francia)', espn: 'fra.1' }
    };

    let cachedStats = {};

    const host = document.createElement('div');
    host.style.position = 'fixed';
    host.style.top = '20px';
    host.style.right = '20px';
    host.style.zIndex = '999999';
    document.body.appendChild(host);

    const shadow = host.attachShadow({mode: 'open'});

    const widget = document.createElement('div');
    widget.style.width = '360px';
    widget.style.backgroundColor = '#121212';
    widget.style.color = '#ffffff';
    widget.style.border = '2px solid #00e676';
    widget.style.borderRadius = '12px';
    widget.style.padding = '18px';
    widget.style.fontFamily = '"Segoe UI", Roboto, Helvetica, Arial, sans-serif';
    widget.style.boxShadow = '0 10px 30px rgba(0,0,0,0.8), 0 0 20px rgba(0, 230, 118, 0.4)';
    
    const style = document.createElement('style');
    style.textContent = `
        * { box-sizing: border-box; margin: 0; padding: 0; }
        select { width: 100%; margin-bottom: 15px; padding: 10px 12px; background-color: #242424; color: #00e676; font-weight: bold; font-size: 14px; border: 1px solid #444; border-radius: 6px; cursor: pointer; outline: none; }
        select:disabled { opacity: 0.6; cursor: not-allowed; }
        option, optgroup { background-color: #242424; color: #ffffff; }
        optgroup { background-color: #111; color: #00e676; font-style: normal; }
        label { font-size: 13px; color: #eeeeee; font-weight: 600; display: block; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.5px; }
        button { width: 100%; padding: 12px; background: linear-gradient(135deg, #00e676 0%, #00b359 100%); color: #000; border: none; font-weight: 900; font-size: 15px; cursor: pointer; margin-top: 5px; border-radius: 6px; text-transform: uppercase; letter-spacing: 1px; box-shadow: 0 4px 10px rgba(0,230,118,0.3); transition: transform 0.1s; }
        button:hover { transform: scale(1.02); }
        table { width: 100%; text-align: left; border-collapse: collapse; font-size: 15px; background: transparent; }
        th { padding-bottom: 8px; color: #ffffff; font-size: 13px; text-transform: uppercase; border-bottom: 2px solid #555; }
        td { padding: 8px 0; color: #ffffff; border-bottom: 1px solid #333; }
        tr:last-child td { border-bottom: none; }
    `;
    shadow.appendChild(style);

    widget.innerHTML = `
        <div id="ai-widget-header" style="cursor: move; background: linear-gradient(90deg, #1f1f1f 0%, #2a2a2a 100%); padding: 12px; margin: -18px -18px 18px -18px; border-radius: 10px 10px 0 0; text-align: center; border-bottom: 2px solid #333;">
            <h3 style="margin:0; color:#ffffff; font-size:16px; font-weight:800; user-select: none; letter-spacing:1px;">⚡ AI <span style="color:#00e676;">MOBILE</span> PRO</h3>
        </div>
        <label>🏆 Campionato</label>
        <select id="ai-league">
            <option value="">-- Seleziona Campionato --</option>
            ${Object.entries(LEAGUES).map(([id, l]) => `<option value="${id}">${l.name}</option>`).join('')}
        </select>
        <label>📅 Calendario Partite</label>
        <select id="ai-match" disabled><option value="">Prima scegli il campionato</option></select>
        <button id="ai-predict">📊 Calcola Quote e Valore</button>
        <div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>
    `;
    shadow.appendChild(widget);

    const header = shadow.getElementById('ai-widget-header');
    let isDragging = false, offsetX, offsetY;
    header.addEventListener('mousedown', e => {
        isDragging = true; offsetX = e.clientX - host.getBoundingClientRect().left; offsetY = e.clientY - host.getBoundingClientRect().top;
    });
    document.addEventListener('mousemove', e => {
        if (isDragging) { host.style.left = (e.clientX - offsetX) + 'px'; host.style.top = (e.clientY - offsetY) + 'px'; host.style.bottom = 'auto'; host.style.right = 'auto'; }
    });
    document.addEventListener('mouseup', () => isDragging = false);

    const leagueSelect = shadow.getElementById('ai-league');
    const matchSelect = shadow.getElementById('ai-match');
    const resultDiv = shadow.getElementById('ai-result');

    function formatDate(date) {
        const d = new Date(date);
        let month = '' + (d.getMonth() + 1), day = '' + d.getDate(), year = d.getFullYear();
        if (month.length < 2) month = '0' + month;
        if (day.length < 2) day = '0' + day;
        return [year, month, day].join('');
    }

    leagueSelect.addEventListener('change', function() {
        const lId = this.value;
        if(!lId) { matchSelect.innerHTML = '<option value="">Prima scegli il campionato</option>'; matchSelect.disabled = true; return; }
        
        matchSelect.innerHTML = '<option value="">Ricerca calendario in corso... ⏳</option>';
        matchSelect.disabled = true;

        const espnCode = LEAGUES[lId].espn;
        const now = new Date();
        const start = formatDate(now);
        now.setDate(now.getDate() + 2);
        const end = formatDate(now);
        
        GM_xmlhttpRequest({
            method: "GET",
            url: `https://site.api.espn.com/apis/site/v2/sports/soccer/${espnCode}/scoreboard?dates=${start}-${end}`,
            onload: function(response) {
                if(response.status === 200) {
                    const data = JSON.parse(response.responseText);
                    const events = data.events || [];
                    if (events.length === 0) { matchSelect.innerHTML = '<option value="">Nessuna partita trovata</option>'; return; }
                    
                    const groups = {};
                    events.forEach(e => {
                        const dateObj = new Date(e.date);
                        const day = dateObj.toLocaleDateString('it-IT', { weekday: 'long', day: 'numeric', month: 'short' });
                        const time = dateObj.toLocaleTimeString('it-IT', { hour: '2-digit', minute:'2-digit' });
                        const home = e.competitions[0].competitors.find(c => c.homeAway === 'home').team.name;
                        const away = e.competitions[0].competitors.find(c => c.homeAway === 'away').team.name;
                        const status = e.status.type.shortDetail;
                        
                        // Ignora se iniziata (tranne se è oggi, vabbe')
                        if(!groups[day]) groups[day] = [];
                        groups[day].push({home, away, time, status});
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
        
        // Parallel fetch stats in background
        if(!cachedStats[lId]) {
            resultDiv.innerHTML = '<div style="color:#aaa; text-align:center;">Download database storico... ⏳</div>';
            GM_xmlhttpRequest({
                method: "GET",
                url: `https://www.football-data.co.uk/mmz4281/2627/${lId}.csv`,
                onload: function(res) {
                    if(res.status === 200) {
                        cachedStats[lId] = parseAndCalculateStats(res.responseText);
                        resultDiv.innerHTML = '<div style="color:#00e676; text-align:center;">✅ Database Storico Aggiornato!</div>';
                        setTimeout(()=> { resultDiv.innerHTML = ''; }, 2000);
                    }
                }
            });
        }
    });

    function parseAndCalculateStats(csv) {
        const lines = csv.split('\
').filter(l => l.trim() !== '');
        if(lines.length < 2) return null;
        const headers = lines[0].split(',').map(h => h.trim());
        const matches = [];
        for(let i=1; i<lines.length; i++) {
            const row = lines[i].split(',');
            const obj = {};
            headers.forEach((h, idx) => { obj[h] = row[idx] ? row[idx].trim() : ''; });
            if(obj.HomeTeam && obj.AwayTeam) matches.push(obj);
        }
        
        let total_hg = 0, total_ag = 0, total_m = 0;
        const teams = {};
        
        matches.forEach(m => {
            if(!teams[m.HomeTeam]) teams[m.HomeTeam] = {hm:0, am:0, hg:0, ag:0, hc:0, ac:0};
            if(!teams[m.AwayTeam]) teams[m.AwayTeam] = {hm:0, am:0, hg:0, ag:0, hc:0, ac:0};
            
            if(m.FTHG === '' || m.FTAG === '') return;
            const hg = parseInt(m.FTHG), ag = parseInt(m.FTAG);
            if(isNaN(hg) || isNaN(ag)) return;
            
            total_hg += hg; total_ag += ag; total_m++;
            teams[m.HomeTeam].hm++; teams[m.HomeTeam].hg += hg; teams[m.HomeTeam].hc += ag;
            teams[m.AwayTeam].am++; teams[m.AwayTeam].ag += ag; teams[m.AwayTeam].ac += hg;
        });
        
        const avg_h = total_m > 0 ? total_hg / total_m : 1;
        const avg_a = total_m > 0 ? total_ag / total_m : 1;
        
        const strengths = {};
        for(let t in teams) {
            const hm = teams[t].hm, am = teams[t].am;
            strengths[t] = {
                att_h: hm > 0 ? (teams[t].hg / hm) / avg_h : 1.0,
                def_h: hm > 0 ? (teams[t].hc / hm) / avg_a : 1.0,
                att_a: am > 0 ? (teams[t].ag / am) / avg_a : 1.0,
                def_a: am > 0 ? (teams[t].ac / am) / avg_h : 1.0
            };
        }
        
        return { strengths, avg_h, avg_a, matches, csv_preview: csv.substring(0, 200) };
    }

    function matchTeam(input, db_teams) {
        input = input.toLowerCase();
        const aliases = {
            'manchester city': 'Man City', 'manchester united': 'Man United',
            'nottingham forest': "Nott'm Forest", 'wolverhampton wanderers': 'Wolves',
            'internazionale': 'Inter', 'paris saint-germain': 'Paris SG',
            'borussia mönchengladbach': "M'gladbach", 'eintracht frankfurt': 'Ein Frankfurt',
            '1. fc köln': 'FC Koln', '1. fc heidenheim 1846': 'Heidenheim',
            'bayer leverkusen': 'Leverkusen', 'borussia dortmund': 'Dortmund',
            'vfb stuttgart': 'Stuttgart', 'rb leipzig': 'RB Leipzig'
        };
        if(aliases[input]) return aliases[input];
        for(let t of db_teams) { if(t.toLowerCase() === input || t.toLowerCase().includes(input) || input.includes(t.toLowerCase())) return t; }
        const i_words = input.replace('-', ' ').split(' ').filter(w => w.length>3);
        for(let t of db_teams) {
            const t_words = t.toLowerCase().replace('-', ' ').split(' ').filter(w => w.length>3);
            if(i_words.some(w => t_words.includes(w))) return t;
        }
        return input;
    }

    function factorial(n) { let r=1; for(let i=2; i<=n; i++) r*=i; return r; }

    shadow.getElementById('ai-predict').addEventListener('click', function() {
        const matchVal = matchSelect.value;
        const lId = leagueSelect.value;
        if(!matchVal || !lId || !cachedStats[lId]) return;
        
        const [home_input, away_input] = matchVal.split('|');
        const dbStats = cachedStats[lId];
        const dbTeams = Object.keys(dbStats.strengths);
        
        const home = matchTeam(home_input, dbTeams);
        const away = matchTeam(away_input, dbTeams);
        
        if(!dbStats.strengths[home] || !dbStats.strengths[away]) {
            if(dbTeams.length === 0) {
                alert("🔴 ERRORE CRITICO! Il database è vuoto!\n\nIl sito delle statistiche sta bloccando il tuo telefono. Ecco cosa ha ricevuto il browser invece dei dati:\n\n" + dbStats.csv_preview);
            }
            resultDiv.innerHTML = `<span style="color:red; font-size:12px;">Errore: Squadre non riconosciute: <b>${home}</b> oppure <b>${away}</b>.<br>Seleziona un'altra partita o riprova.<br><br><i style="color:#888;">(Debug info: Squadre presenti: ${dbTeams.join(', ')})</i></span>`;
            return;
        }
        
        const h_st = dbStats.strengths[home], a_st = dbStats.strengths[away];
        const exp_home = h_st.att_h * a_st.def_a * dbStats.avg_h;
        const exp_away = a_st.att_a * h_st.def_h * dbStats.avg_a;
        
        let p1=0, pX=0, p2=0, mgC=0, mgF=0;
        for(let h=0; h<=10; h++) {
            for(let a=0; a<=10; a++) {
                const prob = (Math.exp(-exp_home) * Math.pow(exp_home, h) / factorial(h)) * 
                             (Math.exp(-exp_away) * Math.pow(exp_away, a) / factorial(a));
                if(h>a) p1+=prob; else if(h===a) pX+=prob; else p2+=prob;
            }
        }
        for (let h=1; h<=3; h++) mgC += Math.exp(-exp_home)*Math.pow(exp_home,h)/factorial(h);
        for (let a=1; a<=3; a++) mgF += Math.exp(-exp_away)*Math.pow(exp_away,a)/factorial(a);

        let b365_1="--", b365_X="--", b365_2="--";
        for(let i = dbStats.matches.length-1; i>=0; i--) {
            const m = dbStats.matches[i];
            if(m.HomeTeam === home && m.AwayTeam === away && m.B365H) {
                b365_1 = parseFloat(m.B365H).toFixed(2);
                b365_X = parseFloat(m.B365D).toFixed(2);
                b365_2 = parseFloat(m.B365A).toFixed(2);
                break;
            }
        }
        
        const q1 = p1>0 ? (1/p1).toFixed(2) : "N/A";
        const qX = pX>0 ? (1/pX).toFixed(2) : "N/A";
        const q2 = p2>0 ? (1/p2).toFixed(2) : "N/A";
        const qMgC = mgC>0 ? (1/mgC).toFixed(2) : "N/A";
        const qMgF = mgF>0 ? (1/mgF).toFixed(2) : "N/A";

        function formatOdd(real, bookie) {
            if(bookie !== "--" && parseFloat(bookie) > parseFloat(real)) return `<span style="background-color:#d50000; color:#fff; padding:3px 6px; border-radius:4px; font-weight:bold; box-shadow:0 0 5px red;">${bookie} VALUE</span>`;
            return `<span style="color:#aaaaaa;">${bookie}</span>`;
        }

        let html = `<div style="text-align:center; margin-bottom:15px; background:transparent !important;">
            <span style="font-size:18px; font-weight:900; color:#ffffff; background:#333 !important; padding:5px 10px; border-radius:5px; border:1px solid #555;">${home_input} vs ${away_input}</span>
            </div>
            <div style="background-color:#000000 !important; padding:15px; border-radius:8px; border:2px solid #444;">
            <table style="width:100%; text-align:left; border-collapse:collapse; font-size:15px; background-color:transparent !important;">
            <tr style="color:#ffffff; font-size:13px; text-transform:uppercase; border-bottom:2px solid #555; background-color:transparent !important;"><th style="padding-bottom:8px; background-color:transparent !important;">Esito</th><th style="padding-bottom:8px; background-color:transparent !important;">Prob</th><th style="padding-bottom:8px; background-color:transparent !important;">Q.Reale</th><th style="padding-bottom:8px; background-color:transparent !important;">Bet365</th></tr>
            <tr style="border-bottom:1px solid #333; background-color:transparent !important;"><td style="padding:8px 0; color:#ffffff; background-color:transparent !important;"><b>1</b></td><td style="background-color:transparent !important;"><span style="color:#00ff00; font-weight:900; font-size:16px;">${(p1*100).toFixed(1)}%</span></td><td style="color:#ffffff; font-weight:bold; background-color:transparent !important;">${q1}</td><td style="background-color:transparent !important;">${formatOdd(q1, b365_1)}</td></tr>
            <tr style="border-bottom:1px solid #333; background-color:transparent !important;"><td style="padding:8px 0; color:#ffffff; background-color:transparent !important;"><b>X</b></td><td style="background-color:transparent !important;"><span style="color:#00ff00; font-weight:900; font-size:16px;">${(pX*100).toFixed(1)}%</span></td><td style="color:#ffffff; font-weight:bold; background-color:transparent !important;">${qX}</td><td style="background-color:transparent !important;">${formatOdd(qX, b365_X)}</td></tr>
            <tr style="background-color:transparent !important;"><td style="padding:8px 0; color:#ffffff; background-color:transparent !important;"><b>2</b></td><td style="background-color:transparent !important;"><span style="color:#00ff00; font-weight:900; font-size:16px;">${(p2*100).toFixed(1)}%</span></td><td style="color:#ffffff; font-weight:bold; background-color:transparent !important;">${q2}</td><td style="background-color:transparent !important;">${formatOdd(q2, b365_2)}</td></tr>
            </table>
            <div style="margin-top:15px; border-top:2px dashed #555; padding-top:15px; font-size:14px; background: transparent !important;">
            <div style="display:flex; justify-content:space-between; margin-bottom:8px; background:#111 !important; padding:5px; border-radius:4px;"><span style="color:#ffffff; background:transparent !important;"><b>MG Casa 1-3:</b> <span style="color:#00bfff; font-weight:bold; font-size:15px; background:transparent !important;">${(mgC*100).toFixed(1)}%</span></span> <span style="color:#ffffff; font-weight:bold; background:transparent !important;">(Q: ${qMgC})</span></div>
            <div style="display:flex; justify-content:space-between; margin-bottom:15px; background:#111 !important; padding:5px; border-radius:4px;"><span style="color:#ffffff; background:transparent !important;"><b>MG Trasf 1-3:</b> <span style="color:#00bfff; font-weight:bold; font-size:15px; background:transparent !important;">${(mgF*100).toFixed(1)}%</span></span> <span style="color:#ffffff; font-weight:bold; background:transparent !important;">(Q: ${qMgF})</span></div>
            <div style="text-align:center; background:#222 !important; padding:10px; border-radius:6px; font-weight:bold; color:#ffffff; border:1px solid #666; font-size:15px;">Gol Attesi: <span style="color:#00ff00; font-size:18px; background:transparent !important;">${exp_home.toFixed(2)}</span> - <span style="color:#00ff00; font-size:18px; background:transparent !important;">${exp_away.toFixed(2)}</span></div>
            </div></div>`;
        
        let suggs = [];
        if(p1 > 0.5) suggs.push(`Esito Finale 1 (${(p1*100).toFixed(1)}%)`);
        else if(p2 > 0.5) suggs.push(`Esito Finale 2 (${(p2*100).toFixed(1)}%)`);
        if((1 - Math.exp(-(exp_home+exp_away)) * (1 + (exp_home+exp_away) + Math.pow((exp_home+exp_away),2)/2)) > 0.6) suggs.push(`Over 2.5`);
        
        if(suggs.length > 0) {
            html += `<div style="margin-top:15px; background:rgba(0, 230, 118, 0.1); border:1px solid #00e676; padding:10px; border-radius:8px;"><b style="color:#00e676; display:block; margin-bottom:5px;">💎 CONSIGLI DI VALORE:</b>`;
            suggs.forEach(s => html += `✅ <span style="color:#fff; font-weight:bold;">${s}</span><br>`);
            html += `</div>`;
        }
        resultDiv.innerHTML = html;
    });
})();
