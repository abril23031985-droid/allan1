import re

with open(r'c:\calcio\api.py', 'r', encoding='utf-8') as f:
    content = f.read()

replacement = '''
    def do_GET(self):
        import time
        start_t = time.time()
        try:
            self._do_GET_impl()
        except Exception as e:
            print("Error:", e)
        finally:
            elapsed = time.time() - start_t
            with open(r'c:\calcio\perf.log', 'a') as f:
                f.write(f"{time.strftime('%H:%M:%S')} | {self.path} | {elapsed:.3f}s\\n")

    def _do_GET_impl(self):'''

content = content.replace("    def do_GET(self):", replacement)

with open(r'c:\calcio\api.py', 'w', encoding='utf-8') as f:
    f.write(content)
