"""Web view for Handover. Run: python web.py, then open port 8000."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import relate
from app import DB, PEOPLE, impact

STYLE = """body{font-family:system-ui,sans-serif;max-width:760px;margin:32px auto;padding:0 16px;color:#1c2430}
a.p{display:inline-block;padding:8px 18px;margin-right:8px;border:1px solid #1c2430;border-radius:20px;text-decoration:none;color:inherit}
a.on{background:#1c2430;color:#fff}.card{border:1px solid #ddd;border-radius:10px;padding:12px 16px;margin:12px 0}
.n{display:inline-block;padding:4px 10px;border-radius:6px;background:#eef1f5;margin:3px 0}
.root{background:#ffd9d4;font-weight:600}.todo{background:#fff3c4;padding:12px 16px;border-radius:10px}"""

def page(who, rows):
    links = "".join(f'<a class="p{" on" if p == who else ""}" href="/?who={p}">{p}</a>' for p in PEOPLE)
    body = f"<h1>Handover</h1><p>Who is leaving?</p><p>{links}</p>"
    if who:
        todo = [r[0] for r in rows if r[1] == who and r[0] == r[2]]
        body += f"<h2>{len(rows)} assets at risk if {escape(who)} leaves</h2>"
        body += f'<p class="todo"><b>Hand over first:</b> {escape(", ".join(todo) or "nothing")}</p>'
        for name, owner, _, chain in rows:
            steps = " &rarr; needs &rarr; ".join(
                f'<span class="n{" root" if i == len(chain) - 1 else ""}">{escape(n)}</span>'
                for i, n in enumerate(chain))
            body += f'<div class="card"><b>{escape(name)}</b> (owner: {escape(owner)})<br>{steps}</div>'
    return ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f"<title>Handover</title><style>{STYLE}</style>{body}")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        who = parse_qs(urlparse(self.path).query).get("who", [""])[0]
        who = who if who in PEOPLE else ""
        rows = []
        if who:
            with relate.connect(DB) as db:
                rows = impact(db, who)
        data = page(who, rows).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print("Open http://localhost:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
