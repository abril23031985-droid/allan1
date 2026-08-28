import re

with open(r'c:\calcio\tampermonkey.user.js', 'r', encoding='utf-8') as f:
    content = f.read()

old_header = r'''        <div id="ai-widget-header" style="cursor: move; background: linear-gradient(90deg, #1f1f1f 0%, #2a2a2a 100%); padding: 12px; margin: -18px -18px 18px -18px; border-radius: 10px 10px 0 0; text-align: center; border-bottom: 2px solid #333;">
            <h3 style="margin:0; color:#ffffff; font-size:16px; font-weight:800; user-select: none; letter-spacing:1px;">⚡ AI <span style="color:#00e676;">BETTING</span> PRO</h3>
        </div>'''
        
new_header = r'''        <div id="ai-widget-header" style="cursor: move; display:flex; justify-content:space-between; align-items:center; background: linear-gradient(90deg, #1f1f1f 0%, #2a2a2a 100%); padding: 12px; margin: -18px -18px 18px -18px; border-radius: 10px 10px 0 0; border-bottom: 2px solid #333;">
            <div style="width:24px;"></div> <!-- Spacer -->
            <h3 style="margin:0; color:#ffffff; font-size:16px; font-weight:800; user-select: none; letter-spacing:1px;">⚡ AI <span style="color:#00e676;">BETTING</span> PRO</h3>
            <div id="ai-minimize" style="cursor:pointer; width:24px; height:24px; line-height:22px; text-align:center; background:#444; border-radius:4px; font-weight:bold; font-size:18px; color:#fff;" title="Riduci a icona">-</div>
        </div>
        <div id="ai-widget-content">'''

content = content.replace(old_header, new_header)

old_end = r'''<div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>
    `;'''
new_end = r'''<div id="ai-result" style="margin-top:20px; font-size:14px; line-height:1.5;"></div>
        </div>
    `;'''
content = content.replace(old_end, new_end)

minimize_js = r'''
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
'''

content = content.replace("document.addEventListener('mouseup', function() { isDragging = false; });", "document.addEventListener('mouseup', function() { isDragging = false; });" + minimize_js)

with open(r'c:\calcio\tampermonkey.user.js', 'w', encoding='utf-8') as f:
    f.write(content)
print("Fatto")
