import sys
try:
    print("Hello")
    open("test_sys.log", "w").write("Printed ok")
except Exception as e:
    open("test_sys.log", "w").write("Exception: " + str(e))
