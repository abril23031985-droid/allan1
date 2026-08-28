import sys
try:
    sys.stderr.write("Hello")
    open("test_stderr.log", "w").write("OK")
except Exception as e:
    open("test_stderr.log", "w").write(str(type(e)) + " " + str(e))
