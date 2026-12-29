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

def fetch_fb_followers():
    token = os.environ.get("FB_PAGE_TOKEN", "").strip()
    if token:
        import urllib.parse
        url = ("https://graph.facebook.com/v21.0/1008046595720387"
               f"?fields=followers_count&access_token={token}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.load(urllib.request.urlopen(req, timeout=30))
        return int(data["followers_count"])
    req = urllib.request.Request("https://www.facebook.com/mounirdjouid",
        headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    m = re.search(r"([\d.,]+)\s*([KMB]?)\s*followers", html)
    if not m:
        raise RuntimeError("follower count not found in page")
    num = float(m.group(1).replace(",", ""))
    return int(num * {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}[m.group(2)])

def main():
    check_fb()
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

FB_STATE = os.path.join(os.path.dirname(__file__), "..", "state", "fb_followers.json")

def check_fb():
    try:
        count = fetch_fb_followers()
    except Exception as e:
        print(f"fb check failed: {e}")
        return
    old = None
    if os.path.exists(FB_STATE):
        old = json.load(open(FB_STATE)).get("count")
    print(f"fb followers now={count} stored={old}")
    if old is not None and count > old:
        send_email(
            f"متابع جديد لصفحة فيسبوك: صار العدد {count}",
            f"زاد عدد متابعي صفحة Mounir djouida Mabrouk من {old} إلى {count}.\n"
            "https://www.facebook.com/mounirdjouid",
        )
        print("fb alert sent")
    os.makedirs(os.path.dirname(FB_STATE), exist_ok=True)
    json.dump({"count": count}, open(FB_STATE, "w"))

if __name__ == "__main__":
    main()
