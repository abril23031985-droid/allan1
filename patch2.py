import re

with open(r'c:\calcio\tampermonkey.user.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Aggiungi il pulsante News dopo il pulsante Calcola
old_btn = '<button id="ai-predict">'
new_btn = '''<button id="ai-predict">'''
# Non tocchiamo il pulsante calcola, aggiungiamo il pulsante news dopo il div ai-result
old_result = '<div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>'
new_result = '''<div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>
        <button id="ai-news" style="margin-top:10px; background:linear-gradient(135deg, #1e90ff, #0066cc); font-size:13px; padding:10px;">📰 Cerca Notizie Squadre</button>
        <div id="ai-news-result" style="margin-top:10px; font-size:13px;"></div>'''

content = content.replace(old_result, new_result)

# 2. Aggiungi la logica JS per il pulsante news (prima del heartbeat)
news_js = '''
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
            url: "http://localhost:5000/news?home=" + encodeURIComponent(home) + "&away=" + encodeURIComponent(away),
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
'''

# Inseriamo prima del heartbeat
content = content.replace('// --- HEARTBEAT AUTOMATICO ---', news_js + '\n    // --- HEARTBEAT AUTOMATICO ---')

with open(r'c:\calcio\tampermonkey.user.js', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fatto!")
