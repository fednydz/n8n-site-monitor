#!/usr/bin/env python3
"""Alert by email when the YouTube channel subscriber count increases."""
import json, os, re, smtplib, ssl, sys, urllib.request
from email.message import EmailMessage

CHANNEL = "https://www.youtube.com/@mounir-djouida/about"
STATE = os.path.join(os.path.dirname(__file__), "..", "state", "subs.json")

def fetch_count():
    req = urllib.request.Request(CHANNEL, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    m = re.search(r'"subscriberCountText"\s*:\s*"([\d.,]+)\s*([KMB]?)\s*subscribers"', html)
    if not m:
        raise RuntimeError("subscriber count not found in channel page")
    num = float(m.group(1).replace(",", ""))
    mult = {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}[m.group(2)]
    return int(num * mult)

def send_email(subject, body):
    user, pw = os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"]
    msg = EmailMessage()
    msg["From"] = msg["To"] = user
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(user, pw)
        s.send_message(msg)

def main():
    count = fetch_count()
    old = None
    if os.path.exists(STATE):
        old = json.load(open(STATE)).get("count")
    print(f"subscribers now={count} stored={old}")
    if old is not None and count > old:
        send_email(
            f"مشترك جديد في قناة Mounir: صار العدد {count}",
            f"زاد عدد مشتركي قناة Mounir (@mounir-djouida) من {old} إلى {count}.\n"
            f"https://www.youtube.com/@mounir-djouida",
        )
        print("alert sent")
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump({"count": count}, open(STATE, "w"))

if __name__ == "__main__":
    main()
