"""Quick test for web app"""
import sys, io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from trisphere.web.app import app
print("OK! Routes:", [str(r.rule) for r in app.url_map.iter_rules()])
