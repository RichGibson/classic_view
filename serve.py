#!/usr/bin/env python3
"""Classic View: a 1990-era desktop view of a folder, in your browser.

Put this folder (classic_view) inside the folder you want to look at, then:

    python3 classic_view/serve.py                  # shows the folder above classic_view
    python3 classic_view/serve.py 8080             # on another port
    python3 classic_view/serve.py 8000 ~/Pictures  # shows some other folder
    python3 classic_view/serve.py --tailscale      # reachable from your tailnet too
    python3 classic_view/serve.py --host 0.0.0.0   # reachable from any network (careful)

and open http://localhost:8000/

  /           the desktop (classic_view/index.html)
  /_app/...   the desktop's own files (styles, font, markdown reader)
  /_ls/<dir>/ a folder's contents as JSON, like nginx's autoindex_format json
  anything else is a file from the folder being shown.

The classic_view folder is left out of the listings. By default only this
computer can connect (127.0.0.1). With --tailscale it also listens on this
machine's Tailscale address, so devices on your tailnet can open it (read-only:
nothing can be changed or deleted from the desktop). Needs Python 3.7 or later,
nothing else.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from email.utils import formatdate
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

APP = os.path.dirname(os.path.realpath(__file__))


class Handler(SimpleHTTPRequestHandler):
    root = None  # the folder being shown; set in main()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/_ls" or path.startswith("/_ls/"):
            return self.listing(unquote(path[len("/_ls"):]))
        return super().do_GET()

    def translate_path(self, path):
        p = urlsplit(path).path
        if p == "/":
            return os.path.join(APP, "index.html")
        if p.startswith("/_app/"):
            rel = p[len("/_app"):]
            if any(part.startswith(".") for part in unquote(rel).split("/")):
                return os.path.join(APP, ".missing")  # no .git and the like
            self.directory = APP
            return super().translate_path(rel)
        self.directory = self.root
        return super().translate_path(path)

    def listing(self, rel):
        folder = os.path.realpath(os.path.join(self.root, rel.lstrip("/")))
        if not (folder == self.root or folder.startswith(self.root + os.sep)) or not os.path.isdir(folder):
            return self.send_error(404)
        items = []
        for name in sorted(os.listdir(folder)):
            full = os.path.join(folder, name)
            if os.path.realpath(full) == APP:
                continue  # don't show the desktop's own folder
            try:
                st = os.stat(full)
            except OSError:
                continue
            item = {"name": name,
                    "type": "directory" if os.path.isdir(full) else "file",
                    "mtime": formatdate(st.st_mtime, usegmt=True)}
            if item["type"] == "file":
                item["size"] = st.st_size
            items.append(item)
        body = json.dumps(items).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def tailscale_ip():
    """This machine's Tailscale IPv4 address, or exit with a message."""
    for exe in (shutil.which("tailscale"), "/Applications/Tailscale.app/Contents/MacOS/Tailscale"):
        if exe and os.path.exists(exe):
            try:
                out = subprocess.run([exe, "ip", "-4"], capture_output=True, text=True, timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                continue
            ip = out.stdout.strip().splitlines()[0] if out.returncode == 0 and out.stdout.strip() else ""
            if ip:
                return ip
    sys.exit("Could not find a Tailscale address. Is Tailscale installed and connected?")


def main():
    ap = argparse.ArgumentParser(description="Classic View: a 1990-era desktop view of a folder.")
    ap.add_argument("port", nargs="?", type=int, default=8000, help="port to listen on (default 8000)")
    ap.add_argument("folder", nargs="?", help="folder to show (default: the folder classic_view is in)")
    where = ap.add_mutually_exclusive_group()
    where.add_argument("--tailscale", action="store_true",
                       help="also listen on this machine's Tailscale address")
    where.add_argument("--host", default="127.0.0.1",
                       help="address to listen on (default 127.0.0.1, this computer only)")
    args = ap.parse_args()

    root = os.path.realpath(os.path.expanduser(args.folder)) if args.folder else os.path.dirname(APP)
    if not os.path.isdir(root):
        sys.exit(f"Not a folder: {root}")
    Handler.root = root
    handler = partial(Handler, directory=root)

    hosts = ["127.0.0.1", tailscale_ip()] if args.tailscale else [args.host]
    servers = [ThreadingHTTPServer((h, args.port), handler) for h in hosts]
    print(f"Classic View of {root}   (Ctrl-C to stop)")
    for h in hosts:
        shown = "localhost" if h == "127.0.0.1" else h
        print(f"  http://{shown}:{args.port}/", flush=True)
    for extra in servers[1:]:
        threading.Thread(target=extra.serve_forever, daemon=True).start()
    try:
        servers[0].serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
