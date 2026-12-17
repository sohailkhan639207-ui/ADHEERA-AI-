from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from datetime import datetime, timezone
import json

BASE = Path(__file__).resolve().parent.parent
SKILLS = BASE / "skills"

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ADHEERA AI</title>
<style>
body {
 background:#080d18;color:#e8efff;
 font-family:Arial;padding:20px;
}
h1 {color:#55b9ff}
.card {
 background:#111c2e;border:1px solid #263957;
 border-radius:14px;padding:18px;margin:15px 0;
}
input {
 width:90%;padding:14px;background:#18263b;
 color:white;border:1px solid #456;border-radius:8px;
}
button {
 background:#087dce;color:white;border:0;
 padding:13px;border-radius:9px;margin-top:12px;
}
</style>
</head>
<body>
<h1>ADHEERA AI</h1>
<p>Institutional Intelligence Terminal</p>

<div class="card">
<h3>System Status</h3>
<div id="status">Connecting...</div>
</div>

<div class="card">
<h3>Trading Research Skills</h3>
<div id="skills"></div>
</div>

<div class="card">
<h3>AI Research Assistant</h3>
<input id="question" placeholder="Ask ADHEERA AI">
<br>
<button onclick="ask()">Ask ADHEERA</button>
<p id="answer"></p>
</div>

<script>
async function load() {
 let h = await fetch('/api/health');
 let d = await h.json();
 document.getElementById('status').innerText =
 d.status + ' | Version ' + d.version;

 let s = await fetch('/api/skills');
 let data = await s.json();

 document.getElementById('skills').innerHTML =
 data.skills.map(x =>
 '<p>' + x.name + ' : ' +
 (x.installed ? 'Installed' : 'Missing') + '</p>'
 ).join('');
}

async function ask() {
 let q = document.getElementById('question').value;
 let r = await fetch('/api/research', {
  method:'POST',
  headers:{'Content-Type':'application/json'},
  body:JSON.stringify({question:q})
 });
 let d = await r.json();
 document.getElementById('answer').innerText = d.answer;
}
load();
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif self.path == "/api/health":
            self.send_json({
                "name": "ADHEERA AI",
                "status": "online",
                "version": "0.2.0",
                "time": datetime.now(timezone.utc).isoformat()
            })

        elif self.path == "/api/skills":
            names = [
                "trader-news",
                "trader-analyst",
                "trader-screener",
                "trader-alerts",
                "trader-risk",
                "timesfm-forecasting"
            ]
            skills = []
            for name in names:
                file = SKILLS / name / "SKILL.md"
                skills.append({
                    "name": name,
                    "installed": file.is_file()
                })
            self.send_json({"skills": skills})

        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        if self.path != "/api/research":
            self.send_json({"error": "Not found"}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 10000:
                self.send_json({"error": "Request too large"}, 413)
                return

            data = json.loads(self.rfile.read(length))
            question = str(data.get("question", "")).strip()

            if not question:
                self.send_json({"answer": "Please enter a question."}, 400)
                return

            self.send_json({
                "answer": (
                    "ADHEERA Research Core received: " + question +
                    ". AI model and live market data are not connected yet. "
                    "No trading recommendation has been generated."
                )
            })

        except Exception:
            self.send_json({"error": "Invalid request"}, 400)

print("Starting ADHEERA AI...")
print("Dashboard: http://127.0.0.1:8001")

HTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
