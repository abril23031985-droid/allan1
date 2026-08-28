import sys
with open('c:/calcio/tampermonkey_mobile.user.js', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\\`', '`').replace('\\${', '${')

with open('c:/calcio/tampermonkey_mobile.user.js', 'w', encoding='utf-8') as f:
    f.write(c)
print("FIXED")
