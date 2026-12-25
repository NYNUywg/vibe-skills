#!/usr/bin/env python3
"""serve_cors.py - tiny local static server with CORS so the Douyin creator page can fetch a big video.

Why: the browse browser relay copies uploads and caps them at 50 MB per call; a 350 MB episode
cannot go through browse.upload. Instead, serve the renders/ folder on 127.0.0.1 with CORS, and
let the page fetch the file into a Blob and hand it to the <input type=file> (see upload_video.js).

    python3 serve_cors.py <dir> [port]        # default port 8766, runs until killed

Check: curl -sI http://127.0.0.1:8766/<file>.mp4 | head -3
"""
import functools
import http.server
import sys


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Expose-Headers", "*")
        super().end_headers()

    def log_message(self, *a):
        pass


def main():
    directory = sys.argv[1] if len(sys.argv) > 1 else "renders"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8766
    print(f"serving {directory} on http://127.0.0.1:{port} (CORS *)", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=directory)).serve_forever()


if __name__ == "__main__":
    main()
