"""Read-only localhost fixture server; not an IAM/cloud/vehicle API."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .engine import ROOT, CONTROL_IDS
import argparse

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parts=self.path.split("/")
        if len(parts)!=3 or parts[1] not in {"mixed","passing"} or parts[2].removesuffix(".json") not in CONTROL_IDS or not parts[2].endswith(".json"):
            self.send_error(404); return
        raw=(ROOT/"fixtures"/parts[1]/parts[2]).read_bytes()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--port",type=int,default=8765); a=p.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",a.port),Handler) as server:
        print(f"Simulation at http://127.0.0.1:{server.server_port}",flush=True); server.serve_forever()
