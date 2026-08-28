import sys
with open('c:/calcio/tampermonkey_mobile.user.js', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\\n', '\n')

with open('c:/calcio/tampermonkey_mobile.user.js', 'w', encoding='utf-8') as f:
    f.write(c)
print("FIXED NEWLINES")
