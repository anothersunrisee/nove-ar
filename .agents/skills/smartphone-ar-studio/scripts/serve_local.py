#!/usr/bin/env python3
"""
Server lokal HTTP untuk menguji WebAR + Vanity URL Slug (/pcfullsetup, /cpu, /ar, dll.)
tanpa harus deploy ke Vercel terlebih dahulu.
"""
import argparse
import http.server
import mimetypes
import os
import socketserver
from pathlib import Path

mimetypes.add_type("model/gltf-binary", ".glb")
mimetypes.add_type("application/octet-stream", ".mind")


class VanityWebARHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        raw = path.split("?", 1)[0].split("#", 1)[0]
        mapped = super().translate_path(path)
        if raw != "/" and "." not in Path(raw).name and not os.path.exists(mapped):
            return os.path.join(self.directory, "index.html")
        return mapped

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    p = argparse.ArgumentParser(description="Jalankan server WebAR lokal dengan dukungan vanity route.")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--dir", default="webar")
    args = p.parse_args()

    target_dir = Path(args.dir).resolve()
    handler = lambda *a, **kw: VanityWebARHandler(*a, directory=str(target_dir), **kw)
    with socketserver.ThreadingTCPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Serving WebAR ({target_dir}) at http://localhost:{args.port}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
