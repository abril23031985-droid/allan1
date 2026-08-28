import os, time
os.system('start "" pythonw test_sys.py')
time.sleep(1)
with open('test_sys.log') as f:
    print(f.read())
