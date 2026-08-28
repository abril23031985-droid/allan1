import sys
try:
 print('Hello')
 open('test_w.log', 'w').write('OK')
except Exception as e:
 open('test_w.log', 'w').write(str(e))