import os
try:
    print("file:", __file__)
    print("dir:", os.path.dirname(__file__))
    print("abs:", os.path.abspath(os.path.dirname(__file__)))
except Exception as e:
    print(e)
