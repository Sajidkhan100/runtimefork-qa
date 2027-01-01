"""Small stdlib JSON API + local static UI; no network during queries."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import argparse, json
from .core import Retrieval, ROOT

ENGINE=Retrieval()
class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200, mime="application/json; charset=utf-8"):
        payload=data if isinstance(data,bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type",mime); self.send_header("Content-Length",str(len(payload)))
        self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(payload)
    def do_GET(self):
        p=urlsplit(self.path).path
        if p=="/health":
            self.reply({"status":"ok","symbols":len(ENGINE.index)})
        elif p=="/":
            self.reply((ROOT/"static/index.html").read_bytes(),mime="text/html; charset=utf-8")
        else:
            self.reply({"error":"not found"},404)
    def do_POST(self):
        if urlsplit(self.path).path!="/api/answer":
            return self.reply({"error":"not found"},404)
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=8192:
                return self.reply({"error":"invalid body length"},400)
            req=json.loads(self.rfile.read(size))
            if not isinstance(req,dict): raise ValueError("JSON object expected.")
            self.reply(ENGINE.answer(req.get("query"),req.get("version") or None, req.get("mode","selective")))
        except (ValueError, TypeError, UnicodeDecodeError) as e:
            self.reply({"error":str(e)},400)
    def log_message(self,fmt,*args):
        # Do not persist prompts in logs.
        pass

def main():
    p=argparse.ArgumentParser(); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=8000)
    args=p.parse_args()
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
if __name__=="__main__": main()
