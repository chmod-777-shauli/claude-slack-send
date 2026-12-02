#!/usr/bin/env python3
"""Send a Slack message as the account that owns the configured token, and print its link.

  send_message.py <to> "message text"
  send_message.py <to> -              (read the message text from stdin)
  options: --thread TS_OR_LINK        reply inside an existing thread

<to> can be: a channel ID (C...), #channel-name, a user ID (U...) or an email address (both send a DM).

Prints:  SENT <permalink>
         channel=<id> ts=<ts>
Token: SLACK_SEND_TOKEN env var, or the first line of ~/.claude/slack-send.token
"""
import argparse, json, os, pathlib, re, sys, urllib.parse, urllib.request

API = os.environ.get("SLACK_SEND_API", "https://slack.com/api")

def token():
    t = os.environ.get("SLACK_SEND_TOKEN")
    f = pathlib.Path("~/.claude/slack-send.token").expanduser()
    if not t and f.exists():
        t = f.read_text().strip().splitlines()[0]
    if not t:
        sys.exit("No Slack token: set SLACK_SEND_TOKEN or create ~/.claude/slack-send.token")
    return t

def call(tok, method, **params):
    data = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None}).encode()
    req = urllib.request.Request(f"{API}/{method}", data=data,
                                 headers={"Authorization": f"Bearer {tok}",
                                          "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read())
    if not res.get("ok"):
        sys.exit(f"Slack error in {method}: {res.get('error')}")
    return res

def resolve(tok, to):
    to = to.strip()
    if re.fullmatch(r"[CGD][A-Z0-9]{6,}", to):
        return to
    if re.fullmatch(r"[UW][A-Z0-9]{6,}", to) or "@" in to:
        uid = to if "@" not in to else call(tok, "users.lookupByEmail", email=to)["user"]["id"]
        return call(tok, "conversations.open", users=uid)["channel"]["id"]
    name, cursor = to.lstrip("#"), None
    while True:
        r = call(tok, "conversations.list", types="public_channel,private_channel",
                 exclude_archived="true", limit=1000, cursor=cursor)
        for c in r.get("channels", []):
            if c.get("name") == name:
                return c["id"]
        cursor = (r.get("response_metadata") or {}).get("next_cursor")
        if not cursor:
            sys.exit(f"Channel #{name} not found (or this account isn't in it)")

def thread_ts(value):
    if not value:
        return None
    m = re.search(r"thread_ts=(\d+\.\d+)", value) or re.search(r"/p(\d{10})(\d{6})", value)
    if m and m.lastindex == 2:
        return f"{m.group(1)}.{m.group(2)}"
    return m.group(1) if m else value

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("to")
    ap.add_argument("text")
    ap.add_argument("--thread")
    a = ap.parse_args()
    text = sys.stdin.read() if a.text == "-" else a.text
    if not text.strip():
        sys.exit("Empty message, nothing sent")
    tok = token()
    ch = resolve(tok, a.to)
    ts = call(tok, "chat.postMessage", channel=ch, text=text, thread_ts=thread_ts(a.thread))["ts"]
    try:
        link = call(tok, "chat.getPermalink", channel=ch, message_ts=ts)["permalink"]
    except SystemExit:
        link = "(link unavailable)"
    print(f"SENT {link}\nchannel={ch} ts={ts}")

if __name__ == "__main__":
    main()
