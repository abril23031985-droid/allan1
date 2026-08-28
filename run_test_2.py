import os, time
os.system('start "" pythonw test_stderr.py')
time.sleep(1)
with open('test_stderr.log') as f:
    print(f.read())
