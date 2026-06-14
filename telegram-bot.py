#!/usr/bin/env python3
"""
Telegram Alert Bot untuk Alertmanager webhook
Ganti BOT_TOKEN dan CHAT_ID dengan milikmu
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json, urllib.request, urllib.parse, os

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(text):
    url  = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text, "parse_mode": "HTML"}).encode()
    try:
        urllib.request.urlopen(url, data, timeout=5)
    except Exception as e:
        print(f"Telegram error: {e}")

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length  = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length))
        for alert in payload.get("alerts", []):
            status   = alert.get("status", "").upper()
            name     = alert["labels"].get("alertname", "Unknown")
            summary  = alert["annotations"].get("summary", "-")
            desc     = alert["annotations"].get("description", "-")
            severity = alert["labels"].get("severity", "info").upper()
            icon     = "🔴" if status == "FIRING" else "✅"
            msg = (f"{icon} <b>[{status}] {name}</b>\n"
                   f"Severity: {severity}\n"
                   f"Summary: {summary}\n"
                   f"Detail: {desc}")
            send_telegram(msg)
            print(f"Alert sent: {name} - {status}")
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    print("Telegram bot listening on :5001 ...")
    HTTPServer(("0.0.0.0", 5001), Handler).serve_forever()

