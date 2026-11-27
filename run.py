#!/usr/bin/env python3
"""Start the Live Agent Co-Pilot:  python run.py [--port 8000] [--reset]"""
import argparse, os, threading, webbrowser
from copilot import config, db, seed, server

ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8000)
ap.add_argument("--host", default="127.0.0.1")
ap.add_argument("--reset", action="store_true", help="delete the local database and re-seed demo data")
a = ap.parse_args()
if a.reset and os.path.exists(config.DB_PATH):
    for ext in ("", "-wal", "-shm"):
        if os.path.exists(config.DB_PATH + ext):
            os.remove(config.DB_PATH + ext)
db.init()
seed.seed()
srv = server.make_server(a.host, a.port)
url = f"http://{a.host}:{a.port}"
print(f"\n  Live Agent Co-Pilot running at {url}\n  Demo logins (password {seed.DEMO_PASSWORD}): "
      + ", ".join(u[0] for u in seed.USERS) + "\n  Ctrl+C to stop.\n")
threading.Timer(0.8, lambda: webbrowser.open(url)).start()
try:
    srv.serve_forever()
except KeyboardInterrupt:
    print("Stopped.")
