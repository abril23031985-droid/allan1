import os, time
os.system('start "" pythonw test_sys.py')
time.sleep(1)
print(open('test_sys.log').read())
