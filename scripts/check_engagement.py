#!/usr/bin/env python3
"""Hourly likes/comments alerts for the YouTube channel and Facebook Page.

Needs repository secrets (added by the owner, never in code):
  YOUTUBE_API_KEY  - free YouTube Data API v3 key
  FB_PAGE_TOKEN    - Facebook Page access token for @mounirdjouid
Without a secret, that half is skipped silently.
"""
import json, os, re, smtplib, ssl, urllib.parse, urllib.request
from email.message import EmailMessage

HERE = os.path.dirname(__file__)
STATE = os.path.join(HERE, "..", "state", "engagement.json")
CHANNEL_ID = "UCJJ3sTCQKQ4rdMOKHe9Qamg"
PAGE_ID = "1008046595720387"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def send_email(subject, body):
    user, pw = os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"]
    msg = EmailMessage()
    msg["From"] = msg["To"] = user
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(user, pw)
        s.send_message(msg)

def youtube_items(key):
    feed = urllib.request.urlopen(
        f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}", timeout=30
    ).read().decode("utf-8", "ignore")
    ids = re.findall(r"<yt:videoId>([^<]+)</yt:videoId>", feed)[:15]
    if not ids:
        return {}
    url = ("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics"
           f"&id={','.join(ids)}&key={key}")
    items = {}
    for v in get_json(url).get("items", []):
        st = v.get("statistics", {})
        items[v["id"]] = {
            "title": v["snippet"]["title"],
            "likes": int(st.get("likeCount", 0)),
            "comments": int(st.get("commentCount", 0)),
            "url": f"https://youtu.be/{v['id']}",
        }
    return items

def facebook_items(token):
    fields = "message,permalink_url,reactions.summary(true),comments.summary(true)"
    url = (f"https://graph.facebook.com/v21.0/{PAGE_ID}/posts"
           f"?fields={urllib.parse.quote(fields)}&limit=10&access_token={token}")
    items = {}
    for p in get_json(url).get("data", []):
        items[p["id"]] = {
            "title": (p.get("message") or "منشور الصفحة")[:80],
            "likes": p.get("reactions", {}).get("summary", {}).get("total_count", 0),
            "comments": p.get("comments", {}).get("summary", {}).get("total_count", 0),
            "url": p.get("permalink_url", "https://www.facebook.com/mounirdjouid"),
        }
    return items

def check(name, label, items, state):
    old = state.get(name, {})
    lines = []
    for item_id, cur in items.items():
        prev = old.get(item_id)
        if prev:
            dl, dc = cur["likes"] - prev["likes"], cur["comments"] - prev["comments"]
            if dl > 0 or dc > 0:
                lines.append(f"- {cur['title']}\n  إعجاب +{dl} (المجموع {cur['likes']})، "
                             f"تعليق +{dc} (المجموع {cur['comments']})\n  {cur['url']}")
    print(f"{name}: {len(items)} items, {len(lines)} with new engagement")
    if lines:
        send_email(f"إعجابات/تعليقات جديدة في {label}", "\n".join(lines))
    if items:
        state[name] = items

def main():
    state = {}
    if os.path.exists(STATE):
        state = json.load(open(STATE))
    yt_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if yt_key:
        try:
            check("youtube", "قناة يوتيوب", youtube_items(yt_key), state)
        except Exception as e:
            print(f"youtube engagement failed: {e}")
    else:
        print("youtube engagement skipped: YOUTUBE_API_KEY secret not set")
    fb_token = os.environ.get("FB_PAGE_TOKEN", "").strip()
    if fb_token:
        try:
            check("facebook", "صفحة فيسبوك", facebook_items(fb_token), state)
        except Exception as e:
            print(f"facebook engagement failed: {e}")
    else:
        print("facebook engagement skipped: FB_PAGE_TOKEN secret not set")
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(state, open(STATE, "w"), ensure_ascii=False)

if __name__ == "__main__":
    main()
